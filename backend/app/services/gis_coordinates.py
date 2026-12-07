"""Validated WGS84 point contract for future institution mapping."""

from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True, slots=True)
class GeographicPoint:
    longitude: float
    latitude: float

    def __post_init__(self):
        for value, bound in ((self.longitude, 180), (self.latitude, 90)):
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ValueError("Numeric coordinate required")
            if not -bound <= value <= bound or not isfinite(value):
                raise ValueError("Coordinate out of WGS84 bounds")

    def as_geojson(self) -> dict:
        return {"type": "Point", "coordinates": [self.longitude, self.latitude]}
