# Contribuir

1. **Nunca** trabajar sobre `main` ni sobre una rama de versión existente.
2. Rama nueva: `feat/<slug>`, `fix/<slug>` o `sec/<slug>` desde la rama de la versión afectada.
3. Commits en formato Conventional Commits, con trailer
   `Assisted-by: Eli Agent (AR Multiservices int. SRL)` cuando aplique.
4. Prohibido commitear: `.env`, `*.db`, `*.dump`, `*.key`, `*.pem`, `venv/`, `__pycache__`.
5. Antes de abrir el PR: `gitleaks dir . --no-banner --redact` sin hallazgos y `docker build` en verde.
6. Un PR por cambio; describir el impacto en módulos y en la imagen.

## Cómo se actualiza un snapshot existente

Una rama de versión es un **snapshot**, no una rama de desarrollo. Para reflejar cambios nuevos del
servidor se regenera el snapshot completo desde `/opt` y se sustituye la rama, dejando constancia en
el `CHANGELOG.md` con fecha y huella del parche.
