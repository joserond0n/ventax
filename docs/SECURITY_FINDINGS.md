# Hallazgos de secretos detectados durante el snapshot

Ninguna credencial se ha versionado: los valores se sustituyeron por `REDACTED-BY-SNAPSHOT-POLICY`.

| Archivo | Línea | Regla | Acción |
|---|---|---|---|
| `addons_custom/osynx_loan/controllers/facebook.py` | 8 | generic-api-key | REDACTED |
| `addons_custom/osynx_loan/controllers/facebook.py` | 59 | generic-api-key | REDACTED |

## Acción requerida en el servidor de origen

El valor real sigue en el árbol de producción (`/opt`). Rotarlo en el proveedor
correspondiente y moverlo a `ir.config_parameter` o variable de entorno; nunca a código.
