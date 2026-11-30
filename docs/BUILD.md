# Construcción de la imagen VentaX 28 (Odoo 18.0 CE, imagen propia)

Serie **18.0 CE**. Base **`python:3.12-slim-bookworm`** — *no* se usa ninguna imagen de Odoo.
La imagen lleva el árbol completo del despliegue: core `odoo/`, `addons/` de la serie y
`addons_custom/` (módulos propios, con precedencia). PostgreSQL 16 + pgvector corre aparte.

Decisiones y riesgos: `docs/adr/0001` (imagen propia), `0002` (puertos/límites), `0003` (pgvector).

## Construir

```bash
# imagen de producción (stack Python completo de los módulos, incluido IA)
docker build -f docker/Dockerfile -t ventax:28 .

# imagen mínima (sin stack de IA): arranca Odoo y sirve para laboratorio
docker build -f docker/Dockerfile --build-arg INSTALL_EXTRA_REQUIREMENTS=0 -t ventax:28-min .

# usar la imagen publicada en GHCR (no requiere construir ni clonar el árbol completo)
docker compose -f docker/docker-compose.yml pull
docker compose -f docker/docker-compose.yml up -d --no-build

# publicar una construcción local en tu propio registro
docker tag ventax:28 ghcr.io/joserond0n/ventax:28 && docker push ghcr.io/joserond0n/ventax:28
```

| ARG | Defecto | Uso |
|---|---|---|
| `PYTHON_TAG` | `3.12-slim-bookworm` | etiqueta de la base Debian/Python |
| `INSTALL_EXTRA_REQUIREMENTS` | `1` | `0` = imagen mínima sin el stack de IA de `llm_*` |

## Ejecutar

```bash
cp docker/.env.example docker/.env && chmod 600 docker/.env
# DB_PASSWORD=$(openssl rand -hex 32)  ← editar antes de arrancar
docker compose -f docker/docker-compose.yml up -d --build
```

Puertos: **9800** http (el del `.conf`) y **8078** gevent/websocket. PostgreSQL no se publica.

### Primer arranque (BD vacía)

```bash
# dbfilter = ^%h ⇒ el nombre de la BD debe coincidir con el Host con el que se entra.
docker compose -f docker/docker-compose.yml run --rm odoo \
  -d localhost -i base --without-demo=all --stop-after-init
docker compose -f docker/docker-compose.yml up -d odoo
curl -fsS -H 'Host: localhost' http://127.0.0.1:9800/web/login >/dev/null && echo OK
```

El healthcheck usa `/web/health` (proceso + conexión a la BD), no `/web/login`.

### Instalar módulos propios

```bash
docker compose -f docker/docker-compose.yml run --rm odoo \
  -d localhost -i llm,llm_knowledge,auditlog --without-demo=all --stop-after-init
docker compose -f docker/docker-compose.yml restart odoo   # recarga el registro
```

Los módulos `llm_*` necesitan `pgvector`; está garantizado por `docker/pgvector-init.sql` en la BD
inicial y por `CREATE EXTENSION IF NOT EXISTS vector` en BD nuevas (ver ADR-0003).

## Laboratorio

```bash
docker compose -f docker-compose.lab.yml up -d                      # BD desechable (tmpfs)
docker compose -f docker-compose.lab.yml --profile lab run --rm lab-gate   # gate funcional
docker compose -f docker-compose.lab.yml --profile zap run --rm zap        # DAST baseline
```

Resultados medidos: `docs/lab/LAST_TEST_REPORT.md`. Arquitectura del lab:
`docs/lab/LAB_ARCHITECTURE.md`.

## Estructura de la imagen

```
/opt/venv                      dependencias Python (etapa pybuild)
/opt/odoo/odoo                core del árbol (contiene odoo/addons/base)
/opt/odoo/odoo-bin            lanzador del árbol
/opt/addons                   605 módulos oficiales de la serie 18.0
/opt/addons-custom            113 módulos propios  ← precedencia en addons_path
/etc/odoo/odoo.conf           configuración del propietario (9800 / 8078 / workers 4)
/usr/local/bin/odoo           wrapper → python3 /opt/odoo/odoo-bin (PYTHONPATH=/opt/odoo)
/usr/local/bin/entrypoint.sh  espera PostgreSQL y arranca Odoo; traduce DB_* a --db_*
/var/lib/odoo                 filestore y sesiones (volumen, uid 999)
```

## Notas de operación

- `read_only: true` **no** se aplica: Odoo escribe filestore y sesiones en `/var/lib/odoo`.
  El resto del endurecimiento sí: `cap_drop: ALL`, `no-new-privileges`, `tmpfs /tmp`, BD en red
  interna sin puertos, límites de memoria y CPU declarados.
- El `.conf` del propietario incluye `db_maxcon` (clave inexistente; la válida es `db_maxconn`):
  medido en el contenedor, `db_maxcon` queda inerte y el efectivo es `db_maxconn = 64`, **sin aviso
  en el log**. Se conserva tal cual está documentado en ADR-0002.
- Un volumen `odoo-data` de un contenedor anterior conserva el filestore: al cambiar de imagen,
  revisar que `data_dir` y el uid del proceso sigan siendo 999.
- Multi-arquitectura: el Dockerfile es agnóstico, pero compilar `arm64` bajo QEMU obliga a compilar
  ruedas nativas (lxml, gevent, psycopg2) y multiplica el tiempo de build. El workflow usa
  `amd64`; para `arm64` construir en un host ARM real.
