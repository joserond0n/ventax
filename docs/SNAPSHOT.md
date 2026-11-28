# Snapshot — ventax26-server

- **Origen**: `/opt/ventax26/ventax26-server` en EliAgentLabServer (armultiservices.sytes.net:9808)
- **Fecha**: 2026-11-28T17:29:18Z
- **Serie Odoo**: 16.0 · **Edición**: CE
- **Commit upstream base**: `dd095cb3a5c66a439bf1a4dc85fc76ad4e30a3a6` ([I18N] *: fetch 16.0 translations)
- **Módulos custom**: 280
- **sha256 del parche de core**: `71459bfa420baf4a63f3f01c137fc25fb5b9814e4af706fbebd644aaeb3e6b40`

## Alcance y límites

1. Este repositorio es un **snapshot de referencia**, no la fuente de verdad del proyecto. La fuente
   sigue siendo el árbol de /opt del servidor hasta que el equipo decida lo contrario.
2. No incluye la base de datos, ni `addons_enterprise`, ni el core completo de Odoo (solo el parche).
3. Los secretos de configuración fueron sustituidos por variables de entorno; no se ha versionado
   ninguna contraseña.
4. El parche se genera con `git diff HEAD`, por lo que **no incluye archivos binarios nuevos** del
   core fuera de `addons_custom`; esos aparecen listados en `patches/untracked-core-files.txt`.
5. Para reproducir el entorno hacen falta las dependencias del sistema y PostgreSQL, no versionados aquí.

## Autoría y asistencia

Snapshot generado por **Eli Agent (AR Multiservices int. SRL)** bajo dirección de Jose Anibal Rondon:
extracción, limpieza, parche de core, manifiesto y gates automáticos. La validación funcional del
contenido corresponde al equipo del proyecto.
