# ADR-002 — Un repositorio por producto, una rama por versión

- **Estado:** aceptado · 2026-11-28
- **Contexto:** hay varias versiones conviviendo por producto (`29`, `28`, `27`, `26`) y el objetivo es poder
  clonar y construir la imagen de cualquiera de ellas sin ambigüedad.
- **Decisión:** un repositorio por familia de producto (`ventax`) con **una rama huérfana por
  versión desplegada** (``29`, `28`, `27`, `26``), más `main` como índice. Las ramas no comparten historia:
  cada una es un snapshot independiente del estado de producción de esa versión.
- **Consecuencias:** `git clone -b <versión>` es inequívoco; el repositorio crece con la suma de las
  versiones; comparar dos versiones exige `git diff 27..28 -- addons_custom`, no un merge.
- **Alternativas descartadas:** un repositorio por versión (multiplica metadata y CI y hace ambiguo
  cuál es el proyecto); un monorepo con subdirectorios por versión (clonar trae todas las versiones y
  las imágenes necesitan filtros de contexto).
