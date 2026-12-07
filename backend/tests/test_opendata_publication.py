from datetime import datetime, timezone
from uuid import uuid4

import pytest

from app.services.opendata_publication import AggregatePublication


def publication(**kwargs):
    return AggregatePublication(
        uuid4(), "tenant-a", "reviewed-source", uuid4(),
        datetime.now(timezone.utc), **kwargs,
    )


def test_small_cells_are_suppressed():
    assert publication().suppress_small_cells({"a": 0, "b": 9, "c": 10}) == {
        "a": None, "b": None, "c": 10,
    }


@pytest.mark.parametrize("count", [-1, True, 2.5])
def test_invalid_count(count):
    with pytest.raises(ValueError):
        publication().suppress_small_cells({"a": count})


def test_threshold_cannot_be_weakened():
    with pytest.raises(ValueError):
        publication(minimum_cell_size=9)
