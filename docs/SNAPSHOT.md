# Snapshot — ventax28-server

- **Origen**: `/opt/ventax28/ventax28-server` en EliAgentLabServer (armultiservices.sytes.net:9808)
- **Fecha**: 2026-11-28T17:35:48Z
- **Serie Odoo**: 18.0 · **Edición**: CE
- **Commit upstream base**: `dc913bc9e3d2975442f6b37ce5e9935c4b0b8cda` ([I18N] *: fetch translation updates)
- **Módulos custom**: 106
- **sha256 del parche de core**: `203ebbe41ca7568e10c89c1c122129bc1ad906492a98f8dd1ba05cf53d1b7aff`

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
