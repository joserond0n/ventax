# Snapshot — ventax27-server

- **Origen**: `/opt/ventax27/ventax27-server` en EliAgentLabServer (armultiservices.sytes.net:9808)
- **Fecha**: 2026-11-28T17:30:28Z
- **Serie Odoo**: 17.0 · **Edición**: CE
- **Commit upstream base**: `97d8fdbcd363e17569ac420049989959258aa0b7` ([REV] account_edi_ubl_cii: one app build fails)
- **Módulos custom**: 361
- **sha256 del parche de core**: `7b557c1fba68af9b1326d1e8da49bc436103026fdf6d5012ca87eeede20e78f9`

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
