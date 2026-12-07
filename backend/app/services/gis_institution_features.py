"""Serialize reviewed public institution points without guessing coordinates."""

from dataclasses import dataclass
from datetime import datetime

from app.services.gis_coordinates import GeographicPoint


@dataclass(frozen=True, slots=True)
class InstitutionPoint:
    tenant_id: str
    institution_id: str
    name: str
    point: GeographicPoint
    source_reference: str
    reviewed_at: datetime

    def __post_init__(self):
        if not all(value.strip() for value in (
            self.tenant_id, self.institution_id, self.name, self.source_reference,
        )):
            raise ValueError("Institution scope and source required")
        if self.reviewed_at.utcoffset() is None:
            raise ValueError("Timezone-aware review required")


def institution_feature_collection(
    points: list[InstitutionPoint], *, trusted_tenant: str,
) -> dict:
    if not trusted_tenant.strip():
        raise ValueError("Tenant required")
    features = []
    seen = set()
    for entry in points:
        if entry.tenant_id != trusted_tenant:
            raise ValueError("Cross-tenant point")
        if entry.institution_id in seen:
            raise ValueError("Duplicate institution point")
        seen.add(entry.institution_id)
        features.append({
            "type": "Feature",
            "id": entry.institution_id,
            "geometry": entry.point.as_geojson(),
            "properties": {
                "name": entry.name,
                "source_reference": entry.source_reference,
                "reviewed_at": entry.reviewed_at.isoformat(),
            },
        })
    return {"type": "FeatureCollection", "features": features}
