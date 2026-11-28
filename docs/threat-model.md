# Threat model — repositorio de snapshots ventax

Nivel ASVS declarado: **L2**. Activos: módulos propios, configuración de despliegue, imágenes Docker.

| Superficie | Amenaza (STRIDE) | Control |
|---|---|---|
| Contenido versionado | **Information disclosure**: credenciales de producción en módulos o conf | gitleaks en cada snapshot; secretos por variable de entorno; `docs/SECURITY_FINDINGS.md` |
| Historial git | **Tampering**: reescritura de ramas de versión | Repo privado; ramas de versión inmutables por convención; `CHANGELOG` documenta cada regeneración |
| Imagen Docker | **Elevation of privilege** dentro del contenedor | `cap_drop: ALL`, `no-new-privileges`, usuario `odoo` no root, base oficial mantenida |
| Red del stack | **Information disclosure** por exposición del puerto | Puerto solo en `127.0.0.1`; red de BD `internal: true` |
| Dependencias Python | **Tampering / supply chain** | Dependencias declaradas en `docker/requirements.txt`; construir con caché limpia; revisar antes de promover |
| Base de datos | **Information disclosure** | La BD **no** se versiona; los volúmenes quedan fuera del repo |
| Módulos de terceros | **Repudiation / licensing** | Licencia declarada por módulo; revisión antes de redistribuir |

## Fuera de alcance

- La seguridad del host `EliAgentLabServer` (Webmin/Virtualmin, firewall): se gobierna aparte y
  cualquier cambio ahí es HITL.
- Endurecimiento del core de Odoo: se delega en las imágenes oficiales de la serie.
