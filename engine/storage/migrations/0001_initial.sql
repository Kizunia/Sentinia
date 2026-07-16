-- 0001_initial — create the base schema.
-- Migrations are forward-only and numbered (docs/storage/03-schema.md). A schema
-- change is a breaking change: flag it in the PR. Never copy real_value into an
-- unencrypted temp table.
--
-- This migration is identical to schema.sql for the initial version; later
-- migrations diff against it.

-- See engine/storage/schema.sql for the full statements (applied verbatim here by
-- the SQLCipher store's migration runner in Phase 3).
