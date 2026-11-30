-- Extensión pgvector en la base de datos de Odoo.
-- Los módulos propios llm_* (llm_knowledge, llm_store, llm_tool_knowledge…) declaran
-- dependencia de `pgvector`; sin esta extensión su instalación aborta.
CREATE EXTENSION IF NOT EXISTS vector;

-- Verificación rápida al arrancar el contenedor de BD:
--   SELECT extname, extversion FROM pg_extension WHERE extname = 'vector';
