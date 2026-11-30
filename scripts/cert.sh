#!/bin/bash
# cert.sh — gestión de certificados de la variante Ubuntu+systemd de VentaX 28.
# Tres caminos, todos válidos:
#   1) HTTP-01 por webroot (PRIORITARIO, sin token DNS):  ./scripts/cert.sh issue <dominio>
#   1b) DNS-01 (alternativa, wildcard):                    ./scripts/cert.sh issue <dominio> --dns [--wildcard]
#   2) Manual con certificado propio (comprado, interno, wildcard de otro CA):
#                                                    ./scripts/cert.sh import <dominio> <fullchain.pem> <privkey.pem>
#   3) Renovación / inspección:                      ./scripts/cert.sh renew | list
#
# El servidor block lo genera el propio script a partir de docker/systemd/domain.conf.tpl,
# así que nginx queda sirviendo el dominio nuevo sin editar configuración a mano.
set -uo pipefail

COMPOSE_FILE="${COMPOSE_FILE:-docker-compose.systemd.yml}"
COMPOSE=(docker compose -f "$COMPOSE_FILE")
SVC="${SVC:-odoo}"
TLS_DIR=/etc/nginx/tls
CONF_DIR=/etc/nginx/conf.d/domains

die() { echo "ERROR: $*" >&2; exit 1; }
[ -f "$COMPOSE_FILE" ] || die "no encuentro $COMPOSE_FILE (ejecuta desde la raíz del repo)"

container() { "${COMPOSE[@]}" ps -q "$SVC" 2>/dev/null | head -1; }
need_running() { local c; c=$(container); [ -n "$c" ] || die "el servicio $SVC no está corriendo"; echo "$c"; }

# Crea el server block y recarga nginx dentro del contenedor
install_server_block() {
  local C="$1" DOM="$2"
  docker exec "$C" sh -c "
    set -e
    mkdir -p $CONF_DIR
    [ -f $CONF_DIR/$DOM.conf ] || sed 's/__DOMAIN__/$DOM/g' /etc/nginx/domain.conf.tpl > $CONF_DIR/$DOM.conf
    nginx -t
    systemctl reload nginx
  " || die "nginx rechazó la configuración del dominio $DOM"
}

case "${1:-}" in
  issue)
    DOM="${2:-}"; [ -n "$DOM" ] || die "uso: $0 issue <dominio> [--wildcard]"
    shift 2 || true
    C=$(need_running)
    docker exec "$C" /usr/local/bin/acme-issue.sh "$DOM" "$@"
    ;;

  import)
    DOM="${2:-}"; CRT="${3:-}"; KEY="${4:-}"
    [ -f "${CRT:-/dev/null}" ] && [ -f "${KEY:-/dev/null}" ] || die "uso: $0 import <dominio> <fullchain.pem> <privkey.pem>"
    C=$(need_running)
    # Comprobaciones antes de tocar nada: certificado y clave deben corresponderse.
    crt_md5=$(openssl x509 -noout -modulus -in "$CRT" 2>/dev/null | openssl md5)
    key_md5=$(openssl rsa  -noout -modulus -in "$KEY" 2>/dev/null | openssl md5)
    [ -n "$crt_md5" ] && [ "$crt_md5" = "$key_md5" ] || die "el certificado y la clave no se corresponden (o no son PEM válidos)"
    subject=$(openssl x509 -noout -subject -in "$CRT" | sed 's/^subject=//')
    echo "certificado: $subject"
    openssl x509 -noout -enddate -in "$CRT"
    docker cp "$CRT" "$C:$TLS_DIR/$DOM.crt"
    docker cp "$KEY" "$C:$TLS_DIR/$DOM.key"
    docker exec "$C" sh -c "chmod 0644 $TLS_DIR/$DOM.crt && chmod 0600 $TLS_DIR/$DOM.key"
    install_server_block "$C" "$DOM"
    echo "OK: $DOM servido con certificado propio (no se renovará automáticamente)"
    ;;

  renew)
    C=$(need_running)
    docker exec "$C" sh -c '/root/.acme.sh/acme.sh --cron --home /root/.acme.sh --force && systemctl reload nginx' \
      || die "la renovación devolvió error"
    ;;

  list)
    C=$(need_running)
    echo "== certificados en $TLS_DIR =="
    docker exec "$C" sh -c "for f in $TLS_DIR/*.crt; do
        [ -s \"\$f\" ] || continue
        printf '%-40s ' \"\$(basename \"\$f\" .crt)\"
        openssl x509 -noout -enddate -in \"\$f\" 2>/dev/null | sed 's/notAfter=//'
      done"
    echo "== server blocks =="
    docker exec "$C" sh -c "ls -1 $CONF_DIR 2>/dev/null || echo '(ninguno)'"
    echo "== jaulas/renovación acme.sh =="
    docker exec "$C" sh -c 'crontab -l 2>/dev/null | grep -c acme.sh'
    ;;

  remove)
    DOM="${2:-}"; [ -n "$DOM" ] || die "uso: $0 remove <dominio>"
    C=$(need_running)
    docker exec "$C" sh -c "rm -f $CONF_DIR/$DOM.conf $TLS_DIR/$DOM.crt $TLS_DIR/$DOM.key && nginx -t && systemctl reload nginx" \
      || die "no se pudo quitar $DOM"
    echo "OK: $DOM retirado (el certificado de acme.sh, si existía, se conserva en /root/.acme.sh)"
    ;;

  *)
    cat <<'USO'
Uso: scripts/cert.sh <comando>

  issue  <dominio> [--dns|--wildcard]  emite por HTTP-01 (defecto) o DNS-01 (acme.sh + LE)
  import <dominio> <crt.pem> <key.pem> instala un certificado propio (manual, sin Let's Encrypt)
  renew                                fuerza la renovación de todos y recarga nginx
  list                                 muestra certificados, caducidad y server blocks
  remove <dominio>                     retira el server block y los ficheros

Variables: COMPOSE_FILE (def. docker-compose.systemd.yml), SVC (def. odoo)
USO
    exit 2
    ;;
esac
