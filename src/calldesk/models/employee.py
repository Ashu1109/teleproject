from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Employee:
    employee_id: str
    full_name: str
    telegram_username: str = ""
    telegram_chat_id: int | None = None
    role: str = ""
    active: bool = True
    aliases: tuple[str, ...] = field(default_factory=tuple)
