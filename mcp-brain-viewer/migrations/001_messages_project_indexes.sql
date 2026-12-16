-- Idempotent index ensure. Safe to run on every open after the column exists.
CREATE INDEX IF NOT EXISTS idx_messages_project_created
    ON messages(project, created_seq ASC);
CREATE INDEX IF NOT EXISTS idx_messages_project_event
    ON messages(project, event_seq ASC);
