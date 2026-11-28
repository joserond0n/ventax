# Changelog

Formato basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/).

## [Unreleased]

## [2026-11-28]
### Added
- Rama `29`: snapshot de `/opt/ventax29/ventax29-server` (Odoo 19.0 CE), 79 módulos propios.
- Rama `28`: snapshot de `/opt/ventax28/ventax28-server` (Odoo 18.0 CE), 106 módulos propios.
- Rama `27`: snapshot de `/opt/ventax27/ventax27-server` (Odoo 17.0 CE), 361 módulos propios.
- Rama `26`: snapshot de `/opt/ventax26/ventax26-server` (Odoo 16.0 CE), 280 módulos propios.
### Security
- Escaneo `gitleaks` por rama: 0 hallazgos activos; valores sensibles sustituidos y documentados
  en `docs/SECURITY_FINDINGS.md` de cada snapshot.
- Assets de imagen Docker (`docker/Dockerfile`, `docker-compose.yml`, `.env.example`) sin secretos.
