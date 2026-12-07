import pytest

from app.services.payment_state import PaymentStatus, validate_transition


def test_pending_requires_provider_evidence_for_confirmation():
    with pytest.raises(ValueError, match="evidence"):
        validate_transition(PaymentStatus.PENDING, PaymentStatus.CONFIRMED)
    validate_transition(
        PaymentStatus.PENDING, PaymentStatus.CONFIRMED, verified_provider_event=True,
    )


@pytest.mark.parametrize("current", [
    PaymentStatus.CREATED, PaymentStatus.FAILED, PaymentStatus.EXPIRED,
    PaymentStatus.REFUNDED, PaymentStatus.CONFIRMED,
])
def test_cannot_confirm_outside_pending_state(current):
    with pytest.raises(ValueError, match="transition"):
        validate_transition(current, PaymentStatus.CONFIRMED, verified_provider_event=True)


def test_refund_requires_verified_event():
    with pytest.raises(ValueError, match="evidence"):
        validate_transition(PaymentStatus.CONFIRMED, PaymentStatus.REFUNDED)
    validate_transition(
        PaymentStatus.CONFIRMED, PaymentStatus.REFUNDED, verified_provider_event=True,
    )


def test_creation_and_expiration():
    validate_transition(PaymentStatus.CREATED, PaymentStatus.PENDING)
    validate_transition(PaymentStatus.PENDING, PaymentStatus.EXPIRED)
