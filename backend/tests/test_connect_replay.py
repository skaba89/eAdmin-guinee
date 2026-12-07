from datetime import datetime, timezone
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest

from app.services.connect_contract import ConnectEvent
from app.services.connect_integrity import sign_event
from app.services.connect_replay import claim_event


@pytest.mark.asyncio
async def test_claim_rejects_bad_scope_and_duplicate():
    db = AsyncMock()
    result = MagicMock()
    db.execute.return_value = result
    now = datetime.now(timezone.utc)
    event = ConnectEvent(uuid4(), "tenant-a", "request.status_changed", uuid4(), now)
    key = bytes(range(32))
    args = dict(trusted_tenant="tenant-a", trusted_partner="partner-a",
                key=key, signature=sign_event(event, key), now=now)
    assert not await claim_event(db, event, **{**args, "trusted_tenant": "tenant-b"})
    db.execute.assert_not_awaited()
    result.scalar_one_or_none.side_effect = [event.event_id, None]
    assert await claim_event(db, event, **args)
    assert not await claim_event(db, event, **args)
    assert "ON CONFLICT" in str(db.execute.await_args.args[0])
