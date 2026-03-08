from __future__ import annotations

import psycopg2


_TABLES = [
    """
    CREATE TABLE IF NOT EXISTS employees (
        employee_id TEXT PRIMARY KEY,
        full_name TEXT NOT NULL,
        telegram_username TEXT DEFAULT '',
        telegram_chat_id BIGINT,
        role TEXT DEFAULT '',
        active BOOLEAN DEFAULT TRUE,
        aliases TEXT DEFAULT ''
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS processing_jobs (
        job_id TEXT PRIMARY KEY,
        chat_id BIGINT NOT NULL,
        message_id BIGINT NOT NULL,
        sender_name TEXT NOT NULL,
        file_id TEXT NOT NULL,
        file_unique_id TEXT NOT NULL,
        file_size INTEGER DEFAULT 0,
        duration_seconds INTEGER DEFAULT 0,
        mime_type TEXT DEFAULT '',
        status TEXT NOT NULL DEFAULT 'pending',
        transcript TEXT,
        error_message TEXT,
        created_at TIMESTAMPTZ NOT NULL,
        completed_at TIMESTAMPTZ
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS tasks (
        task_id TEXT PRIMARY KEY,
        job_id TEXT NOT NULL REFERENCES processing_jobs(job_id),
        title TEXT NOT NULL,
        assignee_name TEXT NOT NULL,
        assignee_id TEXT REFERENCES employees(employee_id),
        deadline TEXT,
        priority TEXT NOT NULL DEFAULT 'medium',
        category TEXT NOT NULL DEFAULT 'action_item',
        notes TEXT,
        created_at TIMESTAMPTZ NOT NULL
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS event_logs (
        log_id SERIAL PRIMARY KEY,
        timestamp TIMESTAMPTZ NOT NULL,
        level TEXT NOT NULL,
        source TEXT NOT NULL,
        message TEXT NOT NULL,
        details TEXT
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS settings (
        key TEXT PRIMARY KEY,
        value TEXT NOT NULL
    )
    """,
]

_INDEXES = [
    "CREATE INDEX IF NOT EXISTS idx_tasks_job_id ON tasks(job_id)",
    "CREATE INDEX IF NOT EXISTS idx_tasks_assignee_id ON tasks(assignee_id)",
    "CREATE INDEX IF NOT EXISTS idx_jobs_status ON processing_jobs(status)",
    "CREATE INDEX IF NOT EXISTS idx_jobs_chat_id ON processing_jobs(chat_id)",
    "CREATE INDEX IF NOT EXISTS idx_logs_timestamp ON event_logs(timestamp)",
]


def initialize_db(conn: psycopg2.extensions.connection) -> None:
    """Create all tables and indexes if they don't exist."""
    cursor = conn.cursor()
    for ddl in _TABLES:
        cursor.execute(ddl)
    for idx in _INDEXES:
        cursor.execute(idx)
    conn.commit()
