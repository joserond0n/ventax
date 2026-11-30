# Último informe de pruebas — imagen VentaX 28

**Fecha:** 2026-11-30 (UTC) · **Ejecutado por:** Eli Agent (AR Multiservices int. SRL)
**Servidor:** EliAgentLabServer (`ssh lab`) · Docker 29.10.1 · 2 vCPU · 7,8 GiB
**Rama:** `feat/image-v28-custom` sobre `28` · **Commit base:** `3145bfa7`
**Nada de este informe es estimado:** cada número sale de un comando ejecutado en el servidor.

## 1. Construcción de la imagen

| Medición | Imagen mínima (`INSTALL_EXTRA_REQUIREMENTS=0`) | Imagen completa (`=1`) |
|---|---|---|
| Comando | `docker build -f docker/Dockerfile --build-arg INSTALL_EXTRA_REQUIREMENTS=0 -t ventax:28-min .` | `docker build -f docker/Dockerfile -t ventax:28 .` |
| Resultado | **OK** · `real 5m55s` (primer build sin caché) | **OK** |
| Tamaño | 2,94 GB | 3,72 GB |
| Base | `python:3.12-slim-bookworm` (sin imagen de Odoo) | ídem |
| Usuario en ejecución | `uid=999(odoo) gid=999(odoo)` | ídem |
| Árbol presente | `/opt/odoo/odoo/addons/base`, `/opt/addons` (605), `/opt/addons-custom` (113) | ídem |

Importaciones comprobadas dentro de cada imagen (`docker run --entrypoint python3 … /probe.py`):

- **Completa: 19/19** → `openai, anthropic, mistralai, ollama, letta_client, llama_index, chromadb,
  pgvector, fitz, nltk, qdrant_client, replicate, markdownify, mcp, jsonschema, odoo, psycopg2,
  lxml, gevent`.
- **Mínima: 4/19** → solo `odoo, psycopg2, lxml, gevent`; el resto `ModuleNotFoundError` (correcto:
  sin stack de IA).

## 2. PostgreSQL 16 + pgvector

```
PostgreSQL 16.16 (Debian 16.16-1.pgdg12+1) on x86_64-pc-linux-gnu
vector 0.8.7  (installed_version 0.8.7)
CREATE INDEX … USING hnsw (emb vector_cosine_ops)  → OK
select id, emb <-> '[1,2,3]' …  → 1 → 0 · 2 → 5.196152422706632
```

Imagen de datos: `pgvector/pgvector:pg16`; **ningún puerto publicado** (`docker ps` → solo `5432/tcp`).

## 3. Odoo: instalación y servicio

| Prueba | Comando | Resultado |
|---|---|---|
| Instalar `base` en BD nueva | `compose run --rm odoo -d localhost -i base --without-demo=all --stop-after-init` | **EXIT=0** · `13 modules loaded in 7.66s` · `Registry loaded in 27.923s` |
| Instalar un módulo **propio** | `… -d localhost -i auditlog --stop-after-init` | **EXIT=0** · `Module auditlog loaded in 1.93s, 533 queries` |
| Módulos descubiertos por `addons_path` | `select state, count(*) from ir_module_module group by state` | `installed 13 · uninstalled 719 · uninstallable 24` |
| `GET /web/login` con `Host: localhost` | `curl -H 'Host: localhost' :9800/web/login` | **200** |
| `GET /web/login` con `Host: 127.0.0.1` | `curl :9800/web/login` | **303** (efecto de `dbfilter = ^%h`: no hay BD `127.0.0.1`) |
| `GET /web/health` | `curl :9800/web/health` | **200** |
| Imagen completa sirviendo (no solo la mínima) | `compose up -d --no-build` con `IMAGE_REF=ventax:28` | `ventax:28` healthy · `Host=localhost` → **200** · `Host=odoo` → **200** · `odoo.release.version` = `18.0` |
| Puertos del contenedor | `docker port ventax-28-odoo-1` | `9800/tcp → 127.0.0.1:9800` · `8078/tcp → 127.0.0.1:8078` |
| Longpolling/gevent | log de arranque | `Evented Service (longpolling) running on 0.0.0.0:8078` |
| PDF | log de arranque | `Will use the Wkhtmltopdf binary at /usr/bin/wkhtmltopdf` |

