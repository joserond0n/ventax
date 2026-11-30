# Arquitectura del laboratorio — VentaX 28

Servidor: **EliAgentLabServer** (`ssh lab`, `armultiservices.sytes.net:9808`) · Hyper-V · Ubuntu 24.04
· 2 vCPU Intel i5-6500T · 7,8 GiB RAM · Docker 29.10.1 + compose v5.8.1.

Todo el trabajo de laboratorio (builds, compose, suites, DAST) se ejecuta en ese servidor, nunca en
el sandbox Hermes (aarch64, sin root ni daemon). Clones en `/srv/eli-git/<repo>`; evidencias en
`/srv/lab/reports`; el árbol de trabajo de esta tarea vive en `/srv/eli-git/ventax-probe`.

## Piezas del laboratorio

| Pieza | Qué es | Puerto |
|---|---|---|
| `docker/docker-compose.yml` | stack de referencia: `pgvector/pgvector:pg16` + imagen propia `ventax:28` | 9800 http · 8078 gevent |
| `docker-compose.lab.yml` | laboratorio efímero: BD en `tmpfs`, `lab-gate`, ZAP baseline | 19800 → 9800 (solo 127.0.0.1) |
| `docker/Dockerfile` | imagen propia en dos etapas sobre `python:3.12-slim-bookworm` | — |
| `docker/entrypoint.sh` | espera PostgreSQL (psycopg2) y arranca Odoo con `DB_*` | — |
| `docker/pgvector-init.sql` | `CREATE EXTENSION IF NOT EXISTS vector` en la BD inicial | — |

## Redes y aislamiento

```
edge (bridge)   ── odoo  ── 9800/8078 publicados
dbnet (internal) ── db (pgvector/pg16, sin puertos)   ← odoo también vive aquí
```

`dbnet` es `internal: true`: el servicio de datos no tiene salida a Internet ni puertos publicados.
El laboratorio (`docker-compose.lab.yml`) usa `labnet` y monta la BD en `tmpfs`, de modo que cada
ejecución parte de cero y no toca datos reales.

## Levantar el laboratorio en menos de 15 minutos

```bash
cd /srv/eli-git/ventax-probe
docker build -f docker/Dockerfile --build-arg INSTALL_EXTRA_REQUIREMENTS=0 -t ventax:28-min .

docker compose -f docker-compose.lab.yml up -d db-lab           # BD desechable
docker compose -f docker-compose.lab.yml --profile lab run --rm lab-gate   # base + vector
docker compose -f docker-compose.lab.yml --profile lab up -d odoo-lab
curl -fsS -H 'Host: localhost' http://127.0.0.1:19800/web/login >/dev/null && echo LISTO
```

## Verificaciones que ejecuta el laboratorio

1. **Imagen**: usuario `999`, ausencia de root, presencia de `/opt/odoo/odoo/addons/base`,
   `/opt/addons-custom`, `http_port = 9800` y `dbfilter = ^%h` en el `.conf`.
2. **Base de datos**: `pgvector` en `pg_available_extensions`, `CREATE EXTENSION`, índice HNSW y
   operador de distancia coseno.
3. **Odoo**: instalación de `base` con `--without-demo=all` sobre BD nueva, `GET /web/login` 200
   con `Host` correcto (por `dbfilter = ^%h`) y `/web/health` verde.
4. **DAST**: `zap-baseline.py` contra `/web/login` (PASS/WARN/FAIL en el informe).

## Límites conocidos

- 2 vCPU: **un build pesado a la vez**. El build mínimo tarda ~6 min; el completo (stack de IA) es
  sensiblemente mayor y se lanza de noche o en segundo plano.
- La BD del laboratorio es desechable: `tmpfs` de 512 MB; no sirve para volúmenes de datos reales.
- ZAP baseline no autentica: no cubre la superficie de backend. Un escaneo autenticado requiere
  usuario de prueba y queda fuera de este alcance.
