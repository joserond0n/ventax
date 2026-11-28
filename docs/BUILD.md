# Construcción de la imagen `ghcr.io/joserond0n/ventax:28`

Serie Odoo: **18.0 CE**. Base: imagen oficial `odoo:18.0` (Ubuntu 24.04, Python 3.12, usuario `odoo`).

## Construir

```bash
docker build -f docker/Dockerfile -t ghcr.io/joserond0n/ventax:28 .
```

Variables de build:

| ARG | Defecto | Uso |
|---|---|---|
| `ODOO_SERIES` | `18.0` | Serie de la imagen base oficial |
| `INSTALL_EXTRA_REQUIREMENTS` | `1` | `0` = imagen mínima sin el stack Python de los módulos |

## Ejecutar

```bash
cp docker/.env.example docker/.env    # definir DB_PASSWORD
docker compose -f docker/docker-compose.yml up -d --build
```

**Primer arranque:** la base de datos está vacía, así que `GET /web/login` devuelve 500 hasta que se
inicialice. Es el comportamiento normal de Odoo, no un fallo de la imagen:

```bash
docker compose -f docker/docker-compose.yml run --rm odoo   odoo -d odoo -i base --without-demo=all --stop-after-init
curl -fsS http://127.0.0.1:8069/web/login >/dev/null && echo OK   # ahora 200
```

El healthcheck apunta a `/web/health` (proceso + conexión a la base), no a `/web/login`.

## Instalar un módulo en una base nueva

```bash
docker compose -f docker/docker-compose.yml run --rm odoo \
  odoo -d odoo -i <modulo> --without-demo=all --stop-after-init
```

## Dependencias de sistema

El `Dockerfile` instala solo `curl` (healthcheck). Si un módulo necesita librerías del sistema
(`python3-ldap`, `libldap2-dev`, `libsasl2-dev`, `wkhtmltopdf`…), añádelas al `RUN apt-get install`
del `Dockerfile` y documenta el cambio en el `CHANGELOG.md` del repositorio.

## Decisiones y límites

- `read_only: true` **no** se aplica: Odoo escribe `filestore` y sesiones en `/var/lib/odoo`.
  El resto del endurecimiento sí: `cap_drop: ALL`, `no-new-privileges`, red de BD `internal`,
  puerto publicado solo en `127.0.0.1`, límites de memoria y CPU declarados.
- El core de Odoo **no** se reconstruye aquí: se usa la imagen oficial de la serie. Para una
  reproducción byte a byte del servidor hay que aplicar además `patches/core-vs-upstream.patch`
  (ver `docs/SNAPSHOT.md`).
- La base de datos no se versiona. El snapshot contiene código, configuración sin secretos y el
  parche diferencial del core.
- **Límite conocido:** la imagen parte del core *oficial* de Odoo, así que **no** incluye el
  branding ni los ajustes de core del despliegue original (logos, favicon, scss, plantillas).
  Están en `patches/core-vs-upstream.patch` y solo se pueden aplicar sobre el commit base de Odoo
  que indica `MANIFEST.json`, no sobre la imagen `odoo:<serie>`.
