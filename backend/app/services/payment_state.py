"""Payment lifecycle domain contract. No provider or collection is enabled."""

from enum import StrEnum


class PaymentStatus(StrEnum):
    CREATED = "created"
    PENDING = "pending"
    CONFIRMED = "confirmed"
    FAILED = "failed"
    EXPIRED = "expired"
    REFUNDED = "refunded"


_TRANSITIONS = {
    PaymentStatus.CREATED: frozenset({PaymentStatus.PENDING, PaymentStatus.EXPIRED}),
    PaymentStatus.PENDING: frozenset({
        PaymentStatus.CONFIRMED, PaymentStatus.FAILED, PaymentStatus.EXPIRED,
    }),
    PaymentStatus.CONFIRMED: frozenset({PaymentStatus.REFUNDED}),
    PaymentStatus.FAILED: frozenset(),
    PaymentStatus.EXPIRED: frozenset(),
    PaymentStatus.REFUNDED: frozenset(),
}


def validate_transition(
    current: PaymentStatus,
    target: PaymentStatus,
    *,
    verified_provider_event: bool = False,
) -> None:
    """Domain guard only; callers must authenticate events and persist atomically."""
    if not isinstance(current, PaymentStatus) or not isinstance(target, PaymentStatus):
        raise ValueError("Invalid payment status")
    if target not in _TRANSITIONS[current]:
        raise ValueError("Invalid payment transition")
    if target in {PaymentStatus.CONFIRMED, PaymentStatus.REFUNDED}:
        if verified_provider_event is not True:
            raise ValueError("Verified provider evidence required")
