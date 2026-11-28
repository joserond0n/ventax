# Hallazgos de secretos detectados durante el snapshot

Ninguna credencial se ha versionado: los valores se sustituyeron por `REDACTED-BY-SNAPSHOT-POLICY`.

| Archivo | Línea | Regla | Acción |
|---|---|---|---|
| `addons_custom/l10n_do_ecf_connector/tests/test_ecf_common.py` | 30 | generic-api-key | REDACTED |
| `addons_custom/l10n_do_ecf_connector/tests/test_interface.py` | 33 | generic-api-key | REDACTED |
| `addons_custom/l10n_do_ecf_connector/tests/test_interface.py` | 38 | generic-api-key | REDACTED |
| `addons_custom/queue_job/static/lib/vis/vis-network.min.js` | 26 | generic-api-key | ALLOWLISTED (falso positivo en librería de terceros minificada) |

## Acción requerida en el servidor de origen

El valor real sigue en el árbol de producción (`/opt`). Rotarlo en el proveedor
correspondiente y moverlo a `ir.config_parameter` o variable de entorno; nunca a código.
