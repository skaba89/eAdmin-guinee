"""Country profile invariants; no official profile is inferred from user input."""

from dataclasses import FrozenInstanceError

import pytest

from app.services.country_profiles import GUINEA, resolve_country_profile


def test_guinea_profile_is_backward_compatible():
    profile = resolve_country_profile("GN")
    assert profile is GUINEA
    assert profile.document_heading == "République de Guinée"
    assert profile.language == "fr"
    assert profile.currency == "GNF"
    assert profile.flag_colors == ("#CE1126", "#FCD116", "#009460")
    assert profile.version == 1


@pytest.mark.parametrize("code", ["", "gn", "ZZ", "GN ", "../GN", "SN"])
def test_unapproved_profile_fails_closed(code):
    with pytest.raises(ValueError, match="Unsupported"):
        resolve_country_profile(code)


def test_profile_is_immutable():
    with pytest.raises(FrozenInstanceError):
        setattr(GUINEA, "currency", "USD")
