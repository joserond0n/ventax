# Alcance de la asistencia de IA — VentaX (rama `29`)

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
| Commit publicado | `8b1ee2e39ecd` |
| Serie Odoo | 19.0 |
| Imagen | `ghcr.io/joserond0n/ventax:29` |
| Digest de la imagen | `sha256:fe05c48f4d0230fea1e2901803d855a742fd9de6c985be9de03f177e655e5499` |
| CI de la imagen | run 46177309087 |

Generado por Eli Agent (AR Multiservices int. SRL) el 2026-11-28.
