from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from fastapi import HTTPException

from app.api.service_catalog import get_approved_service_tariff
from app.models.user import RoleEnum


@pytest.mark.asyncio
async def test_tariff_denies_citizen_before_query():
    db = AsyncMock()
    user = SimpleNamespace(tenant_id="tenant-a", is_active=True, role=RoleEnum.CITOYEN)
    with pytest.raises(HTTPException) as exc:
        await get_approved_service_tariff("service-a", db, user)
    assert exc.value.status_code == 403
    db.execute.assert_not_awaited()


@pytest.mark.asyncio
async def test_tariff_denies_missing_tenant():
    db = AsyncMock()
    user = SimpleNamespace(tenant_id=None, is_active=True, role=RoleEnum.SUPER_ADMIN)
    with pytest.raises(HTTPException) as exc:
        await get_approved_service_tariff("service-a", db, user)
    assert exc.value.status_code == 403
    db.execute.assert_not_awaited()
