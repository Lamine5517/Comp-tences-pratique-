from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class Status(str, Enum):
    SUCCESS = "success"
    PARTIAL = "partial"
    NEEDS_CONFIRMATION = "needs_confirmation"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass
class SkillResult:
    """Résultat minimal commun à tous les skills."""

    status: Status
    request_id: str
    warnings: list[str] = field(default_factory=list)
    requires_confirmation: bool = False
    next_actions: list[str] = field(default_factory=list)
    data: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "status": self.status.value,
            "request_id": self.request_id,
            "warnings": list(self.warnings),
            "requires_confirmation": self.requires_confirmation,
            "next_actions": list(self.next_actions),
            "data": dict(self.data),
        }
