# ADR-0003 — PostgreSQL 16 + pgvector en todas las imágenes

- **Estado:** aceptado
- **Fecha:** 2026-11-29

## Decisión

Todo stack de esta imagen corre sobre **`pgvector/pgvector:pg16`** (PostgreSQL 16 con la extensión
`vector`). El servicio de datos **no publica puertos**: vive en la red `dbnet` (`internal: true`) y
solo `odoo` la alcanza.

## Motivo

1. Requisito del propietario: PostgreSQL 16 en todas las imágenes.
2. Los módulos propios de IA (`llm`, `llm_knowledge`, `llm_store`, `llm_tool_knowledge`,
   `llm_combo*`, `account_invoice_import_llm`) declaran `pgvector`; con `postgres:15` la extensión
   no existe, `pg_available_extensions` la omite y la instalación del módulo aborta.
3. Un solo motor para todo el catálogo evita divergencias entre proyectos.

## Implementación

- `docker/docker-compose.yml` → `db: pgvector/pgvector:pg16` con
  `docker/pgvector-init.sql` montado en `/docker-entrypoint-initdb.d/`, que hace
  `CREATE EXTENSION IF NOT EXISTS vector;` en la BD inicial.
- Las BD creadas después de la inicialización necesitan la extensión explícita
  (`psql -d <bd> -c 'CREATE EXTENSION IF NOT EXISTS vector'`) o que el propio módulo la cree.
- `POSTGRES_INITDB_ARGS="--data-checksums"` para detección de corrupción.
- Healthcheck `pg_isready`; el entrypoint de Odoo además autentica con psycopg2 antes de arrancar
  (healthcheck verde ≠ credenciales correctas).

## Consecuencias

- `postgres:15` y cualquier imagen sin `vector` quedan **prohibidas** en este repo.
- Restaurar un volcado de una BD que ya usaba `vector` exige crear la extensión antes del restore;
  documentado en `docs/operations/RUNBOOK.md`.
- `pgvector` 0.8.7 soporta índices HNSW/IVFFlat; el tamaño de índice crece con la dimensión del
  embedding, a vigilar en el disco del servidor de datos.
