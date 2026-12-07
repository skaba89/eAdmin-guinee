"""Fail-closed publication contract for reviewed aggregate datasets."""

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass(frozen=True, slots=True)
class AggregatePublication:
    dataset_id: UUID
    tenant_id: str
    source_reference: str
    reviewed_by: UUID
    reviewed_at: datetime
    minimum_cell_size: int = 10

    def __post_init__(self):
        if not self.tenant_id.strip() or not self.source_reference.strip():
            raise ValueError("Tenant and source required")
        if not isinstance(self.reviewed_by, UUID):
            raise ValueError("Reviewer required")
        if self.reviewed_at.utcoffset() is None:
            raise ValueError("Timezone-aware review required")
        if type(self.minimum_cell_size) is not int or self.minimum_cell_size < 10:
            raise ValueError("Minimum cell size must be at least ten")

    def suppress_small_cells(self, counts: dict[str, int]) -> dict[str, int | None]:
        """Suppress small counts; callers must assess differencing before release."""
        result = {}
        for label, count in counts.items():
            if type(count) is not int or count < 0:
                raise ValueError("Invalid aggregate count")
            result[label] = count if count >= self.minimum_cell_size else None
        return result
