# Seguridad

## Reporte de vulnerabilidades

No abrir issues públicos. Contactar al propietario del repositorio (AR Multiservices int. SRL).

## Controles aplicados a este snapshot

- Escaneo de secretos con **gitleaks** antes de cada commit; el resultado del escaneo se conserva en
  el log del servidor de origen.
- Configuración versionada **sin secretos**: `admin_passwd` y `db_password` se sustituyen por
  variables de entorno (`${ODOO_ADMIN_PASSWD}`, `${DB_PASSWORD}`).
- Repositorio **privado**. La publicación requiere aprobación explícita del propietario.

## Si encuentras un secreto versionado

Rotar la credencial en origen, purgar el historial y abrir un issue privado de seguridad.
