from datetime import datetime, timezone
from unittest.mock import AsyncMock, MagicMock

import pytest

from app.services.finance_tariff_reader import read_approved_tariff


@pytest.mark.asyncio
async def test_reader_requires_approved_scoped_tariff_and_never_guesses():
    db = AsyncMock()
    result = MagicMock()
    result.mappings.return_value.all.return_value = []
    db.execute.return_value = result
    at = datetime.now(timezone.utc)
    assert await read_approved_tariff(db, tenant_id="a", service_id="s", at=at) is None
    query, params = db.execute.await_args.args
    assert "t.tenant_id = :tenant" in str(query)
    assert "s.policy_status = 'approved'" in str(query)
    assert params == {"tenant": "a", "service": "s", "at": at}
    result.mappings.return_value.all.return_value = [{}, {}]
    with pytest.raises(ValueError, match="Ambiguous"):
        await read_approved_tariff(db, tenant_id="a", service_id="s", at=at)
