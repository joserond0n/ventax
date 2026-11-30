#!/bin/bash
# entrypoint-minivps.sh — variante mini-VPS de VentaX 28 (EXPERIMENTAL)
# Prepara claves de host, certificado TLS propio, firewall interno y arranca supervisord.
# Eli Agent (AR Multiservices int. SRL)
set -uo pipefail

log() { printf '[minivps] %s\n' "$*"; }

# 1) Claves de host de sshd (idempotente; el build ya genera las del sistema)
mkdir -p /run/sshd /etc/ssh/authorized_keys
ssh-keygen -A >/dev/null 2>&1 || true

# 2) Claves autorizadas: se montan por volumen; sin ninguna, sshd no deja entrar a nadie.
KEY_COUNT=$(find /etc/ssh/authorized_keys -type f -size +0c 2>/dev/null | wc -l)
if [ "$KEY_COUNT" -eq 0 ]; then
  log "AVISO: no hay claves en /etc/ssh/authorized_keys — sshd arrancará pero nadie podrá entrar."
  log "       Monta tu clave:  - ./docker/minivps/authorized_keys:/etc/ssh/authorized_keys/root:ro"
else
  chmod 0755 /etc/ssh/authorized_keys
  find /etc/ssh/authorized_keys -type f -exec chmod 0644 {} \;
  log "claves autorizadas cargadas: $KEY_COUNT"
fi
chmod 0700 /root 2>/dev/null || true

# 3) Certificado TLS autofirmado si no hay uno montado
if [ ! -s /etc/nginx/tls/ventax.crt ] || [ ! -s /etc/nginx/tls/ventax.key ]; then
  log "generando certificado autofirmado (CN=${TLS_CN:-ventax.local})"
  openssl req -x509 -nodes -newkey rsa:2048 -days "${TLS_DAYS:-365}" \
    -keyout /etc/nginx/tls/ventax.key -out /etc/nginx/tls/ventax.crt \
    -subj "/C=${TLS_C:-DO}/O=${TLS_O:-AR Multiservices int. SRL}/CN=${TLS_CN:-ventax.local}" \
    >/dev/null 2>&1 || log "ERROR: no se pudo generar el certificado"
  chmod 0600 /etc/nginx/tls/ventax.key
fi

# 4) Firewall interno del contenedor (requiere cap_add NET_ADMIN)
if [ "${UFW_ENABLE:-1}" = "1" ]; then
  /usr/local/bin/ufw-setup.sh || log "ufw no se pudo activar (¿falta cap_add NET_ADMIN?) — sigo arrancando"
else
  log "ufw desactivado por UFW_ENABLE=0"
fi

# 5) Odoo necesita la contraseña maestra; el entrypoint base ya la exige, pero se avisa aquí.
[ -n "${ODOO_ADMIN_PASSWD:-}" ] || log "AVISO: falta ODOO_ADMIN_PASSWD; el programa odoo no arrancará."

log "arrancando supervisord (sshd + nginx + odoo)"
exec /usr/bin/supervisord -c /etc/supervisor/supervisord.conf -n
