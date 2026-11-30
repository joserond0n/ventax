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
  log "       Monta tu clave:  - ./docker/minivps/keys:/etc/ssh/authorized_keys:ro"
else
  chmod 0755 /etc/ssh/authorized_keys
  find /etc/ssh/authorized_keys -type f -exec chmod 0644 {} \;
  log "claves autorizadas cargadas: $KEY_COUNT"
fi
chmod 0700 /root 2>/dev/null || true

# 2b) Configuración de SSH en tiempo de arranque.
# Va en 05-runtime.conf para que se evalúe ANTES que 10-minivps.conf: sshd usa el primer
# valor que encuentra para cada clave.
SSHD_RUNTIME=/etc/ssh/sshd_config.d/05-runtime.conf
{
  echo "# generado por entrypoint-minivps.sh en cada arranque"
  echo "PermitRootLogin ${SSH_PERMIT_ROOT_LOGIN:-yes}"
  if [ "${SSH_ALLOW_PASSWORD:-0}" = "1" ]; then
    echo "PasswordAuthentication yes"
    echo "KbdInteractiveAuthentication yes"
  else
    echo "PasswordAuthentication no"
    echo "KbdInteractiveAuthentication no"
  fi
} > "$SSHD_RUNTIME"
chmod 0600 "$SSHD_RUNTIME"

if [ "${SSH_ALLOW_PASSWORD:-0}" = "1" ]; then
  if [ -n "${ROOT_PASSWORD:-}" ]; then
    printf 'root:%s\n' "$ROOT_PASSWORD" | chpasswd
    log "SSH con contraseña ACTIVADO: root tiene contraseña (desde ROOT_PASSWORD)"
  else
    log "AVISO: SSH_ALLOW_PASSWORD=1 pero falta ROOT_PASSWORD: nadie podrá entrar con contraseña"
  fi
else
  log "SSH: solo clave pública (SSH_ALLOW_PASSWORD=0)"
fi
log "sshd: $(sshd -T 2>/dev/null | grep -E '^(permitrootlogin|passwordauthentication|pubkeyauthentication)' | tr '\n' ' ')"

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
