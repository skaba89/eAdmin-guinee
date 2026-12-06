import uuid
from unittest.mock import AsyncMock, MagicMock

import pytest
from sqlalchemy.dialects import postgresql

from app.api.analytics import get_request_analytics
from app.models.service_request import ServiceRequestStatusEnum
from app.models.user import RoleEnum, User


@pytest.mark.asyncio
async def test_request_analytics_uses_institution_scope_and_counts():
    user = User(id=uuid.uuid4(), role=RoleEnum.MAIRIE,
                tenant_id="tenant-a", institution_id="mairie-a")
    result = MagicMock()
    result.all.return_value = [(ServiceRequestStatusEnum.SOUMISE, 3)]
    db = AsyncMock()
    db.execute.return_value = result
    response = await get_request_analytics(db=db, current_user=user)
    assert response.total == 3
    assert response.by_status["soumise"] == 3
    assert response.by_status["livree"] == 0
    sql = str(db.execute.await_args.args[0].compile(
        dialect=postgresql.dialect(), compile_kwargs={"literal_binds": True}
    ))
    assert "service_requests.tenant_id = 'tenant-a'" in sql
    assert "service_requests.institution_id = 'mairie-a'" in sql
