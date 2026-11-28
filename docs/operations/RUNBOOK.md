# Runbook — VentaX 27 (Odoo 17.0 CE)

## Construir

```bash
docker build -f docker/Dockerfile -t ghcr.io/joserond0n/ventax:27 .
```

## Levantar

```bash
cp docker/.env.example docker/.env
printf 'DB_PASSWORD=%s\n' "$(openssl rand -hex 32)" >> docker/.env
docker compose -f docker/docker-compose.yml up -d --build
curl -fsS http://127.0.0.1:8069/web/login >/dev/null && echo OK
```

## Instalar módulos en una base nueva

```bash
docker compose -f docker/docker-compose.yml run --rm odoo \
  odoo -d odoo -i <modulo> --without-demo=all --stop-after-init
```

## Fallos comunes

| Síntoma | Causa | Acción |
|---|---|---|
| `falta DB_PASSWORD` | No existe `docker/.env` | Crearlo desde `.env.example` |
| Contenedor en bucle de reinicio | Dependencia Python ausente | Revisar `docker/requirements.txt`, reconstruir |
| `/web/login` no responde | Base de datos vacía o `db` arrancando | Esperar el healthcheck; instalar `base` |
| Build muy largo | Stack Python de módulos de IA | `--build-arg INSTALL_EXTRA_REQUIREMENTS=0` |

## Rollback

Reconstruir la imagen desde el commit anterior de esta rama y restaurar el dump previo de la base de
datos. Nunca hacer downgrade sin dump verificado.
