from datetime import datetime, timedelta, timezone

import pytest

from app.services.finance_tariffs import ApprovedTariff, parse_explicit_gnf_amount


@pytest.mark.parametrize("value", ["Gratuit", "10 000 GNF", "-1", "1.5", "01", "1e3", "1000000000001"])
def test_legacy_or_ambiguous_fee_is_not_a_payment_amount(value):
    with pytest.raises(ValueError):
        parse_explicit_gnf_amount(value)


def test_explicit_amount():
    assert parse_explicit_gnf_amount("0") == 0
    assert parse_explicit_gnf_amount("25000") == 25000


def test_effective_interval_and_source():
    now = datetime.now(timezone.utc)
    end = now + timedelta(days=1)
    tariff = ApprovedTariff("pilot", 1, 25000, "TEST-SOURCE", now, end)
    assert tariff.active_at(now)
    assert not tariff.active_at(end)
    with pytest.raises(ValueError):
        ApprovedTariff("pilot", 1, 25000, "", now)
    with pytest.raises(ValueError):
        ApprovedTariff("pilot", 1, True, "TEST-SOURCE", now)
