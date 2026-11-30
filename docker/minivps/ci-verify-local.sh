#!/bin/bash
# Réplica LOCAL del paso "Verificar la variante" del workflow minivps.
# Se ejecuta ANTES de empujar cualquier build: si esto no pasa, el CI tampoco pasa.
# Uso: bash /tmp/ci-verify-minivps.sh <imagen>
set -uo pipefail
IMG="${1:-ventax:28-minivps}"
NAME="minivps-civerify"
RC=0

cleanup() { docker rm -f "$NAME" >/dev/null 2>&1; }
trap cleanup EXIT

cleanup
echo "== 1) arranque real (entrypoint → supervisord), misma env que el CI =="
docker run -d --name "$NAME" \
  -e DB_HOST=invalid -e DB_PORT=5432 -e DB_USER=x -e DB_PASSWORD=x \
  -e DB_WAIT_TIMEOUT=1 -e ODOO_ADMIN_PASSWD=ci-only -e UFW_ENABLE=0 "$IMG" >/dev/null || exit 1

echo "== 2) esperando el certificado que genera el entrypoint =="
for i in $(seq 1 30); do
  docker exec "$NAME" test -s /etc/nginx/tls/ventax.crt 2>/dev/null && { echo "   cert presente tras ${i} intentos"; break; }
  sleep 2
done

echo "== 3) el bloque exacto del workflow =="
docker exec "$NAME" /bin/sh -c '
  set -e
  for bin in /usr/sbin/sshd /usr/sbin/nginx /usr/sbin/ufw /usr/bin/supervisord /opt/odoo/odoo-bin; do
    test -x "$bin" || { echo "FALLA: falta $bin"; exit 1; }
  done
  echo "--- sshd efectivo ---"
  sshd -T | grep -E "^(permitrootlogin|passwordauthentication|pubkeyauthentication|authorizedkeysfile)"
  echo "--- certificado del arranque ---"
  test -s /etc/nginx/tls/ventax.crt && echo "cert OK"
  echo "--- nginx ---"
  nginx -t
  echo "--- árbol de Odoo ---"
  test -d /opt/addons-custom && echo "addons_custom OK"
' || RC=1

echo
if [ "$RC" -eq 0 ]; then echo "RESULTADO: replica del CI EN VERDE — se puede empujar el build"; else echo "RESULTADO: replica del CI EN ROJO — NO empujar"; fi
exit "$RC"
