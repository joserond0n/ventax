# Changelog

Formato: [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/) · versionado por rama
(`26`→Odoo 16, `27`→17, `28`→18, `29`→19). Cada rama mantiene su propio historial.

## [28] — 2026-11-29

### Cambiado

- **Imagen propia**: se elimina `FROM odoo:18.0` y se construye en dos etapas sobre
  `python:3.12-slim-bookworm` con el árbol completo del despliegue (core `odoo/`, `addons/` y
  `addons_custom/`). Ver `docs/adr/0001-imagen-propia-python-slim.md`.
- **PostgreSQL 16 + pgvector** en el stack (`pgvector/pgvector:pg16`); antes `postgres:15`, que no
  tiene la extensión `vector` que requieren los módulos `llm_*`. Ver `docs/adr/0003`.
- **Puertos y proceso** según el `.conf` del propietario: http **9800**, gevent **8078**,
  `workers = 4`, `dbfilter = ^%h`, `proxy_mode = True`, límites de memoria/tiempo declarados.
  El compose sube el techo del contenedor a 4 GiB en consecuencia. Ver `docs/adr/0002`.
- `docker/odoo.conf` pasa a plantilla: la contraseña maestra (`admin_passwd`) se renderiza desde
  `ODOO_ADMIN_PASSWD` en el arranque, de modo que el `.conf` que corre la lleva pero el repositorio
  público no la publica.
- `.dockerignore` reescrito: entra el árbol del despliegue completo, se excluyen datos y `.env`.
- Workflow `image`: build por defecto `linux/amd64` (arm64 bajo QEMU obliga a compilar ruedas
  nativas) y verificación de la imagen publicada (uid 999, `odoo/addons/base`, módulos propios,
  puerto 9800, `dbfilter`, imports del core).

### Añadido

- `docker/entrypoint.sh`: espera PostgreSQL autenticando con psycopg2, traduce `DB_*` a
  `--db_host/--db_port/--db_user/--db_password`, renderiza el `.conf` y arranca Odoo con `tini`.
- `docker/pgvector-init.sql`: `CREATE EXTENSION IF NOT EXISTS vector` en la BD inicial.
- `docker-compose.lab.yml`: laboratorio efímero (BD en `tmpfs`, `lab-gate`, ZAP baseline).
- Documentación: `docs/adr/0001-0003`, `docs/threat-model.md`, `docs/lab/LAB_ARCHITECTURE.md`,
  `docs/lab/LAST_TEST_REPORT.md`, `docs/BUILD.md` reescrito.

### Verificado

- Imagen mínima: build en **5m55s**; usuario `999`; `/opt/odoo/odoo/addons/base` y
  `/opt/addons-custom` presentes.
- PostgreSQL **16.16** + pgvector **0.8.7**, índice HNSW y distancia coseno funcionando.
- `base` instalado en BD nueva (13 módulos, registro en 27,9 s) y módulo propio `auditlog`
  instalado correctamente.
- `GET /web/login` → **200** con `Host: localhost`; **303** con `Host: 127.0.0.1` (efecto buscado de
  `dbfilter = ^%h`). `/web/health` → 200.
- Precedencia de módulos propios verificada con `get_module_path()`: `l10n_do` y `theme_default`
  resuelven a `/opt/addons-custom`.

### Riesgos abiertos

- `list_db` sin desactivar (comentado en el `.conf`, efectivo **True**) y contraseña maestra
  conocida: **medido con ZAP el 2026-11-30** — `/web/database/manager`, `/web/database/create`,
  `/web/database/restore` y `/web/database/change_password` responden 200 sin autenticar. Mitigación
  propuesta en `docs/threat-model.md` (`list_db = False` + restricción en el proxy).
- `db_maxcon` es un typo inerte (la clave válida es `db_maxconn`); Odoo no avisa. Se conserva por
  ser configuración del propietario.
