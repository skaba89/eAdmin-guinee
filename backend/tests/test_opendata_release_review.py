from datetime import datetime, timezone
from uuid import uuid4

import pytest

from app.services.opendata_publication import AggregatePublication
from app.services.opendata_release_review import release_fingerprint, reviewed_aggregate


def test_independent_review_is_bound_to_exact_release():
    prepared = uuid4()
    publication = AggregatePublication(
        uuid4(), "tenant-a", "reviewed-source", uuid4(), datetime.now(timezone.utc),
    )
    counts = {"a": 9, "b": 10}
    fingerprint = release_fingerprint(publication, counts)
    assert fingerprint == release_fingerprint(publication, {"b": 10, "a": 9})
    kwargs = dict(prepared_by=prepared, approved_fingerprint=fingerprint,
                  disclosure_review_passed=True)
    assert reviewed_aggregate(publication, counts, **kwargs) == {"a": None, "b": 10}
    with pytest.raises(ValueError, match="differs"):
        reviewed_aggregate(publication, {"a": 8, "b": 10}, **kwargs)
    with pytest.raises(ValueError, match="Independent"):
        reviewed_aggregate(publication, counts, **{**kwargs, "prepared_by": publication.reviewed_by})
    with pytest.raises(ValueError, match="assessment"):
        reviewed_aggregate(publication, counts, **{**kwargs, "disclosure_review_passed": False})
