# Hallazgos de secretos detectados durante el snapshot

Ninguna credencial se ha versionado: los valores se sustituyeron por `REDACTED-BY-SNAPSHOT-POLICY`.

| Archivo | Línea | Regla | Acción |
|---|---|---|---|
| `/srv/snapshots/ventax29-server/addons_custom/l10n_do_ecf_connector/tests/test_ecf_common.py` | 30 | generic-api-key | REDACTED |
| `/srv/snapshots/ventax29-server/addons_custom/l10n_do_ecf_connector/tests/test_interface.py` | 33 | generic-api-key | REDACTED |
| `/srv/snapshots/ventax29-server/addons_custom/l10n_do_ecf_connector/tests/test_interface.py` | 38 | generic-api-key | REDACTED |
| `/srv/snapshots/ventax29-server/addons_custom/whatsapp/tests/common.py` | 855 | generic-api-key | REDACTED |
| `/srv/snapshots/ventax29-server/addons_custom/whatsapp/tests/test_security.py` | 84 | generic-api-key | REDACTED |
| `/srv/snapshots/ventax29-server/addons_custom/whatsapp/tests/test_whatsapp_multicompany.py` | 13 | generic-api-key | REDACTED |
| `/srv/snapshots/ventax29-server/addons_custom/whatsapp/tests/test_whatsapp_template.py` | 198 | generic-api-key | REDACTED |
| `/srv/snapshots/ventax29-server/addons_custom/whatsapp/tests/test_whatsapp_template.py` | 199 | generic-api-key | REDACTED |

## Acción requerida en el servidor de origen

El valor real sigue en el árbol de producción (`/opt`). Rotarlo en el proveedor
correspondiente y moverlo a `ir.config_parameter` o variable de entorno; nunca a código.
