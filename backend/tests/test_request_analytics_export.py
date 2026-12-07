from unittest.mock import AsyncMock, MagicMock

import pytest

from app.api.analytics import export_request_analytics
from app.models.service_request import ServiceRequestStatusEnum
from app.models.user import RoleEnum, User


@pytest.mark.asyncio
async def test_real_request_export_matches_scoped_counts():
    user = User(role=RoleEnum.MAIRIE, tenant_id="tenant-a", institution_id="mairie-a")
    db = AsyncMock()
    result = MagicMock()
    result.all.return_value = [(ServiceRequestStatusEnum.SOUMISE, 2)]
    db.execute.return_value = result

    response = await export_request_analytics(db=db, current_user=user)
    assert response.status_code == 200
    assert response.headers["cache-control"] == "no-store"
    assert response.headers["content-type"].startswith("text/csv")
    assert b"soumise,2\n" in response.body
    assert b"livree,0\n" in response.body
    assert response.body.endswith(b"total,2\n")
    query = str(db.execute.await_args.args[0])
    assert "service_requests.tenant_id =" in query
    assert "service_requests.institution_id =" in query
