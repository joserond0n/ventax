# Alcance de la asistencia de IA — VentaX (rama `26`)

| Actividad | Ejecutada por | Validación |
|---|---|---|
| Inventario de `/opt`, clasificación de artefactos y detección de datos/credenciales | Eli Agent | Propietario |
| Snapshot reproducible (`rsync` selectivo: sin `venv/`, `__pycache__/`, `.pyc`, zips) | Eli Agent | Propietario |
| `MANIFEST.json`, README, `docs/SNAPSHOT.md`, `docs/BUILD.md`, `docs/SECURITY_FINDINGS.md` | Eli Agent | Propietario |
| Redacción de secretos antes de publicar | Eli Agent | Revisión de `docs/SECURITY_FINDINGS.md` |
| `docker/Dockerfile`, `docker/docker-compose.yml` y workflow de imagen | Eli Agent | Build e imagen verificados en CI |
| Lógica de negocio de los módulos | Equipo del proyecto (código preexistente) | Sí |

**Lo que la IA no hizo:** no escribió lógica de negocio, no tocó bases de datos, no desplegó en
producción, no rotó credenciales y no decidió sobre datos regulados (N3/HITL).

## Evidencia de esta rama

| Dato | Valor |
|---|---|
| Commit publicado | `4f4a02ef6fd9` |
| Serie Odoo | 16.0 |
| Imagen | `ghcr.io/joserond0n/ventax:26` |
| Digest de la imagen | `sha256:dadde9d10ca212fc62e2ae80cfe34693c212b17cde82867d4df7033d6816602e` |
| CI de la imagen | run 46177281901 |

Generado por Eli Agent (AR Multiservices int. SRL) el 2026-11-28.
