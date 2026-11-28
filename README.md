# ventax27-server — VentaX 27 - Odoo 17.0 CE

Snapshot versionado de **/opt/ventax27/ventax27-server** (servidor EliAgentLabServer), generado el 2026-11-28.

| Dato | Valor |
|---|---|
| Serie Odoo | **17.0** (edición CE) |
| Commit upstream | `97d8fdbcd363e17569ac420049989959258aa0b7` |
| Módulos en `addons_custom` | 361 |
| Parche de core | `patches/core-vs-upstream.patch` (659825 líneas, sha256 `7b557c1fba68af9b…`) |
| Tamaño | 830M |

## Qué versiona este repo

- `addons_custom/`: los módulos propios del proyecto, tal como están en producción (sin `__pycache__`, sin `.pyc`, sin zips).
- `patches/core-vs-upstream.patch`: diferencia del core de Odoo respecto al commit upstream indicado. Sin esto el snapshot no es reproducible.
- `patches/untracked-core-files.txt`: archivos del core añadidos a mano fuera de `addons_custom`.
- `config/odoo.conf.template`: configuración con los secretos sustituidos por variables de entorno.

**No incluye** `addons_enterprise`: es un área de referencia, no forma parte del despliegue CE.

## Reconstruir el entorno

```bash
git clone --depth 50 -b 17.0 https://github.com/odoo/odoo.git odoo-src
cd odoo-src && git checkout 97d8fdbcd363e17569ac420049989959258aa0b7
mkdir -p addons_custom && cp -r ../ventax27-server/addons_custom/* addons_custom/
patch -p1 < ../ventax27-server/patches/core-vs-upstream.patch
cp ../ventax27-server/config/odoo.conf.template /etc/odoo/odoo.conf   # exportar las variables antes
```

Detalle y límites: `docs/SNAPSHOT.md`.

## Imagen Docker

Rama **`27`** del repositorio `ventax` (serie Odoo 17.0 CE). Imagen: `ghcr.io/joserond0n/ventax:27`.

```bash
git clone -b 27 https://github.com/joserond0n/ventax.git ventax-27
cd ventax-27
docker build -f docker/Dockerfile -t ghcr.io/joserond0n/ventax:27 .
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
