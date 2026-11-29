# syntax=docker/dockerfile:1.7
# Imagen personalizada VentaX 29 — Odoo 19.0 CE con el ÁRBOL COMPLETO del despliegue
# (core `odoo/` + `addons/` + módulos propios), no solo los módulos.
# Multi-arquitectura: la base `odoo:<serie>` existe para linux/amd64 y linux/arm64 y el core se copia
# como código Python, así la MISMA imagen sirve en x86 y en ARM sin recompilar.
#   docker build -f docker/Dockerfile -t ghcr.io/joserond0n/ventax:29 .
#   docker buildx build --platform linux/amd64,linux/arm64 -f docker/Dockerfile -t ... --push .
ARG ODOO_SERIES=19.0
FROM odoo:${ODOO_SERIES}

USER root

# curl solo si la imagen base no lo trae: en series antiguas (Debian bullseye) el repositorio de
# seguridad ya devuelve 404 y `apt-get install curl` rompe el build sin necesidad.
RUN if ! command -v curl >/dev/null 2>&1; then \
      apt-get update \
      && apt-get install -y --no-install-recommends curl \
      && rm -rf /var/lib/apt/lists/* ; \
    fi

# ── Core EXACTO del despliegue ───────────────────────────────────────────────
# Se borra el core de la imagen oficial y se copia el del servidor: mismo código, mismos parches
# de branding y mismas versiones de módulos base. Odoo es Python puro aquí, así que vale igual en
# amd64 y arm64 (las extensiones compiladas viven en site-packages y vienen de la base oficial).
RUN rm -rf /usr/lib/python3/dist-packages/odoo
COPY --chown=root:root odoo/ /usr/lib/python3/dist-packages/odoo/
# Módulos base de la serie (los 474-605 de `addons/`), junto a `odoo/addons/base`.
COPY --chown=root:root addons/ /usr/lib/python3/dist-packages/odoo/addons/


# ── Módulos propios y raíces de addons adicionales ───────────────────────────
# OJO: la imagen oficial declara VOLUME /mnt/extra-addons. Copiar los módulos ahí los deja
# TAPADOS por un volumen anónimo (y Compose reutiliza el del contenedor anterior al recrear),
# además de desaparecer si alguien monta un volumen vacío. Van a /opt/addons, que es del image.
COPY --chown=odoo:odoo addons_custom/ /opt/addons/
COPY --chown=odoo:odoo addons_industry/ /opt/addons/addons_industry/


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

# ── Versiones exactas del servidor de producción ─────────────────────────────
# Fija las versiones del entorno del servidor (152 paquetes). Va DESPUÉS de las
# dependencias de los módulos para que los pins ganen, y se verifica en el build.
COPY --chown=root:root docker/requirements.pinned.txt /tmp/pinned.txt
RUN PIPFLAGS="--no-cache-dir --prefer-binary --ignore-installed"; \
    if pip3 install --help 2>&1 | grep -q -- "--break-system-packages"; then \
      PIPFLAGS="$PIPFLAGS --break-system-packages"; \
    fi; \
    pip3 install $PIPFLAGS -r /tmp/pinned.txt
# Falla el build si alguna versión fijada no queda instalada en ESA versión.
COPY --chown=root:root docker/verify_pins.py /tmp/verify_pins.py
RUN python3 /tmp/verify_pins.py /tmp/pinned.txt \
 && rm -f /tmp/pinned.txt /tmp/verify_pins.py

# Los módulos pueden subir `cryptography` por encima de lo que soporta el `pyOpenSSL` de la base y
# dejar la imagen rota al importar (AttributeError: module 'lib' has no attribute 'GEN_EMAIL').
# Solo se toca si de verdad está roto, y SIEMPRE con wheels: subir pyOpenSSL/cryptography a ciegas
# obliga a compilar desde fuente (necesita Rust) en las series antiguas y rompe el build.
RUN if ! python3 -c "from OpenSSL import crypto" 2>/dev/null; then \
      PIPFLAGS="--no-cache-dir --only-binary=:all:"; \
      if pip3 install --help 2>&1 | grep -q -- "--break-system-packages"; then \
        PIPFLAGS="$PIPFLAGS --break-system-packages"; \
      fi; \
      echo "pyOpenSSL/cryptography desalineados: realineando con wheels"; \
      pip3 install $PIPFLAGS -U pyOpenSSL cryptography; \
      python3 -c "from OpenSSL import crypto; print('pyOpenSSL OK')"; \
    fi

# Configuración sin secretos: las credenciales entran por variables de entorno.
COPY --chown=odoo:odoo docker/odoo.conf /etc/odoo/odoo.conf

USER odoo

HEALTHCHECK --interval=30s --timeout=5s --start-period=90s --retries=5 \
  CMD curl -fsS http://127.0.0.1:8069/web/health >/dev/null || exit 1

LABEL org.opencontainers.image.title="ghcr.io/joserond0n/ventax" \
      org.opencontainers.image.version="29" \
      org.opencontainers.image.source="https://github.com/joserond0n/ventax" \
      org.opencontainers.image.revision="modfp-c729b292e6898cfb" \
      org.opencontainers.image.licenses="LGPL-3.0-or-later" \
      com.armultis.snapshot="ventax29-server" \
      com.armultis.odoo-series="19.0" \
      com.armultis.snapshot-origin="/opt/ventax29/ventax29-server" \
      com.armultis.tree="full" \
      org.opencontainers.image.architecture="${TARGETARCH}"

EXPOSE 8069
