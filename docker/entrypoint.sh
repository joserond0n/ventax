#!/bin/bash
# entrypoint.sh — VentaX 28 (Odoo 18.0 CE) · Eli Agent (AR Multiservices int. SRL)
# Sustituye al entrypoint de la imagen oficial: espera a PostgreSQL 16 y arranca Odoo
# con la configuración propia (/etc/odoo/odoo.conf, http 9800 / gevent 8078).
# Las credenciales de BD entran SIEMPRE por entorno; el .conf no lleva ninguna.
set -euo pipefail

DB_HOST="${DB_HOST:-${HOST:-db}}"
DB_PORT="${DB_PORT:-${PORT:-5432}}"
DB_USER="${DB_USER:-${USER:-odoo}}"
DB_PASSWORD="${DB_PASSWORD:-${PASSWORD:-}}"
ODOO_CONF_TPL="${ODOO_RC:-/etc/odoo/odoo.conf}"
WAIT_TIMEOUT="${DB_WAIT_TIMEOUT:-60}"
DATA_DIR="${ODOO_DATA_DIR:-/var/lib/odoo}"
ODOO_CONF="${ODOO_CONF_EFFECTIVE:-$DATA_DIR/odoo.conf}"

log() { printf '[entrypoint] %s\n' "$*"; }

# ── Render del .conf: la contraseña maestra entra por entorno, nunca del repo ──
if [ -z "${ODOO_ADMIN_PASSWD:-}" ]; then
  cat >&2 <<'EOF'
[entrypoint] ERROR: falta ODOO_ADMIN_PASSWD.
  Es la contraseña maestra (admin_passwd) del .conf de Odoo. No se versiona:
  ponla en docker/.env (modo 600) y arranca de nuevo. Sin ella Odoo quedaría con
  la contraseña por defecto de la distribución, que es peor que no arrancar.
EOF
  exit 1
fi
umask 077
# Anclado a la línea de la clave: el marcador puede aparecer en comentarios.
sed -E "s|^admin_passwd[[:space:]]*=.*|admin_passwd = ${ODOO_ADMIN_PASSWD}|" \
    "$ODOO_CONF_TPL" > "$ODOO_CONF"
log "configuración renderizada en $ODOO_CONF (admin_passwd desde entorno)"

# `docker compose run odoo odoo …` (costumbre de la imagen oficial) y `CMD ["odoo"]` meten un
# "odoo" de más: se descarta para no pasárselo a odoo-bin como parámetro desconocido.
if [ "${1:-}" = "odoo" ]; then shift; fi

# data_dir debe ser escribible por el usuario odoo (volumen vacío = root)
if [ ! -w "$DATA_DIR" ]; then
  log "ERROR: $DATA_DIR no es escribible por $(id -un) (uid $(id -u)). Revisa el volumen."
  exit 1
fi

# Espera activa a PostgreSQL: pg_isready no autentica, así que se usa psycopg2.
log "esperando PostgreSQL en ${DB_HOST}:${DB_PORT} (máx ${WAIT_TIMEOUT}s)"
python3 - "$DB_HOST" "$DB_PORT" "$DB_USER" "$DB_PASSWORD" "$WAIT_TIMEOUT" <<'PY'
import sys, time
import psycopg2
host, port, user, password, timeout = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4], int(sys.argv[5])
deadline = time.time() + timeout
while True:
    try:
        psycopg2.connect(host=host, port=port, user=user, password=password, dbname="postgres", connect_timeout=5).close()
        print(f"[entrypoint] PostgreSQL listo en {host}:{port}")
        break
    except Exception as exc:  # noqa: BLE001 - solo se registra el motivo
        if time.time() > deadline:
            print(f"[entrypoint] ERROR: PostgreSQL no responde tras {timeout}s: {exc}", file=sys.stderr)
            sys.exit(1)
        print(f"[entrypoint] esperando ({type(exc).__name__})…")
        time.sleep(2)
PY

# `odoo` sin argumentos = servidor. Con argumentos (`-d x -i base --stop-after-init`)
# se ejecuta ese comando con la misma configuración y las mismas credenciales.
log "arrancando: odoo --config=${ODOO_CONF} $*"
exec odoo --config="$ODOO_CONF" \
     --db_host="$DB_HOST" --db_port="$DB_PORT" \
     --db_user="$DB_USER" --db_password="$DB_PASSWORD" \
     "$@"
