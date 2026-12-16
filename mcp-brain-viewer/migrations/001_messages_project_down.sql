-- Down path. SQLite 3.35+ can drop the column. Message bodies stay.
-- Project identity is lost. Do not run this against a shared database.
DROP INDEX IF EXISTS idx_messages_project_created;
DROP INDEX IF EXISTS idx_messages_project_event;
ALTER TABLE messages DROP COLUMN project;
