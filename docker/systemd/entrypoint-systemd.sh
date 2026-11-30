#!/bin/bash
# entrypoint-systemd.sh — prepara el contenedor y cede el control a systemd (PID 1).
# VentaX 28 · Ubuntu 24.04 + systemd · Eli Agent (AR Multiservices int. SRL)
set -uo pipefail

log() { printf '[systemd-entry] %s\n' "$*"; }
export TZ="${TZ:-America/Santo_Domingo}"

# ── 1) Zona horaria (equivalente a `timedatectl set-timezone`) ────────────────
ln -snf "/usr/share/zoneinfo/$TZ" /etc/localtime
printf '%s\n' "$TZ" > /etc/timezone
log "zona horaria: $TZ"

# ── 2) Entorno para odoo.service (systemd no hereda el entorno del contenedor) ─
umask 077
{
  echo "DB_HOST=${DB_HOST:-${HOST:-db}}"
  echo "DB_PORT=${DB_PORT:-5432}"
  echo "DB_USER=${DB_USER:-${USER:-odoo}}"
  echo "DB_PASSWORD=${DB_PASSWORD:-${PASSWORD:-}}"
  echo "ODOO_ADMIN_PASSWD=${ODOO_ADMIN_PASSWD:-}"
  echo "ODOO_RC=/etc/odoo/odoo.conf"
  echo "ODOO_DATA_DIR=/var/lib/odoo"
  echo "TZ=$TZ"
} > /etc/odoo/odoo.env
chmod 0600 /etc/odoo/odoo.env
log "entorno de Odoo en /etc/odoo/odoo.env"

# ── 3) SSH: claves y política de acceso ──────────────────────────────────────
mkdir -p /run/sshd /etc/ssh/authorized_keys
chmod 0755 /etc/ssh/authorized_keys 2>/dev/null || true   # puede estar montado read-only
find /etc/ssh/authorized_keys -type f -exec chmod 0644 {} \; 2>/dev/null
KEY_COUNT=$(find /etc/ssh/authorized_keys -type f -size +0c 2>/dev/null | wc -l)
[ "$KEY_COUNT" -eq 0 ] && log "AVISO: sin claves en /etc/ssh/authorized_keys (solo contraseña si está activa)"

if [ "${SSH_ALLOW_PASSWORD:-0}" = "1" ] && [ -n "${ROOT_PASSWORD:-}" ]; then
  printf 'root:%s\n' "$ROOT_PASSWORD" | chpasswd
  printf 'PermitRootLogin yes\nPasswordAuthentication yes\nKbdInteractiveAuthentication yes\n' \
    > /etc/ssh/sshd_config.d/05-runtime.conf
  log "SSH: root con contraseña HABILITADO + clave pública"
else
  printf 'PermitRootLogin yes\nPasswordAuthentication no\nKbdInteractiveAuthentication no\n' \
    > /etc/ssh/sshd_config.d/05-runtime.conf
  log "SSH: solo clave pública"
fi
chmod 0600 /etc/ssh/sshd_config.d/05-runtime.conf

# ── 4) Certificados: autofirmado inmediato o Let's Encrypt vía acme.sh ───────
/usr/local/bin/certs.sh || log "AVISO: certs.sh terminó con error; nginx usará lo que encuentre"

# ── 5) acme.sh (CA Let's Encrypt) y cron de renovación ──────────────────────
# acme-setup.sh es idempotente: instala solo si falta, fija la CA y añade el cron solo si no está.
# Ejecutarlo SIEMPRE evita el fallo de "acme.sh ya presente pero sin crontab ni CA" (medido).
/usr/local/bin/acme-setup.sh || log "AVISO: acme.sh no se pudo preparar"

# ── 6) Firewall interno del contenedor (opcional, requiere NET_ADMIN) ───────
if [ "${UFW_ENABLE:-1}" = "1" ]; then
  ufw --force reset >/dev/null 2>&1
  ufw default deny incoming >/dev/null 2>&1
  ufw default allow outgoing >/dev/null 2>&1
  ufw allow 22/tcp  >/dev/null 2>&1
  ufw allow 80/tcp  >/dev/null 2>&1
  ufw allow 443/tcp >/dev/null 2>&1
  # Webmin: panel de administración. Si no se publica, conviene cerrarlo aquí también.
  [ "${WEBMIN_ENABLE:-1}" = "1" ] && ufw allow "${WEBMIN_PORT:-10000}/tcp" >/dev/null 2>&1
  ufw --force enable >/dev/null 2>&1 && log "ufw activo (22/80/443 y ${WEBMIN_PORT:-10000} si Webmin)" \
    || log "AVISO: ufw no se pudo activar (¿falta NET_ADMIN?)"
else
  log "ufw desactivado por UFW_ENABLE=0"
fi

# ── 6b) Log de Webmin presente antes de fail2ban ───────────────────────────
# Sin el fichero, fail2ban aborta con "Have not found any log file for webmin-auth jail" (medido).
mkdir -p /var/webmin && touch /var/webmin/miniserv.log && chmod 0640 /var/webmin/miniserv.log

# ── 7) systemd como PID 1 ───────────────────────────────────────────────────
log "cediendo PID 1 a systemd…"
exec /sbin/init
