# ADR-001 — Snapshot del código, no de la base de datos

- **Estado:** aceptado · 2026-11-28
- **Contexto:** los despliegues viven en `/opt` del servidor, con 20 k+ archivos modificados respecto
  al clon de `odoo/odoo` y sin historial git propio. No hay forma de reconstruir una versión concreta.
- **Decisión:** versionar únicamente lo que hace reproducible el servicio: `addons_custom/`, el
  parche diferencial del core (`patches/core-vs-upstream.patch`), la configuración sin secretos y los
  assets de imagen. Excluir `venv/`, `__pycache__`, `*.pyc`, bases de datos, filestore y logs.
- **Consecuencias:** el repositorio pesa cientos de MB menos que el árbol real; la reconstrucción
  byte a byte exige clonar `odoo/odoo` en el commit del `MANIFEST.json` y aplicar el parche. La
  recuperación de datos queda fuera del repositorio: depende del backup de la base de datos.
- **Alternativas descartadas:** versionar el árbol completo (~3 GB por versión, con `venv` y core);
  versionar solo `addons_custom` (perdería el branding y los ajustes de core).
