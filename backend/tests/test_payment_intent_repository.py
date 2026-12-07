from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest

from app.services.payment_identity import payment_fingerprint
from app.services.payment_intent_repository import create_payment_intent


@pytest.mark.asyncio
async def test_idempotent_intent_reuses_existing_id_and_rejects_mismatch():
    db = AsyncMock()
    inserted, existing = MagicMock(), MagicMock()
    inserted.scalar_one_or_none.return_value = None
    tariff, payer, intent = uuid4(), uuid4(), uuid4()
    args = dict(tenant_id="tenant-a", tariff_id=tariff, payer_id=payer,
                amount_gnf=100, idempotency_key="test-key")
    existing.mappings.return_value.one_or_none.return_value = {
        "id": intent,
        "request_fingerprint": payment_fingerprint("tenant-a", tariff, 100, payer),
    }
    db.execute.side_effect = [inserted, existing, inserted, existing]
    assert await create_payment_intent(db, **args) == intent
    assert "ON CONFLICT (tenant_id, idempotency_key) DO NOTHING" in str(db.execute.await_args_list[0].args[0])
    args["amount_gnf"] = 101
    with pytest.raises(ValueError, match="different request"):
        await create_payment_intent(db, **args)
