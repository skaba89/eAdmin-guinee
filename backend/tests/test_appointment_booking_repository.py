from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest

from app.services.appointment_booking_repository import cancel_booking, reserve_slot


@pytest.mark.asyncio
async def test_reservation_rejects_unavailable_slot():
    db = AsyncMock()
    result = MagicMock()
    result.scalar_one_or_none.return_value = None
    db.execute.return_value = result
    args = dict(tenant_id="tenant-a", slot_id=uuid4(), citizen_id=uuid4())
    with pytest.raises(ValueError, match="unavailable"):
        await reserve_slot(db, **args)
    assert "ON CONFLICT (tenant_id, slot_id)" in str(db.execute.await_args.args[0])
    result.scalar_one_or_none.return_value = uuid4()
    assert await reserve_slot(db, **args) == result.scalar_one_or_none.return_value


@pytest.mark.asyncio
async def test_cancel_is_scoped_to_citizen_and_future_slot():
    db = AsyncMock()
    result = MagicMock()
    result.scalar_one_or_none.return_value = None
    db.execute.return_value = result
    assert not await cancel_booking(
        db, tenant_id="tenant-a", booking_id=uuid4(), citizen_id=uuid4(),
    )
    query = str(db.execute.await_args.args[0])
    assert "b.citizen_id = :citizen" in query
    assert "s.starts_at > now()" in query
