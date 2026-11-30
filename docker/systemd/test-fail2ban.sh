#!/bin/bash
# test-fail2ban.sh — prueba funcional de fail2ban en la variante Ubuntu+systemd.
# Verifica que MÁS DE 5 intentos con contraseña incorrecta bloquean de verdad,
# en los dos puertos con contraseña activa: 9809 (sshd→22) y 10000 (Webmin).
# Uso: bash docker/systemd/test-fail2ban.sh [contenedor] [ip-a-probar]
set -uo pipefail

C="${1:-ventax-28-systemd-odoo-1}"
TARGET_IP="${2:-172.21.0.1}"     # IP con la que el contenedor ve al host (gateway del bridge)
SSH_PORT="${SSH_PORT:-9809}"
WEBMIN_PORT="${WEBMIN_PORT:-10000}"
KEY="${KEY:-/root/.ssh/vx28-minivps}"

f2b() { docker exec "$C" fail2ban-client "$@"; }
jail_status() { f2b status "$1" 2>&1 | grep -E "Currently failed|Total failed|Currently banned|Total banned|Banned IP"; }

echo "===== 0) estado inicial ====="
f2b status 2>&1 | tail -3
echo

echo "===== 1) SSH en ${SSH_PORT}: 6 intentos con contraseña incorrecta ====="
for i in $(seq 1 6); do
  sshpass -p "mala${i}" ssh -p "$SSH_PORT" -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null \
    -o PreferredAuthentications=password -o PubkeyAuthentication=no -o NumberOfPasswordPrompts=1 \
    -o ConnectTimeout=5 root@127.0.0.1 true >/dev/null 2>&1
  printf '  intento %s\n' "$i"
done
sleep 4
echo "--- jaula sshd ---"; jail_status sshd
echo "--- ¿bloquea? (clave VÁLIDA debe ser rechazada) ---"
if timeout 12 ssh -i "$KEY" -p "$SSH_PORT" -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null \
     -o BatchMode=yes -o ConnectTimeout=6 root@127.0.0.1 'echo ENTRA' 2>/dev/null | grep -q ENTRA; then
  echo "  RESULTADO: SIGUE ENTRANDO -> el ban NO se aplica"
else
  echo "  RESULTADO: conexión rechazada -> ban aplicado"
fi
echo

echo "===== 2) Webmin en ${WEBMIN_PORT}: 6 intentos con contraseña incorrecta ====="
for i in $(seq 1 6); do
  rm -f "/tmp/f2b_c$i" "/tmp/f2b_l$i"
  curl -k -s -m 10 -c "/tmp/f2b_c$i" "https://127.0.0.1:${WEBMIN_PORT}/session_login.cgi" -o "/tmp/f2b_l$i"
  SID=$(grep -oE 'name="sid" value="[^"]*"' "/tmp/f2b_l$i" 2>/dev/null | sed 's/.*value="//;s/"//')
  code=$(curl -k -s -m 10 -b "/tmp/f2b_c$i" -o /dev/null -w '%{http_code}' \
    --data-urlencode "user=root" --data-urlencode "pass=malamala$i" --data-urlencode "sid=$SID" \
    "https://127.0.0.1:${WEBMIN_PORT}/session_login.cgi")
  printf '  intento %s -> HTTP %s\n' "$i" "$code"
done
sleep 4
echo "--- jaula webmin-auth ---"; jail_status webmin-auth
echo "--- ¿bloquea? (petición nueva debe fallar) ---"
code=$(curl -k -s -m 8 -o /dev/null -w '%{http_code}' "https://127.0.0.1:${WEBMIN_PORT}/" || true)
echo "  https ${WEBMIN_PORT} -> ${code:-000} (000 = bloqueado)"
echo

echo "===== 3) limpieza: desbloquear ${TARGET_IP} ====="
f2b set sshd unbanip "$TARGET_IP" 2>&1 | sed 's/^/  /'
f2b set webmin-auth unbanip "$TARGET_IP" 2>&1 | sed 's/^/  /'
sleep 2
echo "--- estado final ---"
jail_status sshd; jail_status webmin-auth