### Configuración efectiva (leída de `odoo.tools.config` en el contenedor)

```
admin_passwd   longitud 20, últimos 3 = ***vcG   (valor del propietario, inyectado por entorno)
http_port      9800
gevent_port    8078
workers        4
dbfilter       ^%h
list_db        True
db_maxconn     64          ← db_maxcon del .conf es inerte (typo), Odoo no avisa
data_dir       /var/lib/odoo
```

### Precedencia de módulos propios (verificada, no supuesta)

```
addons_path: /opt/addons-custom,/opt/addons,/opt/odoo/odoo/addons
l10n_do       -> /opt/addons-custom/l10n_do        (gana al oficial)
theme_default -> /opt/addons-custom/theme_default  (gana al oficial)
base          -> /opt/odoo/odoo/addons/base
auditlog      -> /opt/addons-custom/auditlog
llm           -> /opt/addons-custom/llm
```

### Valor por defecto seguro

```
$ docker run --rm -e DB_HOST=db -e DB_PASSWORD=x ventax:28-min
[entrypoint] ERROR: falta ODOO_ADMIN_PASSWD.
$ echo $?
1
```

## 4. Controles de plataforma

| Control | Comando | Resultado |
|---|---|---|
| Compose de producción | `docker compose -f docker/docker-compose.yml config --quiet` | OK |
| Compose de laboratorio | `docker compose -f docker-compose.lab.yml config --quiet` | OK |
| Secretos en el contenido versionado | `gitleaks dir … -c .gitleaks.toml` sobre `git archive HEAD` | **0 hallazgos** |
| Secretos solo en el `.env` local no versionado | ídem sobre `docker/.env` | 2 (esperado: es el entorno de ejecución, `git check-ignore` lo confirma ignorado) |
| SAST (Dockerfile, entrypoint, workflow) | `semgrep scan --config p/dockerfile --config p/bash --config p/ci` | **0 hallazgos** |
| DAST OWASP ZAP baseline | `zap-baseline.py -t http://odoo:9800/web/login -I` | `FAIL-NEW: 0` · `WARN-NEW: 14` (8 Medium + 6 Low) · `PASS: 54` · 0 High |
| Vulnerabilidades de la imagen | `trivy image --severity HIGH,CRITICAL` | ver §5 |

Alertas Medium de ZAP: CSP ausente/wildcard/`unsafe-inline`, ausencia de anti-clickjacking, CSRF en
endpoints sin sesión, `Cross-Domain Misconfiguration`. Son defectos de cabeceras que se resuelven en
el proxy inverso (TLS + CSP + `X-Frame-Options`), no en Odoo; quedan abiertos y documentados.

### 4.1 Hallazgo medido: el gestor de bases de datos está expuesto

ZAP alcanzó **sin autenticación** las cuatro rutas del gestor (`list_db` efectivo `True`):

```
http://odoo:9800/web/database/manager          (200 OK)  ← 5 instancias, sin token CSRF
http://odoo:9800/web/database/create           (200 OK)
http://odoo:9800/web/database/restore          (200 OK)  ← permite subir un respaldo
http://odoo:9800/web/database/change_password  (200 OK)
```

Consecuencia: con la contraseña maestra (`admin_passwd`) conocida, cualquiera que llegue al puerto
9800 puede **listar, crear, restaurar y borrar** bases. `/web/database/restore` acepta un archivo
subido por el cliente: es la vía de entrada más grave de todo el stack.

**No es un riesgo teórico: está medido.** Remediación (pendiente de autorización del propietario):
`list_db = False` en el `.conf`. Mitigación inmediata sin tocar Odoo: no publicar 9800 (`HTTP_BIND=127.0.0.1`)
y poner el proxy delante con TLS y restricción de `/web/database/*`.

## 5. Vulnerabilidades de la imagen (trivy)

Comando: `trivy image --format json ventax:28-min` (la imagen mínima y la completa comparten la capa
Debian; la completa solo añade wheels de Python).

| Medición | Antes de `apt-get upgrade` | Después (imagen actual) |
|---|---|---|
| CRITICAL | 8 | **8** |
| HIGH | 207 | **202** |
| MEDIUM / LOW / UNKNOWN | 368 / 303 / 55 | 364 / 303 / 55 |
| HIGH+CRITICAL únicos | 215 | **210** · con parche disponible **52**, sin parche **158** |

