from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass(slots=True)
class MemoryManager:
    long_term_store: list[dict[str, Any]] = field(default_factory=list)

    def recall(self, user_id: str, query: str, limit: int = 3) -> list[dict[str, Any]]:
        records = [item for item in self.long_term_store if item.get("user_id") == user_id]
        return records[-limit:]

    def write(self, payload: dict[str, Any]) -> None:
        record = {
            "created_at": datetime.utcnow().isoformat(),
            **payload,
        }
        self.long_term_store.append(record)

    def init_short_term(self, query: str) -> dict[str, Any]:
        return {
            "query": query,
            "subtask_status": {},
            "tool_trace": [],
        }
