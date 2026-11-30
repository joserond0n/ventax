#!/bin/bash
# certs.sh — certificado de nginx para VentaX 28 (Ubuntu + systemd)
#
# Modos (SSL_MODE en el entorno):
#   selfsigned  → autofirmado, funciona sin dominio público.
#   http        (POR DEFECTO) → HTTP-01 por webroot. No toca DNS ni necesita token:
#                 Let's Encrypt lee /var/www/html/.well-known/acme-challenge/<token>
#                 vía http://<dominio>/. Requiere dominio público y 80 alcanzable.
#   acme        → emisión real con acme.sh + Let's Encrypt. REQUIERE:
#                   SSL_DOMAIN = dominio público que resuelva a este servidor
#                   ACME_MODE  = webroot | standalone | dns
#                   WEBROOT    = ruta servida por nginx (si ACME_MODE=webroot)
#                 y que el 80/TCP sea alcanzable desde Internet para HTTP-01
#                 (o credenciales DNS si ACME_MODE=dns).
#   existing    → usa lo que ya esté montado en /etc/nginx/tls/.
set -uo pipefail

TLS_DIR=/etc/nginx/tls
CRT="$TLS_DIR/ventax.crt"
KEY="$TLS_DIR/ventax.key"
MODE="${SSL_MODE:-http}"
log() { printf '[certs] %s\n' "$*"; }
mkdir -p "$TLS_DIR"

if [ "$MODE" = "existing" ]; then
  log "SSL_MODE=existing: se respeta lo montado en $TLS_DIR"
  exit 0
fi

# ¿Ya hay un certificado de Let's Encrypt emitido por acme.sh para el dominio?
# ── Modo HTTP-01 (prioritario): webroot, sin tocar la zona DNS ──────────────
if [ "$MODE" = "http" ]; then
  DOMAINS=$(printf '%s' "${SSL_DOMAINS:-}" | tr ',' ' ')
  if [ -z "${DOMAINS// /}" ]; then
    log "AVISO: SSL_MODE=http sin SSL_DOMAINS; se usa autofirmado"
    MODE=selfsigned
  else
    for d in $DOMAINS; do
      if [ -s "/etc/nginx/tls/$d.crt" ]; then
        log "certificado ya presente para $d"
      else
        /usr/local/bin/acme-issue.sh "$d" || log "AVISO: HTTP-01 falló para $d (¿el 80 llega desde Internet?)"
      fi
    done
    FIRST=${DOMAINS%% *}
    if [ -s "/etc/nginx/tls/$FIRST.crt" ]; then
      install -m 0644 "/etc/nginx/tls/$FIRST.crt" "$CRT"
      install -m 0600 "/etc/nginx/tls/$FIRST.key" "$KEY"
      log "certificado por defecto del 443: $FIRST (HTTP-01)"
      exit 0
    fi
    MODE=selfsigned
  fi
fi

# ── Modo DNS-01: alternativa cuando no hay 80 público o se quiere wildcard ──
if [ "$MODE" = "dns" ]; then
  DOMAINS=$(printf '%s' "${SSL_DOMAINS:-}" | tr ',' ' ')
  if [ -z "${DOMAINS// /}" ]; then
    log "ERROR: SSL_MODE=dns sin SSL_DOMAINS (lista separada por comas). Se usa autofirmado."
    MODE=selfsigned
  else
    for d in $DOMAINS; do
      if [ -s "/etc/nginx/tls/$d.crt" ]; then
        log "certificado ya presente para $d"
      else
        /usr/local/bin/acme-issue.sh "$d" --dns || log "AVISO: no se pudo emitir para $d"
      fi
    done
    # El server por defecto usa el certificado del primer dominio disponible
    FIRST=${DOMAINS%% *}
    if [ -s "/etc/nginx/tls/$FIRST.crt" ]; then
      install -m 0644 "/etc/nginx/tls/$FIRST.crt" "$CRT"
      install -m 0600 "/etc/nginx/tls/$FIRST.key" "$KEY"
      log "certificado por defecto del 443: $FIRST"
      exit 0
    fi
    MODE=selfsigned
  fi
fi

if [ "$MODE" = "acme" ]; then
  DOMAIN="${SSL_DOMAIN:-}"
  if [ -z "$DOMAIN" ]; then
    log "ERROR: SSL_MODE=acme sin SSL_DOMAIN. Let's Encrypt no emite para IPs ni para .local."
    log "       Se continúa con autofirmado."
    MODE=selfsigned
  elif [ -s "/root/.acme.sh/${DOMAIN}_ecc/fullchain.cer" ]; then
    log "usando certificado existente de acme.sh para $DOMAIN"
    install -m 0644 "/root/.acme.sh/${DOMAIN}_ecc/fullchain.cer" "$CRT"
    install -m 0600 "/root/.acme.sh/${DOMAIN}_ecc/${DOMAIN}.key" "$KEY"
    exit 0
  else
    log "solicitando certificado a Let's Encrypt para $DOMAIN (ACME_MODE=${ACME_MODE:-webroot})"
    case "${ACME_MODE:-webroot}" in
      webroot)
        /root/.acme.sh/acme.sh --issue -d "$DOMAIN" -w "${WEBROOT:-/var/www/html}" --keylength ec-256 || {
          log "ERROR: emisión fallida (¿el puerto 80 es alcanzable desde Internet?)"; MODE=selfsigned; }
        ;;
      standalone)
        /root/.acme.sh/acme.sh --issue -d "$DOMAIN" --standalone --keylength ec-256 || {
          log "ERROR: emisión fallida (nginx debe estar parado y el 80 público)"; MODE=selfsigned; }
        ;;
      dns)
        log "ACME_MODE=dns: configura el hook DNS (--dns dns_cf, etc.) y vuelve a arrancar"
        MODE=selfsigned
        ;;
      *) log "ACME_MODE desconocido: ${ACME_MODE}"; MODE=selfsigned ;;
    esac
    if [ -s "/root/.acme.sh/${DOMAIN}_ecc/fullchain.cer" ]; then
      install -m 0644 "/root/.acme.sh/${DOMAIN}_ecc/fullchain.cer" "$CRT"
      install -m 0600 "/root/.acme.sh/${DOMAIN}_ecc/${DOMAIN}.key" "$KEY"
      log "certificado de Let's Encrypt instalado para $DOMAIN"
      exit 0
    fi
  fi
fi

# Autofirmado (modo por defecto o caída desde acme)
if [ ! -s "$CRT" ] || [ ! -s "$KEY" ]; then
  log "generando certificado autofirmado (CN=${TLS_CN:-ventax.local})"
  openssl req -x509 -nodes -newkey rsa:2048 -days "${TLS_DAYS:-365}" \
    -keyout "$KEY" -out "$CRT" \
    -subj "/C=${TLS_C:-DO}/O=${TLS_O:-AR Multiservices int. SRL}/CN=${TLS_CN:-ventax.local}" \
    >/dev/null 2>&1 || log "ERROR: openssl no pudo generar el certificado"
  chmod 0600 "$KEY"
fi
