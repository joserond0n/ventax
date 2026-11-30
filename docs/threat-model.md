# Threat model — imagen VentaX 28 (Odoo 18.0 CE + PostgreSQL 16 + pgvector)

**Versión:** 2026-11-29 · **Autor:** Eli Agent (AR Multiservices int. SRL)
**Nivel ASVS declarado:** L2 (B2B, datos de clientes, sin requisito regulatorio explícito declarado).

## Activos

| Activo | Dónde vive | Impacto si se compromete |
|---|---|---|
| Datos de negocio (facturas, casos legales, contactos, documentos) | BD PostgreSQL + `filestore` | Alto: confidencialidad e integridad |
| Credencial maestra de gestión de BD (`admin_passwd`) | `/etc/odoo/odoo.conf` dentro de la imagen | Crítico: crear/borrar/restaurar cualquier BD |
| Credenciales de BD (`DB_PASSWORD`) | `docker/.env` (600, ignorado por git) | Alto |
| Claves de proveedores de IA (OpenAI, Anthropic, Mistral, Ollama) | `ir.config_parameter` / entorno | Medio: coste y fuga de prompts |
| Embeddings de conocimiento | PostgreSQL con `vector` | Medio: fuga de contenido interno |
| Repositorio de imágenes (GHCR) | GitHub | Alto si se publica una imagen manipulada |

## Límites de confianza

1. **Internet → Odoo** (`:9800` publicación `0.0.0.0`): autenticación de Odoo, `proxy_mode`,
   `dbfilter = ^%h`.
2. **Odoo → PostgreSQL** (red `dbnet` interna): contraseña por entorno, sin puerto publicado.
3. **Contenedor → host**: `cap_drop: ALL`, `no-new-privileges`, usuario `odoo` (uid 999).
4. **Repositorio → imagen construida**: código del árbol es la única fuente; no se descarga Odoo en build.
5. **Módulos propios → red externa**: los `llm_*` salen a APIs de terceros con datos del cliente.

## STRIDE

| Amenaza | Vector concreto en este stack | Control aplicado | Estado |
|---|---|---|---|
| **S**poofing | Login por `dbfilter = ^%h`: un Host falso apunta a otra BD del catálogo | Validación de Host en el proxy + `dbfilter` con lista cerrada en producción | ⚠️ pendiente en proxy |
| **T**ampering | Imagen construida desde un árbol modificado | Build reproducible desde la rama `28`; `git` como fuente de verdad; labels OCI con commit | ✅ |
| **R**epudiation | Acciones de administrador sin traza | `auditlog` presente en `addons_custom`; activar en producción | ⚠️ activar |
| **I**nformation disclosure | Gestor de BD expuesto con `admin_passwd` conocida (`list_db` efectivo = True) | **Riesgo aceptado por el propietario**; mitigación lista: `list_db = False` + rotación de `admin_passwd` | ❌ **confirmado por DAST**: `/web/database/{manager,create,restore,change_password}` responden 200 sin autenticar |
| **D**enial of service | `workers = 4`, `limit_memory_hard` 2,5 GiB, `db_maxcon` inválido | `mem_limit: 4g`, `cpus: 2.0`, `limit_time_*`; rate limiting en proxy pendiente | ⚠️ parcial |
| **E**levation of privilege | Módulos propios con `sudo()` o sin ACL | Revisión de ACL por módulo en el PR de cada módulo; contenedor sin capabilities | ⚠️ por módulo |
| **I**nformation disclosure (2) | Claves de IA en `ir.config_parameter` visibles a usuarios con ajustes | `groups=` en parámetros; no versionar claves | ⚠️ por módulo |

## Controles de plataforma verificados

- Contenedor de aplicación: usuario no root (999), `cap_drop: [ALL]`, `no-new-privileges`, `tmpfs /tmp`.
- BD: sin puertos publicados, red `internal: true`, `mem_limit: 1g`.
- Secretos: solo `docker/.env` (600) y entorno; `.env` ignorado por git; `.env.example` sin valores.
- Healthchecks en ambos servicios; `tini` como PID 1 para recoger señales.

## Riesgos abiertos (requieren decisión del propietario)

1. **Contraseña maestra y gestor de BD.** Evidencia del 2026-11-30: ZAP alcanzó
   `/web/database/manager`, `/web/database/create`, `/web/database/restore` y
   `/web/database/change_password` con **200 OK y sin sesión**. Con `admin_passwd` conocida, eso
   permite crear, restaurar y borrar bases desde Internet. Mitigación aplicada en el código: la
   contraseña **no se versiona**, se inyecta por `ODOO_ADMIN_PASSWD` y el contenedor no arranca sin
   ella. Acción pendiente: `list_db = False` y restringir `/web/database/*` en el proxy.
2. **`list_db` sin desactivar** (`#list_db = True` comentado en el `.conf`, efectivo **True**,
   confirmado por DAST). Acción propuesta: `list_db = False` salvo que el modelo reseller lo exija.
3. **Sin TLS ni proxy delante** en el compose de referencia: el puerto 9800 se publica en claro.
   En producción, terminar TLS en el proxy y no exponer 9800 directamente.
