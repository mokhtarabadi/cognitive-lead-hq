-- Up path for the local Brain Viewer SQLite file.
-- Data safety: additive column. Existing rows backfill to 'default'. No deletes.
-- This file is the only place the project-column DDL is written.
ALTER TABLE messages ADD COLUMN project TEXT NOT NULL DEFAULT 'default';
CREATE INDEX IF NOT EXISTS idx_messages_project_created
    ON messages(project, created_seq ASC);
CREATE INDEX IF NOT EXISTS idx_messages_project_event
    ON messages(project, event_seq ASC);
