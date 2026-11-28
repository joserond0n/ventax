# ventax29-server — VentaX 29 - Odoo 19.0 CE

Snapshot versionado de **/opt/ventax29/ventax29-server** (servidor EliAgentLabServer), generado el 2026-11-28.

| Dato | Valor |
|---|---|
| Serie Odoo | **19.0** (edición CE) |
| Commit upstream | `4d67612be65d9c510ad670d8d62cc923d3f6ef1f` |
| Módulos en `addons_custom` | 79 |
| Parche de core | `patches/core-vs-upstream.patch` (757334 líneas, sha256 `c66b91dc22e90d73…`) |
| Tamaño | 310M |

## Qué versiona este repo

- `addons_custom/`: los módulos propios del proyecto, tal como están en producción (sin `__pycache__`, sin `.pyc`, sin zips).
- `patches/core-vs-upstream.patch`: diferencia del core de Odoo respecto al commit upstream indicado. Sin esto el snapshot no es reproducible.
- `patches/untracked-core-files.txt`: archivos del core añadidos a mano fuera de `addons_custom`.
- `config/odoo.conf.template`: configuración con los secretos sustituidos por variables de entorno.

**No incluye** `addons_enterprise`: es un área de referencia, no forma parte del despliegue CE.

## Reconstruir el entorno

```bash
git clone --depth 50 -b 19.0 https://github.com/odoo/odoo.git odoo-src
cd odoo-src && git checkout 4d67612be65d9c510ad670d8d62cc923d3f6ef1f
mkdir -p addons_custom && cp -r ../ventax29-server/addons_custom/* addons_custom/
patch -p1 < ../ventax29-server/patches/core-vs-upstream.patch
cp ../ventax29-server/config/odoo.conf.template /etc/odoo/odoo.conf   # exportar las variables antes
```

Detalle y límites: `docs/SNAPSHOT.md`.

## Imagen Docker

Rama **`29`** del repositorio `ventax` (serie Odoo 19.0 CE). Imagen: `ghcr.io/joserond0n/ventax:29`.

```bash
git clone -b 29 https://github.com/joserond0n/ventax.git ventax-29
cd ventax-29
docker build -f docker/Dockerfile -t ghcr.io/joserond0n/ventax:29 .
cp docker/.env.example docker/.env && echo "DB_PASSWORD=$(openssl rand -hex 32)" >> docker/.env
docker compose -f docker/docker-compose.yml up -d
```

Detalle y límites: `docs/BUILD.md`.

## Ramas de este repositorio

Cada rama es un snapshot completo e independiente de un proyecto desplegado (historias no
relacionadas a propósito). La rama `main` solo contiene el índice del repositorio.

## Autoría y asistencia

Snapshot, documentación y automatización generados con asistencia de **Eli Agent**
(AR Multiservices int. SRL) bajo dirección de Jose Anibal Rondon. La validación, la decisión de
publicar y cualquier paso a producción son del propietario. Alcance real, con lo que hizo y lo que
no hizo el agente: `docs/AI_ASSISTANCE.md`.
