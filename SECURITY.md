# Seguridad

## Reporte de vulnerabilidades

No abrir issues públicos. Contactar al propietario del repositorio (AR Multiservices int. SRL).

## Controles aplicados

- **Secretos:** escaneo con `gitleaks` antes de cada commit; los valores detectados en los módulos
  se sustituyeron por `REDACTED-BY-SNAPSHOT-POLICY` y se registraron en `docs/SECURITY_FINDINGS.md`
  de la rama correspondiente. La configuración se versiona con variables de entorno, nunca valores.
- **Imágenes:** no se publican credenciales en `Dockerfile` ni en `docker-compose.yml`; `DB_PASSWORD`
  es obligatoria y se lee de `docker/.env`, que está ignorado por git.
- **Contenedores:** `cap_drop: [ALL]`, `no-new-privileges`, red de base de datos `internal`, puerto
  publicado solo en `127.0.0.1`, límites de memoria y CPU declarados.
- **Repositorio privado.** Publicar o cambiar la visibilidad exige aprobación explícita del dueño.

## Si encuentras un secreto versionado

1. Rotar la credencial en el sistema de origen.
2. Purgar el historial (`git filter-repo`) y forzar la invalidación de cachés.
3. Abrir un reporte privado al propietario con alcance y ventana de exposición.
