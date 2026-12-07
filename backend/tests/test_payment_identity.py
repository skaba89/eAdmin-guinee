from uuid import uuid4

import pytest

from app.services.payment_identity import payment_fingerprint, require_same_request


def test_fingerprint_binds_payment_scope():
    tariff, payer = uuid4(), uuid4()
    original = payment_fingerprint("tenant-a", tariff, 100, payer)
    require_same_request(original, payment_fingerprint("tenant-a", tariff, 100, payer))
    for other in (
        payment_fingerprint("tenant-b", tariff, 100, payer),
        payment_fingerprint("tenant-a", uuid4(), 100, payer),
        payment_fingerprint("tenant-a", tariff, 101, payer),
        payment_fingerprint("tenant-a", tariff, 100, uuid4()),
    ):
        with pytest.raises(ValueError):
            require_same_request(original, other)


@pytest.mark.parametrize("amount", [0, -1, True, 1.5, 10**12 + 1])
def test_invalid_amount(amount):
    with pytest.raises(ValueError):
        payment_fingerprint("tenant-a", uuid4(), amount, uuid4())
