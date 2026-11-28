# syntax=docker/dockerfile:1.7
# Imagen personalizada VentaX 26 — Odoo 16.0 CE + módulos propios.
# Construir desde la raíz del repositorio:
#   docker build -f docker/Dockerfile -t ghcr.io/joserond0n/ventax:26 --build-arg ODOO_SERIES=16.0 .
ARG ODOO_SERIES=16.0
FROM odoo:${ODOO_SERIES}

USER root

# curl solo si la imagen base no lo trae: en series antiguas (Debian bullseye) el repositorio de
# seguridad ya devuelve 404 y `apt-get install curl` rompe el build sin necesidad.
RUN if ! command -v curl >/dev/null 2>&1; then \
      apt-get update \
      && apt-get install -y --no-install-recommends curl \
      && rm -rf /var/lib/apt/lists/* ; \
    fi

# Módulos propios del proyecto, tal como están en producción (sin venv, sin caché).
COPY --chown=odoo:odoo addons_custom/ /mnt/extra-addons/

# Dependencias Python declaradas por los propios módulos.
# INSTALL_EXTRA_REQUIREMENTS=0 permite una imagen mínima sin el stack de IA.
ARG INSTALL_EXTRA_REQUIREMENTS=1
COPY --chown=odoo:odoo docker/requirements.txt /tmp/requirements.txt
# Tres trampas conocidas de la base oficial, resueltas en tiempo de build porque la imagen cambia
# según la serie (Debian 11 con pip 20 en la 16; Ubuntu 24.04 con pip 24 en la 18/19):
#  1. PEP 668: el Python del sistema puede ser "externally managed" -> --break-system-packages.
#     Ese flag no existe antes de pip 23, así que se comprueba antes de usarlo.
#  2. typing_extensions/idna/urllib3 vienen del paquete Debian SIN RECORD: pip no puede
#     desinstalarlas. --ignore-installed instala la copia en /usr/local, que va antes en sys.path.
RUN if [ "$INSTALL_EXTRA_REQUIREMENTS" = "1" ] && [ -s /tmp/requirements.txt ]; then \
      PIPFLAGS="--no-cache-dir --ignore-installed"; \
      if pip3 install --help 2>&1 | grep -q -- "--break-system-packages"; then \
        PIPFLAGS="$PIPFLAGS --break-system-packages"; \
      fi; \
      echo "pip3 install $PIPFLAGS"; \
      pip3 install $PIPFLAGS -r /tmp/requirements.txt ; \
    fi \
 && rm -f /tmp/requirements.txt

# Configuración sin secretos: las credenciales entran por variables de entorno.
COPY --chown=odoo:odoo docker/odoo.conf /etc/odoo/odoo.conf

USER odoo

HEALTHCHECK --interval=30s --timeout=5s --start-period=90s --retries=5 \
  CMD curl -fsS http://127.0.0.1:8069/web/health >/dev/null || exit 1

LABEL org.opencontainers.image.title="ghcr.io/joserond0n/ventax" \
      org.opencontainers.image.version="26" \
      org.opencontainers.image.source="https://github.com/joserond0n/ventax" \
      org.opencontainers.image.revision="modfp-cbbb79f24e4cfcae" \
      org.opencontainers.image.licenses="LGPL-3.0-or-later" \
      com.armultis.snapshot="ventax26-server" \
      com.armultis.odoo-series="16.0" \
      com.armultis.snapshot-origin="/opt/ventax26/ventax26-server"

EXPOSE 8069
