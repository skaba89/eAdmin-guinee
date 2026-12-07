from dataclasses import replace
from datetime import datetime, timedelta, timezone
from uuid import uuid4

import pytest

from app.services.connect_contract import ConnectEvent
from app.services.connect_freshness import verify_fresh_event
from app.services.connect_integrity import sign_event


@pytest.mark.parametrize("seconds,expected", [(-31, False), (-30, True), (0, True), (300, True), (301, False)])
def test_event_freshness(seconds, expected):
    now = datetime.now(timezone.utc)
    event = ConnectEvent(uuid4(), "tenant-a", "request.status_changed", uuid4(),
                         now - timedelta(seconds=seconds))
    key = bytes(range(32))
    signature = sign_event(event, key)
    assert verify_fresh_event(
        event, key=key, signature=signature, expected_tenant="tenant-a", now=now,
    ) is expected
    assert not verify_fresh_event(
        event, key=key, signature=signature, expected_tenant="tenant-b", now=now,
    )
    assert not verify_fresh_event(
        replace(event, resource_id=uuid4()), key=key, signature=signature,
        expected_tenant="tenant-a", now=now,
    )
