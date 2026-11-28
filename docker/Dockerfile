# syntax=docker/dockerfile:1.7
# Imagen personalizada VentaX 28 — Odoo 18.0 CE + módulos propios.
# Construir desde la raíz del repositorio:
#   docker build -f docker/Dockerfile -t ghcr.io/joserond0n/ventax:28 --build-arg ODOO_SERIES=18.0 .
ARG ODOO_SERIES=18.0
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
# Dos trampas conocidas de la base oficial (Ubuntu 24.04 / Debian):
#  - PEP 668: el Python del sistema es "externally managed" -> --break-system-packages.
#  - typing_extensions viene del paquete Debian sin RECORD y pip no puede desinstalarlo.
RUN if [ "$INSTALL_EXTRA_REQUIREMENTS" = "1" ] && [ -s /tmp/requirements.txt ]; then \
      (pip3 install --no-cache-dir --break-system-packages --ignore-installed typing_extensions \
        || true) \
      && pip3 install --no-cache-dir --break-system-packages -r /tmp/requirements.txt ; \
    fi \
 && rm -f /tmp/requirements.txt

# Configuración sin secretos: las credenciales entran por variables de entorno.
COPY --chown=odoo:odoo docker/odoo.conf /etc/odoo/odoo.conf

USER odoo

HEALTHCHECK --interval=30s --timeout=5s --start-period=90s --retries=5 \
  CMD curl -fsS http://127.0.0.1:8069/web/health >/dev/null || exit 1

LABEL org.opencontainers.image.title="ghcr.io/joserond0n/ventax" \
      org.opencontainers.image.version="28" \
      org.opencontainers.image.source="https://github.com/joserond0n/ventax" \
      org.opencontainers.image.revision="modfp-c0a88824964b6a75" \
      org.opencontainers.image.licenses="LGPL-3.0-or-later" \
      com.armultis.snapshot="ventax28-server" \
      com.armultis.odoo-series="18.0" \
      com.armultis.snapshot-origin="/opt/ventax28/ventax28-server"

EXPOSE 8069
