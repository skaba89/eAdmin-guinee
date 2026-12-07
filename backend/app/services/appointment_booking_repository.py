"""Internal booking persistence; caller must authenticate and authorize.

The transaction remains owned by the caller. No public API or RLS policy
is enabled by this module.
"""

from uuid import UUID, uuid4

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession


async def reserve_slot(
    db: AsyncSession, *, tenant_id: str, slot_id: UUID, citizen_id: UUID,
) -> UUID:
    if not tenant_id.strip():
        raise ValueError("Trusted tenant required")
    result = await db.execute(text("""
        INSERT INTO eadmin_appointment_bookings (id, tenant_id, slot_id, citizen_id)
        SELECT :id, s.tenant_id, s.id, u.id
        FROM eadmin_appointment_slots s
        JOIN users u ON u.tenant_id = s.tenant_id AND u.id = :citizen
        JOIN institutions i ON i.tenant_id = s.tenant_id AND i.id = s.institution_id
        WHERE s.tenant_id = :tenant AND s.id = :slot
            AND s.starts_at > now() AND u.is_active AND u.role = 'CITOYEN'
            AND i.is_active
        ON CONFLICT (tenant_id, slot_id) WHERE cancelled_at IS NULL
        DO NOTHING
        RETURNING id
    """), {"id": uuid4(), "tenant": tenant_id, "slot": slot_id, "citizen": citizen_id})
    booking_id = result.scalar_one_or_none()
    if booking_id is None:
        raise ValueError("Slot unavailable or citizen ineligible")
    return booking_id


async def cancel_booking(
    db: AsyncSession, *, tenant_id: str, booking_id: UUID, citizen_id: UUID,
) -> bool:
    if not tenant_id.strip():
        raise ValueError("Trusted tenant required")
    result = await db.execute(text("""
        UPDATE eadmin_appointment_bookings b
        SET cancelled_at = now()
        FROM eadmin_appointment_slots s
        WHERE b.tenant_id = :tenant AND b.id = :booking AND b.citizen_id = :citizen
            AND b.cancelled_at IS NULL AND s.tenant_id = b.tenant_id
            AND s.id = b.slot_id AND s.starts_at > now()
        RETURNING b.id
    """), {"tenant": tenant_id, "booking": booking_id, "citizen": citizen_id})
    return result.scalar_one_or_none() is not None
