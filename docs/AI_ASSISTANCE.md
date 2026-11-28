# Alcance de la asistencia de IA — VentaX 26

| Actividad | Ejecutado por | Validación humana |
|---|---|---|
| Extracción y limpieza de `/opt/ventax26/ventax26-server` | Eli Agent | Propietario del repositorio |
| `MANIFEST.json`, `patches/`, `config/` y esta documentación | Eli Agent | Propietario del repositorio |
| `docker/Dockerfile`, `docker-compose.yml`, `.env.example` | Eli Agent | Build verificado en laboratorio |
| Escaneo de secretos (gitleaks) y redacción | Eli Agent | Revisión de `docs/SECURITY_FINDINGS.md` |
| Código y lógica de negocio de los módulos | Equipo del proyecto | Sí (código existente en producción) |

**Qué NO hizo la IA:** no escribió lógica de negocio, no tocó la base de datos, no desplegó en
producción y no tomó decisiones de negocio.

Snapshot `ventax26-server` · Odoo 16.0 CE · rama `26` · Eli Agent (AR Multiservices int. SRL).
