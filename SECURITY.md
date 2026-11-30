# Seguridad

## Reporte de vulnerabilidades

No abrir issues públicos. Contactar al propietario del repositorio (AR Multiservices int. SRL).

## Controles aplicados a esta imagen (rama `28`)

- Escaneo de secretos con **gitleaks** antes de cada commit; resultado del escaneo en el log del
  servidor de origen. Contenido versionado: **0 hallazgos**.
- Configuración versionada **sin secretos**: `admin_passwd` se renderiza desde `ODOO_ADMIN_PASSWD` y
  las credenciales de PostgreSQL entran por `DB_*`; ambos viven en `docker/.env` (modo 600, ignorado
  por git). El contenedor **se niega a arrancar** si falta `ODOO_ADMIN_PASSWD`.
- Imagen propia sin imagen de Odoo como base: nada se descarga del repositorio oficial en el build.
- Endurecimiento del contenedor: usuario `odoo` (uid 999), `cap_drop: ALL`, `no-new-privileges`,
  `tmpfs /tmp`, `tini` como PID 1. PostgreSQL en red `internal`, **sin puertos publicados**.
- SAST (`semgrep` p/dockerfile + p/bash + p/ci) sobre Dockerfile, entrypoint y workflow: **0**.
- DAST (`zap-baseline.py`) contra `/web/login`: **0 alertas High** (8 Medium, 6 Low, 7 Informational).
- SCA (`trivy image`): ver «Excepciones registradas».

## Excepciones de vulnerabilidades registradas (break-glass)

**Estado: NO es un gate verde.** Medido el 2026-11-30 con `trivy image ventax:28-min`:
8 CRITICAL · 202 HIGH (210 únicos; 52 con parche, 158 sin parche).

| Dato | Valor |
|---|---|
| Dueño de la excepción | Jose Anibal Rondon (propietario) |
| Motivo | 4 CRITICAL + 32 HIGH provienen de `pillow 10.2.0`, pin de Odoo 18; 158 HIGH/CRITICAL sin parche son paquetes de `debian:bookworm-slim` (`libkrb5*`, `libglib2.0-0`, `libxml2`, `libsqlite3-0`, `curl`, `zlib1g`) |
| Mitigación actual | `apt-get upgrade -y` en cada build; BD sin exposición; superficie pública limitada a `/web/login` |
| Remediación comprometida | subir `pillow` a 13.0.0 y `urllib3` a 2.5.x con prueba de regresión (cierra 42 de 52) |
| Reevaluación | mensual |

Evidencia y comando reproducible: `docs/lab/LAST_TEST_REPORT.md` §5.

## Riesgos abiertos que exigen decisión del propietario

1. `list_db` efectivo **True** (comentado en el `.conf`) + contraseña maestra conocida ⇒ el gestor de
   BD permite crear/restaurar/borrar bases. **Confirmado por DAST el 2026-11-30**: ZAP obtuvo 200 sin
   sesión en `/web/database/manager`, `/web/database/create`, `/web/database/restore` y
   `/web/database/change_password` (incluido el formulario de restauración de respaldos).
   Recomendado: `list_db = False` y bloquear `/web/database/*` en el proxy.
2. Sin proxy ni TLS delante en el compose de referencia: el puerto 9800 se publica en claro.

## Si encuentras un secreto versionado

Rotar la credencial en origen, purgar el historial y abrir un issue privado de seguridad.
