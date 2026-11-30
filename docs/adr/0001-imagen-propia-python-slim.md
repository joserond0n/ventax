# ADR-0001 — Imagen propia desde `python:3.12-slim-bookworm` (no `FROM odoo:*`)

- **Estado:** aceptado
- **Fecha:** 2026-11-29
- **Contexto:** rama `28` del repo `joserond0n/ventax` (Odoo 18.0 CE, árbol completo:
  `odoo/` core + 605 módulos oficiales + 113 módulos propios en `addons_custom/`).

## Decisión

La imagen se construye en **dos etapas sobre `python:3.12-slim-bookworm`** y contiene el árbol
del despliegue completo. No se usa ninguna imagen de Odoo como base (`FROM odoo:*` prohibido) y
no se descarga nada del repositorio oficial en tiempo de build.

```
/opt/odoo/            core del árbol (paquete `odoo`, incluye `odoo/addons/base`)
/opt/odoo/odoo-bin    lanzador del árbol
/opt/addons/          módulos oficiales de la serie 18.0
/opt/addons-custom/   módulos propios
/etc/odoo/odoo.conf   configuración del despliegue (9800 / 8078 / workers 4)
```

`addons_path = /opt/addons-custom,/opt/addons,/opt/odoo/odoo/addons`

## Motivo

1. **Requisito del propietario:** imagen totalmente personalizada; los módulos propios no deben
   convivir con un core ajeno que pueda divergir del que se probó.
2. **Reproducibilidad:** la imagen base de Odoo cambia con cada release y arrastra su propio
   `addons/`; aquí lo que corre es exactamente el árbol versionado en la rama `28`.
3. **Precedencia explícita:** el orden efectivo medido en el contenedor es
   `/opt/addons-custom,/opt/addons,/opt/odoo/odoo/addons` (Odoo antepone su propio `odoo/addons`,
   donde vive `base`, al escanear). Los módulos propios ganan a los oficiales del mismo nombre:
   verificado con `get_module_path()` → `l10n_do` y `theme_default` resuelven a
   `/opt/addons-custom`. Hoy hay **2 solapamientos** con el catálogo oficial.

## Consecuencias

- La imagen **no hereda** nada del entrypoint oficial: se aporta `docker/entrypoint.sh`
  (espera a PostgreSQL con psycopg2, traduce `DB_*` a `--db_host/--db_port/--db_user/--db_password`,
  ejecuta `odoo` con `/etc/odoo/odoo.conf`) y un lanzador `odoo` sobre `odoo-bin` con `PYTHONPATH=/opt/odoo`.
- Hay que mantener a mano las dependencias del sistema (apt) que la imagen oficial traía:
  `wkhtmltopdf`, fuentes, `libpq5`, `libxml2`, `libmagic1`, `postgresql-client`.
- `INSTALL_EXTRA_REQUIREMENTS=0` produce una imagen mínima (sin el stack de IA de `llm_*`):
  válida para arrancar Odoo y para el laboratorio; `=1` es la imagen de producción completa.
- **Riesgo asumido y verificado:** una imagen propia exige que los `addons/` oficiales estén en el
  mismo tree; si algún día se recortan, `base` sigue viviendo en `odoo/addons/base` y **nunca** debe
  excluirse.

## Alternativas descartadas

- `FROM odoo:18.0` + copiar el core encima (receta anterior): hereda entrypoint, addons y versiones
  de la imagen oficial, y obliga a borrar `/usr/lib/python3/dist-packages/odoo` para no mezclar.
- Construir sobre `odoo:18.0` con `addons_path` externo: mantiene dos orígenes de módulos y rompe
  la garantía de que lo que corre es el árbol versionado.
