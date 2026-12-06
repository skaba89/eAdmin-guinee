"""Immutable national deployment profiles; no browser-supplied country selection."""

from dataclasses import dataclass
from types import MappingProxyType
from typing import Mapping


@dataclass(frozen=True, slots=True)
class CountryProfile:
    code: str
    document_heading: str
    language: str
    currency: str
    flag_colors: tuple[str, str, str]
    version: int


GUINEA = CountryProfile(
    code="GN",
    document_heading="République de Guinée",
    language="fr",
    currency="GNF",
    flag_colors=("#CE1126", "#FCD116", "#009460"),
    version=1,
)

_PROFILES: Mapping[str, CountryProfile] = MappingProxyType({"GN": GUINEA})


def resolve_country_profile(code: str) -> CountryProfile:
    """Resolve an explicitly selected, approved deployment country or fail closed."""
    try:
        return _PROFILES[code]
    except KeyError as exc:
        raise ValueError("Unsupported national deployment profile") from exc
