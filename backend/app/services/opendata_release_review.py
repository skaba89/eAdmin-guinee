"""Bind an independent review to the exact proposed aggregate release.

No publication endpoint is enabled. The caller must enforce trusted identities,
source authorization, and the full disclosure-risk assessment.
"""

import hashlib
import json
from uuid import UUID

from app.services.opendata_publication import AggregatePublication


def release_fingerprint(publication: AggregatePublication, counts: dict[str, int]) -> str:
    if any(not isinstance(label, str) or not label.strip() for label in counts):
        raise ValueError("Invalid aggregate label")
    publication.suppress_small_cells(counts)
    payload = {
        "dataset_id": str(publication.dataset_id),
        "tenant_id": publication.tenant_id,
        "source_reference": publication.source_reference,
        "minimum_cell_size": publication.minimum_cell_size,
        "counts": counts,
    }
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()


def reviewed_aggregate(
    publication: AggregatePublication, counts: dict[str, int], *,
    prepared_by: UUID, approved_fingerprint: str, disclosure_review_passed: bool,
) -> dict[str, int | None]:
    if not isinstance(prepared_by, UUID) or prepared_by == publication.reviewed_by:
        raise ValueError("Independent reviewer required")
    if disclosure_review_passed is not True:
        raise ValueError("Disclosure assessment required")
    if approved_fingerprint != release_fingerprint(publication, counts):
        raise ValueError("Aggregate differs from reviewed release")
    return publication.suppress_small_cells(counts)
