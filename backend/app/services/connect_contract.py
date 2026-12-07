"""Data-minimized outbound interoperability envelope; no network transport."""

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


_ALLOWED_EVENTS = frozenset({"request.status_changed", "appointment.cancelled"})


@dataclass(frozen=True, slots=True)
class ConnectEvent:
    event_id: UUID
    tenant_id: str
    event_type: str
    resource_id: UUID
    occurred_at: datetime

    def __post_init__(self):
        if not self.tenant_id.strip():
            raise ValueError("Trusted tenant required")
        if self.event_type not in _ALLOWED_EVENTS:
            raise ValueError("Unsupported event type")
        if self.occurred_at.utcoffset() is None:
            raise ValueError("Timezone-aware timestamp required")

    def as_envelope(self) -> dict[str, str | int]:
        return {
            "schema_version": 1,
            "event_id": str(self.event_id),
            "tenant_id": self.tenant_id,
            "event_type": self.event_type,
            "resource_id": str(self.resource_id),
            "occurred_at": self.occurred_at.isoformat(),
        }
