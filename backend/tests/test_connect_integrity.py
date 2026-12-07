from dataclasses import replace
from datetime import datetime, timezone
from uuid import uuid4

import pytest

from app.services.connect_contract import ConnectEvent
from app.services.connect_integrity import sign_event, verify_event


def test_signature_binds_tenant_and_payload():
    event = ConnectEvent(
        uuid4(), "tenant-a", "request.status_changed", uuid4(),
        datetime.now(timezone.utc),
    )
    key = bytes(range(32))
    signature = sign_event(event, key)
    assert verify_event(event, key, signature)
    assert not verify_event(replace(event, tenant_id="tenant-b"), key, signature)
    assert not verify_event(replace(event, resource_id=uuid4()), key, signature)
    assert not verify_event(event, bytes(range(1, 33)), signature)
    assert not verify_event(event, key, "x" * 64)
    with pytest.raises(ValueError):
        sign_event(event, b"short")
