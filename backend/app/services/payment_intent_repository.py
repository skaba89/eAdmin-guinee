"""Internal atomic payment-intent persistence; not exposed as an API.

Caller must authorize payer and resolve an approved tariff. RLS stays dormant.
The caller owns the transaction and must roll back on failure.
"""

from uuid import UUID, uuid4

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.payment_identity import payment_fingerprint, require_same_request


async def create_payment_intent(
    db: AsyncSession, *, tenant_id: str, tariff_id: UUID,
    payer_id: UUID, amount_gnf: int, idempotency_key: str,
) -> UUID:
    if not idempotency_key.strip() or len(idempotency_key) > 128:
        raise ValueError("Invalid idempotency key")
    fingerprint = payment_fingerprint(tenant_id, tariff_id, amount_gnf, payer_id)
    params = {
        "id": uuid4(), "tenant": tenant_id, "tariff": tariff_id,
        "amount": amount_gnf, "key": idempotency_key, "fingerprint": fingerprint,
    }
    result = await db.execute(text("""
        INSERT INTO eadmin_payment_intents
            (id, tenant_id, tariff_id, amount_gnf, idempotency_key, request_fingerprint)
        SELECT :id, t.tenant_id, t.id, t.amount_gnf, :key, :fingerprint
        FROM eadmin_tariffs t
        JOIN administrative_services s ON s.tenant_id = t.tenant_id
            AND s.service_id = t.service_id AND s.version = t.catalog_version
        WHERE t.tenant_id = :tenant AND t.id = :tariff AND t.amount_gnf = :amount
            AND t.effective_from <= now() AND (t.effective_to IS NULL OR t.effective_to > now())
            AND s.policy_status = 'approved' AND s.is_active
            AND length(trim(s.source_reference)) > 0
            AND s.effective_from <= now() AND (s.effective_to IS NULL OR s.effective_to > now())
        ON CONFLICT (tenant_id, idempotency_key) DO NOTHING
        RETURNING id
    """), params)
    created = result.scalar_one_or_none()
    if created is not None:
        return created
    # A separate statement observes a committed competing insert under READ COMMITTED.
    existing = (await db.execute(text("""
        SELECT id, request_fingerprint FROM eadmin_payment_intents
        WHERE tenant_id = :tenant AND idempotency_key = :key
    """), {"tenant": tenant_id, "key": idempotency_key})).mappings().one_or_none()
    if existing is None:
        raise ValueError("Approved effective tariff or existing intent unavailable")
    require_same_request(existing["request_fingerprint"], fingerprint)
    return existing["id"]
