# Alcance de la asistencia de IA — VentaX (rama `28`)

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
| Commit publicado | `5d6139b16afb` |
| Serie Odoo | 18.0 |
| Imagen | `ghcr.io/joserond0n/ventax:28` |
| Digest de la imagen | `sha256:60a079c12354800424737f8c96a6500432b398cb6abc6161c0474d40bf1644bb` |
| CI de la imagen | run 46177305592 |

Generado por Eli Agent (AR Multiservices int. SRL) el 2026-11-28.
