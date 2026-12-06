"""Strict monetary tariff contract for future approved fee schedules.

Existing descriptive catalog fee labels are not payment instructions.
"""

from dataclasses import dataclass
from datetime import datetime
import re


@dataclass(frozen=True, slots=True)
class ApprovedTariff:
    service_id: str
    catalog_version: int
    amount_gnf: int
    source_reference: str
    effective_from: datetime
    effective_to: datetime | None = None

    def __post_init__(self):
        if not self.service_id.strip() or type(self.catalog_version) is not int:
            raise ValueError("Invalid service revision")
        if self.catalog_version < 1:
            raise ValueError("Invalid service revision")
        if type(self.amount_gnf) is not int or not 0 <= self.amount_gnf <= 10**12:
            raise ValueError("Invalid whole-franc tariff")
        if not self.source_reference.strip():
            raise ValueError("Institutional source required")
        if self.effective_from.utcoffset() is None:
            raise ValueError("Timezone required")
        if self.effective_to is not None and (
            self.effective_to.utcoffset() is None
            or self.effective_to <= self.effective_from
        ):
            raise ValueError("Invalid effective interval")

    def active_at(self, at: datetime) -> bool:
        if at.utcoffset() is None:
            raise ValueError("Timezone required")
        return self.effective_from <= at and (
            self.effective_to is None or at < self.effective_to
        )


def parse_explicit_gnf_amount(value: str) -> int:
    """Parse only canonical machine-readable whole GNF, never legacy labels."""
    if not re.fullmatch(r"0|[1-9][0-9]{0,12}", value):
        raise ValueError("Explicit whole-franc amount required")
    amount = int(value)
    if amount > 10**12:
        raise ValueError("Tariff exceeds configured technical ceiling")
    return amount
