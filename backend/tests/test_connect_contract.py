from datetime import datetime, timezone
from uuid import uuid4

import pytest

from app.services.connect_contract import ConnectEvent


def test_envelope_contains_only_allowlisted_metadata():
    event = ConnectEvent(
        uuid4(), "tenant-a", "request.status_changed", uuid4(),
        datetime.now(timezone.utc),
    )
    assert set(event.as_envelope()) == {
        "schema_version", "event_id", "tenant_id", "event_type",
        "resource_id", "occurred_at",
    }
    assert event.as_envelope()["schema_version"] == 1


def test_unapproved_event_and_missing_tenant_rejected():
    now = datetime.now(timezone.utc)
    with pytest.raises(ValueError):
        ConnectEvent(uuid4(), "tenant-a", "unknown", uuid4(), now)
    with pytest.raises(ValueError):
        ConnectEvent(uuid4(), "", "request.status_changed", uuid4(), now)
