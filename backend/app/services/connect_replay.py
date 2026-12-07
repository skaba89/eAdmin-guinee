"""Claim an authenticated fresh event within the caller's business transaction."""

from datetime import datetime

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.connect_contract import ConnectEvent
from app.services.connect_freshness import verify_fresh_event


async def claim_event(
    db: AsyncSession, event: ConnectEvent, *, trusted_tenant: str,
    trusted_partner: str, key: bytes, signature: str, now: datetime,
) -> bool:
    if not trusted_partner.strip() or len(trusted_partner) > 100:
        raise ValueError("Authenticated partner required")
    if not verify_fresh_event(
        event, key=key, signature=signature, expected_tenant=trusted_tenant, now=now,
    ):
        return False
    result = await db.execute(text("""
        INSERT INTO eadmin_connect_event_claims
            (tenant_id, partner_id, event_id, occurred_at)
        VALUES (:tenant, :partner, :event, :occurred_at)
        ON CONFLICT (tenant_id, partner_id, event_id) DO NOTHING
        RETURNING event_id
    """), {
        "tenant": trusted_tenant, "partner": trusted_partner,
        "event": event.event_id, "occurred_at": event.occurred_at,
    })
    return result.scalar_one_or_none() is not None
