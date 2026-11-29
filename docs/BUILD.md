# Construcción de la imagen `ghcr.io/joserond0n/ventax:27`

Serie Odoo: **17.0 CE**. Base: imagen oficial `odoo:17.0` (Ubuntu 24.04, Python 3.12, usuario `odoo`).

## Construir

```bash
# nativa (la arquitectura del host)
docker build -f docker/Dockerfile -t ghcr.io/joserond0n/ventax:27 .

# multi-arquitectura (x86 + ARM) y subida al registro
docker buildx build --platform linux/amd64,linux/arm64 \
  -f docker/Dockerfile -t ghcr.io/joserond0n/ventax:27 --push .
```

Variables de build:

| ARG | Defecto | Uso |
|---|---|---|
| `ODOO_SERIES` | `17.0` | Serie de la imagen base oficial |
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
- **La imagen lleva el árbol completo del despliegue**: `odoo/` (core con branding y ajustes),
  `addons/` (módulos base de la serie) y `addons_custom/` (módulos propios). No depende de que el
  core venga de la imagen oficial: se **reemplaza** por el del servidor.
- La base oficial `odoo:<serie>` aporta solo el sistema operativo, Python y las extensiones
  compiladas de esa serie; el código Python se copia del repositorio.
- **Multi-arquitectura:** la imagen se construye para `linux/amd64` y `linux/arm64` con el mismo
  `Dockerfile`. No hay nada compilado dentro del árbol, así que la misma receta produce una imagen
  equivalente en x86 y en ARM (servidores Ampere/Graviton, Oracle A1, Raspberry Pi 4/5 de 64 bits).
- La base de datos no se versiona.
- `patches/core-vs-upstream.patch` se conserva como evidencia del delta respecto al upstream y para
  auditoría; la imagen ya no lo necesita porque trae el core completo.
