from datetime import datetime, timedelta, timezone

import pytest

from app.services.appointment_slots import AppointmentSlot, validate_bookable


def test_overlap_is_institution_scoped_and_half_open():
    start = datetime(2030, 1, 1, 10, tzinfo=timezone.utc)
    end = start + timedelta(minutes=30)
    slot = AppointmentSlot("mairie-a", start, end)
    assert slot.overlaps(AppointmentSlot("mairie-a", start, end))
    assert not slot.overlaps(AppointmentSlot("mairie-b", start, end))
    assert not slot.overlaps(AppointmentSlot("mairie-a", end, end + timedelta(minutes=30)))


def test_past_and_naive_dates_rejected():
    now = datetime.now(timezone.utc)
    slot = AppointmentSlot("mairie-a", now, now + timedelta(minutes=30))
    with pytest.raises(ValueError):
        validate_bookable(slot, now)
    with pytest.raises(ValueError):
        AppointmentSlot("mairie-a", now.replace(tzinfo=None), slot.ends_at)


@pytest.mark.parametrize("minutes", [-5, 0, 4, 241])
def test_invalid_duration(minutes):
    now = datetime.now(timezone.utc)
    with pytest.raises(ValueError):
        AppointmentSlot("mairie-a", now, now + timedelta(minutes=minutes))
