-- Initial Flyway baseline migration for MSME Pulse.
-- Proposed 14-entity ER model is documented in docs/database/entity-relationship.md.
-- Table DDL migrations (V2+) will be added in the first domain implementation phase after ER review.
CREATE EXTENSION IF NOT EXISTS pgcrypto;
