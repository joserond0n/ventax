# Runbook — imágenes de los snapshots ventax

## Construir

```bash
git clone -b <rama> https://github.com/joserond0n/ventax.git && cd ventax
docker build -f docker/Dockerfile -t ghcr.io/joserond0n/ventax:<rama> .
```

Tiempo de referencia: 5–15 min la primera vez (descarga de `odoo:<serie>` + pip de los módulos).
Con `--build-arg INSTALL_EXTRA_REQUIREMENTS=0` se omite el stack Python de los módulos (imagen mínima).

## Levantar

```bash
cp docker/.env.example docker/.env
printf 'DB_PASSWORD=%s\n' "$(openssl rand -hex 32)" >> docker/.env
docker compose -f docker/docker-compose.yml up -d --build
docker compose -f docker/docker-compose.yml ps
curl -fsS http://127.0.0.1:8069/web/login >/dev/null && echo OK
```

## Instalar módulos en una base nueva

```bash
docker compose -f docker/docker-compose.yml run --rm odoo \
  odoo -d odoo -i <modulo1>,<modulo2> --without-demo=all --stop-after-init
```

## Fallos comunes

| Síntoma | Causa probable | Acción |
|---|---|---|
| `falta DB_PASSWORD` al hacer `up` | `docker/.env` inexistente o vacío | Crear desde `.env.example` y rellenar |
| Contenedor `odoo` reinicia en bucle | Módulo con dependencia Python ausente | Revisar `docker/requirements.txt` y añadir la dependencia; reconstruir |
| `psycopg2`/conexión rechazada | `db` aún arrancando | Esperar el healthcheck; `depends_on: service_healthy` ya lo cubre |
| Healthcheck 502 en `/web/login` | Módulo `web` no instalado o BD vacía | Instalar `base` con `-i base --stop-after-init` |
| Build largo o agotado | Stack Python de módulos de IA (`llama_index`, `chromadb`…) | Usar `INSTALL_EXTRA_REQUIREMENTS=0` y añadir solo lo necesario |

## Rollback

Las ramas de versión son inmutables: para volver atrás, reconstruir la imagen desde la rama anterior
y restaurar el dump de la base de datos previo al cambio. **Nunca** hacer downgrade de una base de
datos sin dump verificado.
