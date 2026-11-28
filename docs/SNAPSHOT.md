# Snapshot — ventax29-server

- **Origen**: `/opt/ventax29/ventax29-server` en EliAgentLabServer (armultiservices.sytes.net:9808)
- **Fecha**: 2026-11-28T17:37:22Z
- **Serie Odoo**: 19.0 · **Edición**: CE
- **Commit upstream base**: `4d67612be65d9c510ad670d8d62cc923d3f6ef1f` ([IMP] mail: message reaction 'Add reaction' also uses quick reaction)
- **Módulos custom**: 79
- **sha256 del parche de core**: `c66b91dc22e90d73879d82e477bab808356e43b7a89cc26c657dc7001c16f81c`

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
