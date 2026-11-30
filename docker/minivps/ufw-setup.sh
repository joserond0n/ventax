#!/bin/bash
# ufw-setup.sh — firewall INTERNO del contenedor mini-VPS.
#
# Alcance real (verificado en el laboratorio): ufw dentro del contenedor filtra el tráfico
# que entra por eth0 del netns (22/80/443). NO decide qué publica Docker en el host: eso se
# controla en el host (cadena DOCKER-USER) o no publicando el puerto en el compose.
set -euo pipefail

ALLOW_SSH_PORT="${SSH_PORT_INTERNAL:-22}"
log() { printf '[ufw] %s\n' "$*"; }

ufw --force reset >/dev/null 2>&1 || true
ufw default deny incoming >/dev/null
ufw default allow outgoing >/dev/null
ufw default deny routed >/dev/null 2>&1 || true

ufw allow "${ALLOW_SSH_PORT}/tcp" comment 'ssh' >/dev/null
ufw allow 80/tcp  comment 'http'  >/dev/null
ufw allow 443/tcp comment 'https' >/dev/null
# Odoo directo y websocket: NO se abren aquí a propósito. Solo entran por nginx
# (127.0.0.1) y por la red de compose. Si necesitas exponerlos, hazlo en el compose.

ufw --force enable >/dev/null
log "activo — reglas:"
ufw status numbered | sed 's/^/    /'
