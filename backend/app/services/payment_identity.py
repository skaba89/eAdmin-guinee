"""Canonical payment request identity. No payment provider or runtime activation."""

import hashlib
import json
from uuid import UUID


def payment_fingerprint(
    tenant_id: str, tariff_id: UUID, amount_gnf: int, payer_id: UUID,
) -> str:
    if not tenant_id.strip() or not isinstance(tariff_id, UUID) or not isinstance(payer_id, UUID):
        raise ValueError("Trusted payment scope required")
    if type(amount_gnf) is not int or not 0 < amount_gnf <= 10**12:
        raise ValueError("Invalid payment amount")
    payload = json.dumps(
        {
            "tenant": tenant_id, "tariff": str(tariff_id),
            "amount_gnf": amount_gnf, "payer": str(payer_id), "version": 1,
        },
        sort_keys=True, separators=(",", ":"), ensure_ascii=False,
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def require_same_request(existing: str, proposed: str) -> None:
    if existing != proposed:
        raise ValueError("Idempotency key already used for a different request")
