# syntax=docker/dockerfile:1.7
# ═══════════════════════════════════════════════════════════════════════════════
# Imagen 100% personalizada VentaX 28 — Odoo 18.0 CE
#   · NO usa ninguna imagen de Odoo como base: base propia python:3.12-slim-bookworm.
#   · El árbol del despliegue entra COMPLETO: core `odoo/`, `addons/` de la serie y
#     `addons_custom/` (módulos propios). Nada se descarga de odoo/odoo en tiempo de build.
#   · Los módulos propios TIENEN PRECEDENCIA sobre los oficiales del mismo nombre
#     (orden de `addons_path`: /opt/addons-custom primero).
#   · PostgreSQL 16 + pgvector corre aparte (docker-compose.yml); aquí no hay BD.
#   · Build local:  docker build -f docker/Dockerfile -t ventax:28 .
#     Sin stack de IA (rápido): --build-arg INSTALL_EXTRA_REQUIREMENTS=0
# ═══════════════════════════════════════════════════════════════════════════════

ARG PYTHON_TAG=3.12-slim-bookworm

# ───────────────────────── Etapa 1: dependencias Python ───────────────────────
FROM python:${PYTHON_TAG} AS pybuild

ENV PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    VIRTUAL_ENV=/opt/venv \
    PATH=/opt/venv/bin:$PATH

# Cadena de compilación para psycopg2 (libpq), lxml (libxml2/libxslt), python-ldap
# (libldap/libsasl2), libsass (c++), Pillow (jpeg/png/freetype) y cryptography.
RUN apt-get update && apt-get install -y --no-install-recommends \
      build-essential \
      libpq-dev \
      libxml2-dev libxslt1-dev \
      libjpeg62-turbo-dev libpng-dev libtiff-dev libfreetype6-dev \
      libsasl2-dev libldap2-dev libssl-dev \
      libffi-dev zlib1g-dev libevent-dev \
      libopenjp2-7-dev \
    && rm -rf /var/lib/apt/lists/*

RUN python -m venv "$VIRTUAL_ENV" && pip install --upgrade pip setuptools wheel

# 1) Dependencias del core de Odoo 18.0 (requirements.txt del árbol).
COPY requirements.txt /tmp/odoo-requirements.txt
RUN pip install -r /tmp/odoo-requirements.txt

# 2) Dependencias declaradas por los módulos propios (stack de IA incluido).
#    INSTALL_EXTRA_REQUIREMENTS=0 produce una imagen mínima funcional (sin IA).
ARG INSTALL_EXTRA_REQUIREMENTS=1
COPY docker/requirements.txt /tmp/modules-requirements.txt
RUN if [ "$INSTALL_EXTRA_REQUIREMENTS" = "1" ]; then \
      pip install -r /tmp/modules-requirements.txt ; \
    else \
      echo "INSTALL_EXTRA_REQUIREMENTS=0: stack de módulos omitido" ; \
    fi

# ───────────────────────── Etapa 2: runtime mínimo ────────────────────────────
FROM python:${PYTHON_TAG} AS runtime

LABEL org.opencontainers.image.title="VentaX 28 — Odoo 18.0 CE (imagen propia)" \
      org.opencontainers.image.description="Odoo 18.0 CE con core + addons + módulos propios; PostgreSQL 16 + pgvector en el stack." \
      org.opencontainers.image.version="28" \
      org.opencontainers.image.revision="28" \
      org.opencontainers.image.source="https://github.com/joserond0n/ventax/tree/28" \
      org.opencontainers.image.licenses="LGPL-3.0-or-later" \
      com.armultis.odoo-series="18.0" \
      com.armultis.base-image="python:3.12-slim-bookworm" \
      com.armultis.tree="full (core+addons+addons_custom)" \
      com.armultis.database="postgresql16+pgvector"

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    VIRTUAL_ENV=/opt/venv \
    PATH=/opt/venv/bin:$PATH \
    PYTHONPATH=/opt/odoo \
    ODOO_RC=/etc/odoo/odoo.conf \
    ODOO_DATA_DIR=/var/lib/odoo

# Solo librerías de ejecución + herramientas de operación. `wkhtmltopdf` es la que
# genera los PDF de Odoo; `postgresql-client` trae pg_isready para el arranque.
RUN apt-get update && apt-get install -y --no-install-recommends \
      libpq5 \
      libxml2 libxslt1.1 \
      libjpeg62-turbo libpng16-16 libtiff6 libfreetype6 libopenjp2-7 \
      libsasl2-2 libldap-2.5-0 libssl3 \
      libmagic1 zlib1g libevent-2.1-7 \
      curl ca-certificates tini \
      postgresql-client \
      wkhtmltopdf \
      fonts-dejavu-core fonts-liberation fonts-noto-core \
    && apt-get upgrade -y \
    && rm -rf /var/lib/apt/lists/*

# Usuario sin privilegios (uid fijo para que los volúmenes no exijan chown).
RUN groupadd --gid 999 odoo \
 && useradd --uid 999 --gid 999 --create-home --home-dir /var/lib/odoo --shell /usr/sbin/nologin odoo

COPY --from=pybuild /opt/venv /opt/venv

# ── Árbol del despliegue, completo y propio ──────────────────────────────────
# odoo/           → paquete core (incluye odoo/addons/base, imprescindible)
# addons/         → módulos de la serie 18.0
# addons_custom/  → módulos propios (precedencia en addons_path)
COPY --chown=root:root odoo/ /opt/odoo/odoo/
COPY --chown=root:root odoo-bin /opt/odoo/odoo-bin
COPY --chown=root:root addons/ /opt/addons/
COPY --chown=root:root addons_custom/ /opt/addons-custom/

# Configuración del despliegue (puerto 9800, dbfilter ^%h, workers 4…).
COPY --chown=root:root docker/odoo.conf /etc/odoo/odoo.conf
COPY --chown=root:root docker/entrypoint.sh /usr/local/bin/entrypoint.sh
# Lanzador `odoo`: la imagen no hereda el de odoo:*, así que se aporta aquí.
# PYTHONPATH=/opt/odoo hace que `import odoo` resuelva al core del árbol copiado.
RUN printf '#!/bin/sh\nexec python3 /opt/odoo/odoo-bin "$@"\n' > /usr/local/bin/odoo \
 && chmod 0755 /usr/local/bin/odoo /usr/local/bin/entrypoint.sh \
 && install -d -o odoo -g odoo -m 0750 /var/lib/odoo

USER odoo
WORKDIR /var/lib/odoo

# 9800 = http (el del .conf) · 8078 = gevent/websocket
EXPOSE 9800 8078

HEALTHCHECK --interval=30s --timeout=5s --start-period=120s --retries=5 \
  CMD curl -fsS "http://127.0.0.1:${HTTP_PORT:-9800}/web/health" >/dev/null || exit 1

ENTRYPOINT ["/usr/bin/tini", "--", "/usr/local/bin/entrypoint.sh"]
# Sin CMD: cualquier argumento que reciba el contenedor se pasa a Odoo tal cual
# (`up` → servidor; `run --rm odoo -d x -i base --stop-after-init` → inicialización).
CMD []
