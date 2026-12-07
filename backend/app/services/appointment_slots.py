"""Appointment scheduling domain rules; no reservation persistence or public API."""

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone


@dataclass(frozen=True, slots=True)
class AppointmentSlot:
    institution_id: str
    starts_at: datetime
    ends_at: datetime

    def __post_init__(self):
        if not self.institution_id.strip():
            raise ValueError("Institution required")
        if self.starts_at.utcoffset() is None or self.ends_at.utcoffset() is None:
            raise ValueError("Timezone-aware timestamps required")
        duration = self.ends_at.astimezone(timezone.utc) - self.starts_at.astimezone(timezone.utc)
        if not timedelta(minutes=5) <= duration <= timedelta(hours=4):
            raise ValueError("Invalid appointment duration")

    def overlaps(self, other: "AppointmentSlot") -> bool:
        return (
            self.institution_id == other.institution_id
            and self.starts_at.astimezone(timezone.utc) < other.ends_at.astimezone(timezone.utc)
            and other.starts_at.astimezone(timezone.utc) < self.ends_at.astimezone(timezone.utc)
        )


def validate_bookable(slot: AppointmentSlot, now: datetime) -> None:
    if now.utcoffset() is None:
        raise ValueError("Timezone-aware clock required")
    if slot.starts_at.astimezone(timezone.utc) <= now.astimezone(timezone.utc):
        raise ValueError("Appointment must start in the future")
