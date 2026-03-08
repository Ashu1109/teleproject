from __future__ import annotations

from contextlib import contextmanager
from typing import Generator

import psycopg2
import psycopg2.extras


def create_connection(database_url: str) -> psycopg2.extensions.connection:
    """Create a new PostgreSQL connection."""
    conn = psycopg2.connect(database_url)
    conn.autocommit = False
    return conn


@contextmanager
def get_connection(database_url: str) -> Generator[psycopg2.extensions.connection, None, None]:
    """Context manager that yields a connection and handles cleanup."""
    conn = create_connection(database_url)
    try:
        yield conn
    finally:
        conn.close()


@contextmanager
def transaction(
    conn: psycopg2.extensions.connection,
) -> Generator[psycopg2.extensions.connection, None, None]:
    """Context manager for transactional operations. Commits on success, rolls back on error."""
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise


def get_dict_cursor(
    conn: psycopg2.extensions.connection,
) -> psycopg2.extras.RealDictCursor:
    """Return a cursor that returns rows as dicts."""
    return conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
