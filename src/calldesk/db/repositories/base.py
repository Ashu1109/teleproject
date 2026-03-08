from __future__ import annotations

import sqlite3
from abc import ABC, abstractmethod
from typing import Generic, TypeVar

T = TypeVar("T")


class Repository(ABC, Generic[T]):
    """Abstract base repository with standard CRUD operations."""

    def __init__(self, conn: sqlite3.Connection) -> None:
        self._conn = conn

    @abstractmethod
    def find_all(self) -> tuple[T, ...]:
        ...

    @abstractmethod
    def find_by_id(self, entity_id: str) -> T | None:
        ...

    @abstractmethod
    def create(self, entity: T) -> T:
        ...

    @abstractmethod
    def update(self, entity: T) -> T:
        ...

    @abstractmethod
    def delete(self, entity_id: str) -> bool:
        ...
