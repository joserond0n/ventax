#!/bin/bash
# acme-dns-issue.sh — emite e instala un certificado Let's Encrypt por DNS-01 (acme.sh).
#
# Uso:  acme-issue.sh <dominio> [--dns | --wildcard]
#
#   (sin flag)   HTTP-01 por webroot /var/www/html — MÉTODO PRIORITARIO.
#                No toca la zona DNS ni necesita token: Let's Encrypt lee un fichero
#                servido por nginx en http://<dominio>/.well-known/acme-challenge/<token>.
#                Requisito: el dominio resuelve a este servidor y el 80 es alcanzable.
#   --dns        DNS-01 (requiere API token del proveedor). Única vía para --wildcard.
#   --wildcard   añade *.dominio (implica DNS-01).
#
#   DNS_PROVIDER   plugin DNS de acme.sh (dns_cf, dns_aws, dns_azure, dns_dgon, dns_gd…)
#   DNS_SLEEP      segundos de espera para la propagación TXT (defecto: el de acme.sh)
#
# Las credenciales NO van en la imagen: se pasan por entorno al contenedor
# (CF_Token para Cloudflare, AWS_ACCESS_KEY_ID/SECRET para Route53…). acme.sh las guarda
# en /root/.acme.sh/account.conf la primera vez.
#
# Es idempotente: si el certificado ya existe y no toca renovarlo, acme.sh no lo reemite.
# Deja el certificado en /etc/nginx/tls/<dominio>.{crt,key} y un server block en
# /etc/nginx/conf.d/domains/<dominio>.conf, así que cada dominio nuevo queda servido
# sin tocar la configuración a mano.
set -uo pipefail

DOM="${1:-}"
shift || true
WILDCARD=0
USE_DNS=0
for a in "$@"; do
  case "$a" in
    --wildcard) WILDCARD=1; USE_DNS=1 ;;
    --dns)      USE_DNS=1 ;;
    --http)     USE_DNS=0 ;;
    *) echo "argumento no reconocido: $a" >&2; exit 2 ;;
  esac
done

ACME_BIN=/root/.acme.sh/acme.sh
TLS_DIR=/etc/nginx/tls
CONF_DIR=/etc/nginx/conf.d/domains
PROVIDER="${DNS_PROVIDER:-dns_cf}"
TPL=/etc/nginx/domain.conf.tpl

log() { printf '[acme] %s\n' "$*"; }

[ -n "$DOM" ] || { echo "uso: $(basename "$0") <dominio> [--wildcard]" >&2; exit 2; }
[ -x "$ACME_BIN" ] || { log "ERROR: acme.sh no está instalado"; exit 1; }
if [ "$USE_DNS" = "1" ]; then case "$PROVIDER" in dns_*) ;; *) log "ERROR: DNS_PROVIDER debe empezar por dns_ (recibido: $PROVIDER)"; exit 2 ;; esac; fi

if [ "$USE_DNS" = "1" ]; then
  ARGS=(-d "$DOM" --dns "$PROVIDER" --keylength ec-256 --server letsencrypt)
  [ "$WILDCARD" = "1" ] && ARGS+=(-d "*.${DOM}")
  [ -n "${DNS_SLEEP:-}" ] && ARGS+=(--dnssleep "$DNS_SLEEP")
  log "emitiendo por DNS-01 con $PROVIDER: $DOM$([ "$WILDCARD" = 1 ] && echo ' (+ wildcard)')"
else
  mkdir -p "${WEBROOT:-/var/www/html}/.well-known/acme-challenge"
  ARGS=(-d "$DOM" -w "${WEBROOT:-/var/www/html}" --keylength ec-256 --server letsencrypt)
  log "emitiendo por HTTP-01 (webroot ${WEBROOT:-/var/www/html}): $DOM"
  log "requisito: http://$DOM/.well-known/acme-challenge/ debe responder 200 desde Internet"
fi
if ! "$ACME_BIN" --issue "${ARGS[@]}"; then
  log "ERROR: la emisión falló para $DOM."
  if [ "$USE_DNS" = "1" ]; then
    log "       Comprueba: DNS_PROVIDER correcto y credenciales del proveedor en el entorno."
  else
    log "       Comprueba: el dominio resuelve a este servidor, el 80 llega desde Internet"
    log "       y http://$DOM/.well-known/acme-challenge/ responde 200 (nginx ya lo sirve)."
  fi
  exit 1
fi

mkdir -p "$TLS_DIR" "$CONF_DIR"
if ! "$ACME_BIN" --install-cert -d "$DOM" --ecc \
      --fullchain-file "$TLS_DIR/$DOM.crt" \
      --key-file "$TLS_DIR/$DOM.key" \
      --reloadcmd "systemctl reload nginx"; then
  log "ERROR: el certificado se emitió pero no se pudo instalar en $TLS_DIR"
  exit 1
fi
log "instalado: $TLS_DIR/$DOM.crt"

# server block del dominio (solo la primera vez; luego se respeta lo que haya)
if [ ! -f "$CONF_DIR/$DOM.conf" ] && [ -f "$TPL" ]; then
  sed "s/__DOMAIN__/$DOM/g" "$TPL" > "$CONF_DIR/$DOM.conf"
  log "server block creado: $CONF_DIR/$DOM.conf"
fi
if nginx -t >/dev/null 2>&1; then
  systemctl reload nginx && log "nginx recargado"
else
  log "AVISO: nginx -t falla con la configuración actual; revisa $CONF_DIR/$DOM.conf"
fi
log "OK: $DOM"
