from dataclasses import replace
from datetime import datetime, timezone

import pytest

from app.services.gis_coordinates import GeographicPoint
from app.services.gis_institution_features import InstitutionPoint, institution_feature_collection


def test_feature_collection_only_accepts_scoped_reviewed_unique_points():
    point = InstitutionPoint(
        "tenant-a", "inst-a", "Test institution", GeographicPoint(-13.7, 9.5),
        "test-source", datetime.now(timezone.utc),
    )
    result = institution_feature_collection([point], trusted_tenant="tenant-a")
    assert result["features"][0]["geometry"]["coordinates"] == [-13.7, 9.5]
    assert "tenant_id" not in result["features"][0]["properties"]
    assert institution_feature_collection([], trusted_tenant="tenant-a")["features"] == []
    with pytest.raises(ValueError, match="Cross-tenant"):
        institution_feature_collection([point], trusted_tenant="tenant-b")
    with pytest.raises(ValueError, match="Duplicate"):
        institution_feature_collection([point, point], trusted_tenant="tenant-a")
    with pytest.raises(ValueError):
        replace(point, source_reference="")
