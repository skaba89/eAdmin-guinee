"""Verify signed event freshness before a durable replay claim.

This check does not replace a persistent unique event claim or partner authorization.
"""

from datetime import datetime, timedelta, timezone

from app.services.connect_contract import ConnectEvent
from app.services.connect_integrity import verify_event


def verify_fresh_event(
    event: ConnectEvent, *, key: bytes, signature: str,
    expected_tenant: str, now: datetime,
) -> bool:
    if now.utcoffset() is None or not expected_tenant.strip():
        raise ValueError("Trusted tenant and timezone-aware clock required")
    if event.tenant_id != expected_tenant:
        return False
    age = now.astimezone(timezone.utc) - event.occurred_at.astimezone(timezone.utc)
    if not -timedelta(seconds=30) <= age <= timedelta(minutes=5):
        return False
    return verify_event(event, key, signature)
