# syntax=docker/dockerfile:1.7
# Imagen personalizada VentaX 27 — Odoo 17.0 CE + módulos propios.
# Construir desde la raíz del repositorio:
#   docker build -f docker/Dockerfile -t ghcr.io/joserond0n/ventax:27 --build-arg ODOO_SERIES=17.0 .
ARG ODOO_SERIES=17.0
FROM odoo:${ODOO_SERIES}

USER root

# Sin capa apt: la imagen oficial ya aporta Python 3 y el healthcheck no necesita curl.
# Evita depender de repositorios de distribucion (Debian bullseye de odoo:16.0 esta EOL
# y el pool de debian-security ya devuelve 404 para las versiones fijadas).

# Módulos propios del proyecto, tal como están en producción (sin venv, sin caché).
COPY --chown=odoo:odoo addons_custom/ /mnt/extra-addons/

# Dependencias Python declaradas por los propios módulos.
# INSTALL_EXTRA_REQUIREMENTS=0 permite una imagen mínima sin el stack de IA.
ARG INSTALL_EXTRA_REQUIREMENTS=1
COPY --chown=odoo:odoo docker/requirements.txt /tmp/requirements.txt
RUN if [ "$INSTALL_EXTRA_REQUIREMENTS" = "1" ] && [ -s /tmp/requirements.txt ]; then \
      # Escalera tolerante: PEP 668 (externally-managed) y paquetes de Debian sin RECORD.\
      pip3 install --no-cache-dir --break-system-packages -r /tmp/requirements.txt \
      || pip3 install --no-cache-dir --break-system-packages --ignore-installed -r /tmp/requirements.txt \
      || pip3 install --no-cache-dir -r /tmp/requirements.txt; \
    fi \
 && rm -f /tmp/requirements.txt

# Configuración sin secretos: las credenciales entran por variables de entorno.
COPY --chown=odoo:odoo docker/odoo.conf /etc/odoo/odoo.conf

USER odoo

HEALTHCHECK --interval=30s --timeout=5s --start-period=90s --retries=5 \
  CMD python3 -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8069/web/login', timeout=5).status < 500 else 1)"

LABEL org.opencontainers.image.title="ghcr.io/joserond0n/ventax" \
      org.opencontainers.image.version="27" \
      org.opencontainers.image.source="https://github.com/joserond0n/ventax" \
      org.opencontainers.image.revision="modfp-c941000325510ee3" \
      org.opencontainers.image.licenses="LGPL-3.0-or-later" \
      com.armultis.snapshot="ventax27-server" \
      com.armultis.odoo-series="17.0" \
      com.armultis.snapshot-origin="/opt/ventax27/ventax27-server"

EXPOSE 8069