La imagen **completa** (`ventax:28`, medida aparte): 8 CRITICAL · 207 HIGH · 215 únicos — misma base
Debian; el stack de IA añade 4 HIGH (y sus fixtures: trivy reporta 16 `private-key`/`gcp-service-account`
frente a 5 en la mínima, todos material de prueba de terceros).

Desglose accionable (después del upgrade):

| Paquete | Hallazgos H/C | Con parche | Nota |
|---|---|---|---|
| `pillow` 10.2.0 | 36 (4 CRITICAL) | 36 | pin de `requirements.txt` de Odoo 18; el parche exige **13.0.0** |
| `urllib3` 2.0.7 | 6 | 6 | pin de Odoo; subir a 2.5.x requiere regresión |
| `libkrb5*` (4 paquetes) | 56 | 0 | Debian bookworm sin backport |
| `libglib2.0-0` · `libxml2` · `libsqlite3-0` · `curl` · `zlib1g` | 7 · 7 · 6 · 5 · 1 | 0 | sin parche publicado |

**Excepción registrada (break-glass), no gate verde:** el gate exige 0 HIGH/CRITICAL. Aquí no se
cumple y se declara:

- **Dueño de la excepción:** Jose Anibal Rondon (propietario).
- **Motivo:** los 4 CRITICAL y 32 HIGH de `pillow` vienen del pin oficial de Odoo 18 (`10.2.0`); los
  158 sin parche son paquetes del sistema en `debian:bookworm-slim` para los que Debian no ha
  publicado corrección. `apt-get upgrade` ya se aplica en el build (bajó 5 HIGH).
- **Remediación propuesta (siguiente PR):** subir `pillow` a 13.0.0 y `urllib3` a 2.5.x con prueba de
  regresión (instalación de `base`, generación de un PDF con `wkhtmltopdf`, subida de imagen en
  `ir.attachment`, arranque con `workers = 4`). Cierra 42 de los 52 hallazgos con parche.
- **Fecha de reevaluación:** mensual; si Debian publica parches de `libxml2`/`glib`/`krb5`, se
  reconstruye la imagen y se vuelve a medir.
- **Secreto detectado por trivy: 5 `private-key`** en `addons/account_peppol/tests/assets/*.pem` y
  similares. Son fixtures públicos del código upstream de Odoo, ya allowlistados en `.gitleaks.toml`;
  no son claves de este despliegue.

## 6. Reproducir este informe

```bash
ssh lab
cd /srv/eli-git/ventax-probe
docker build -f docker/Dockerfile --build-arg INSTALL_EXTRA_REQUIREMENTS=0 -t ventax:28-min .
cp docker/.env.example docker/.env && chmod 600 docker/.env    # DB_PASSWORD + ODOO_ADMIN_PASSWD
docker compose -f docker/docker-compose.yml up -d db
docker compose -f docker/docker-compose.yml run --rm odoo -d localhost -i base --without-demo=all --stop-after-init
docker compose -f docker/docker-compose.yml up -d odoo
curl -fsS -H 'Host: localhost' http://127.0.0.1:9800/web/login >/dev/null && echo LOGIN_OK
docker run --rm --user root -v /srv/lab/reports:/zap/wrk:rw --network ventax-28_edge \
  ghcr.io/zaproxy/zaproxy:stable zap-baseline.py -t http://odoo:9800/web/login -r zap-ventax28.html -J zap-ventax28.json -I
```

Evidencias en el servidor: `/srv/lab/reports/zap-ventax28.{html,json}`, `/tmp/build-full.log`,
`/tmp/init.log`, `/tmp/auditlog.log`, `/tmp/trivy-min*.json`.

## 7. Lo que este informe NO cubre

- Cobertura de código de los módulos propios (no hay suite de tests en este PR). `≥ 85 %` sigue
  siendo requisito para cada módulo antes de su propio PR.
- ZAP autenticado: el baseline no inicia sesión, así que el backend queda sin explorar.
- Prueba de carga con `workers = 4` y `limit_memory_hard` reales: no ejecutada (2 vCPU del lab no
  representan producción).
- Restauración de un volcado real: no probada (no hay datos del propietario en el laboratorio).
