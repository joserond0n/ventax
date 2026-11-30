#!/bin/bash
# acme-setup.sh — instala acme.sh, fija Let's Encrypt como CA y deja la renovación en cron.
# Reproduce el script del propietario, con dos líneas comentadas (ver ADR-0005):
#   · vncserver  → no hay servidor VNC instalado
#   · certbot    → se usa acme.sh como único gestor de certificados
set -uo pipefail

ACME_HOME=/root/.acme.sh
ACME_BIN="$ACME_HOME/acme.sh"
EMAIL="${ACME_EMAIL:-admin@example.com}"
log() { printf '[acme] %s\n' "$*"; }

# ── 1) Instalación (solo si falta) ──────────────────────────────────────────
if [ ! -x "$ACME_BIN" ]; then
  command -v curl >/dev/null || { log "ERROR: falta curl"; exit 1; }
  log "instalando acme.sh (get.acme.sh) con email=$EMAIL"
  curl -sS https://get.acme.sh | sh -s email="$EMAIL" >/dev/null 2>&1 \
    || log "AVISO: la instalación devolvió error"
fi
[ -x "$ACME_BIN" ] || { log "ERROR: acme.sh no quedó instalado"; exit 1; }

# ── 2) CA por defecto: Let's Encrypt ────────────────────────────────────────
"$ACME_BIN" --set-default-ca --server letsencrypt >/dev/null 2>&1 \
  && log "CA por defecto: letsencrypt" \
  || log "AVISO: no se pudo fijar la CA"

# ── 3) Renovación en cron (idempotente) ─────────────────────────────────────
if crontab -l 2>/dev/null | grep -q "ACME.sh auto-renew"; then
  log "crontab ya contenía la renovación; no se duplica"
else
  NOW=$(date +"%Y-%m-%d %H:%M:%S")
  (
    crontab -l 2>/dev/null
    cat <<CRON

##Timezone info added on $NOW
TZ=${TZ:-America/Santo_Domingo}
# ACME.sh auto-renew added on $NOW
53 21 * * * $ACME_BIN --cron --home "$ACME_HOME" > /dev/null 2>&1
@monthly $ACME_BIN --cron --force --ecc && systemctl reload nginx
##Renew SaasS Customer Cert monthly .acme generate
30 3 */30 * * $ACME_BIN --cron --force --ecc && systemctl reload nginx
# ##Remote VNC Server Start at Reboot — VNC no está instalado (ADR-0005)
# @reboot vncserver -localhost no :1
# ##Renew Certbot SSL Certs — no se usa certbot: acme.sh es el único gestor
# 0 4 */30 * * certbot renew --force-renewal --deploy-hook "systemctl reload nginx"
CRON
  ) | crontab -
  log "crontab de renovación instalado"
fi

crontab -l 2>/dev/null | sed 's/^/    /'
