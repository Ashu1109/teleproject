from __future__ import annotations

from typing import Any

import psycopg2
import psycopg2.extras

from calldesk.db.repositories.base import Repository
from calldesk.models.employee import Employee


class EmployeeRepository(Repository[Employee]):
    """Repository for employee roster management."""

    def __init__(self, conn: psycopg2.extensions.connection) -> None:
        self._conn = conn

    def _row_to_employee(self, row: dict[str, Any]) -> Employee:
        aliases_str = row.get("aliases") or ""
        aliases = tuple(a.strip() for a in aliases_str.split(",") if a.strip())
        return Employee(
            employee_id=row["employee_id"],
            full_name=row["full_name"],
            telegram_username=row.get("telegram_username") or "",
            telegram_chat_id=row.get("telegram_chat_id"),
            role=row.get("role") or "",
            active=bool(row.get("active", True)),
            aliases=aliases,
        )

    def _cursor(self) -> psycopg2.extras.RealDictCursor:
        return self._conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

    def find_all(self) -> tuple[Employee, ...]:
        cur = self._cursor()
        cur.execute("SELECT * FROM employees ORDER BY full_name")
        return tuple(self._row_to_employee(row) for row in cur.fetchall())

    def find_by_id(self, entity_id: str) -> Employee | None:
        cur = self._cursor()
        cur.execute("SELECT * FROM employees WHERE employee_id = %s", (entity_id,))
        row = cur.fetchone()
        return self._row_to_employee(row) if row else None

    def find_active(self) -> tuple[Employee, ...]:
        cur = self._cursor()
        cur.execute("SELECT * FROM employees WHERE active = TRUE ORDER BY full_name")
        return tuple(self._row_to_employee(row) for row in cur.fetchall())

    def search(self, query: str) -> tuple[Employee, ...]:
        cur = self._cursor()
        cur.execute(
            "SELECT * FROM employees WHERE full_name ILIKE %s OR aliases ILIKE %s ORDER BY full_name",
            (f"%{query}%", f"%{query}%"),
        )
        return tuple(self._row_to_employee(row) for row in cur.fetchall())

    def create(self, entity: Employee) -> Employee:
        aliases_str = ",".join(entity.aliases)
        cur = self._cursor()
        cur.execute(
            """INSERT INTO employees
               (employee_id, full_name, telegram_username, telegram_chat_id, role, active, aliases)
               VALUES (%s, %s, %s, %s, %s, %s, %s)""",
            (
                entity.employee_id,
                entity.full_name,
                entity.telegram_username,
                entity.telegram_chat_id,
                entity.role,
                entity.active,
                aliases_str,
            ),
        )
        self._conn.commit()
        return entity

    def update(self, entity: Employee) -> Employee:
        aliases_str = ",".join(entity.aliases)
        cur = self._cursor()
        cur.execute(
            """UPDATE employees
               SET full_name = %s, telegram_username = %s, telegram_chat_id = %s,
                   role = %s, active = %s, aliases = %s
               WHERE employee_id = %s""",
            (
                entity.full_name,
                entity.telegram_username,
                entity.telegram_chat_id,
                entity.role,
                entity.active,
                aliases_str,
                entity.employee_id,
            ),
        )
        self._conn.commit()
        return entity

    def delete(self, entity_id: str) -> bool:
        cur = self._cursor()
        cur.execute("DELETE FROM employees WHERE employee_id = %s", (entity_id,))
        deleted = cur.rowcount > 0
        self._conn.commit()
        return deleted
