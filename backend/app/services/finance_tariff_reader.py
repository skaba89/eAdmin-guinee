"""Read an effective approved tariff in the authenticated tenant's scope.

Internal service only. The dormant table remains inaccessible to application
roles until a reviewed RLS policy is installed. No fee-label fallback.
"""

from datetime import datetime

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.finance_tariffs import ApprovedTariff


async def read_approved_tariff(
    db: AsyncSession, *, tenant_id: str, service_id: str, at: datetime,
) -> ApprovedTariff | None:
    if not tenant_id.strip() or not service_id.strip() or at.utcoffset() is None:
        raise ValueError("Trusted tenant, service and aware timestamp required")
    result = await db.execute(
        text("""
            SELECT t.service_id, t.catalog_version, t.amount_gnf,
                   t.source_reference, t.effective_from, t.effective_to
            FROM eadmin_tariffs t
            JOIN administrative_services s
              ON s.tenant_id = t.tenant_id AND s.service_id = t.service_id
             AND s.version = t.catalog_version
            WHERE t.tenant_id = :tenant AND t.service_id = :service
              AND s.policy_status = 'approved' AND s.is_active
              AND length(trim(s.source_reference)) > 0
              AND s.effective_from <= :at
              AND (s.effective_to IS NULL OR s.effective_to > :at)
              AND t.effective_from <= :at
              AND (t.effective_to IS NULL OR t.effective_to > :at)
            ORDER BY t.catalog_version DESC
            LIMIT 2
        """),
        {"tenant": tenant_id, "service": service_id, "at": at},
    )
    rows = result.mappings().all()
    if not rows:
        return None
    if len(rows) != 1:
        raise ValueError("Ambiguous active tariff")
    return ApprovedTariff(**dict(rows[0]))
