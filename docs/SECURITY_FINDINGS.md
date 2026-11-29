# Hallazgos de secretos del snapshot

Gate: `gitleaks dir . -c .gitleaks.toml` (politica versionada en el repo).

| Archivo | Linea | Regla | Accion |
|---|---|---|---|
| - | - | - | sin hallazgos |

## Rutas allowlistadas (no son codigo propio)

`addons/`, `odoo/`, `patches/`, `/static/lib/`, `*.min.js`.

## Accion en el servidor de origen

Los valores reales siguen en `/opt`: rotarlos en el proveedor y moverlos a
`ir.config_parameter` o variable de entorno, nunca a codigo.
