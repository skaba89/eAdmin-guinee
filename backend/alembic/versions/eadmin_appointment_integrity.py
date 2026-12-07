"""Enforce appointment tenant references and non-overlapping institutional slots."""

from alembic import op

revision = "eadmin_appointment_integrity"
down_revision = "eadmin_module_foundation"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("""
        CREATE EXTENSION IF NOT EXISTS btree_gist;
        ALTER TABLE institutions ADD CONSTRAINT uq_eadmin_institution_tenant_id
            UNIQUE (tenant_id, id);
        ALTER TABLE users ADD CONSTRAINT uq_eadmin_user_tenant_id
            UNIQUE (tenant_id, id);
        ALTER TABLE eadmin_appointment_slots ADD CONSTRAINT fk_eadmin_slot_institution_tenant
            FOREIGN KEY (tenant_id, institution_id) REFERENCES institutions(tenant_id, id);
        ALTER TABLE eadmin_appointment_bookings ADD CONSTRAINT fk_eadmin_booking_citizen_tenant
            FOREIGN KEY (tenant_id, citizen_id) REFERENCES users(tenant_id, id);
        ALTER TABLE eadmin_appointment_slots ADD CONSTRAINT ex_eadmin_slot_overlap
            EXCLUDE USING gist (
                tenant_id WITH =, institution_id WITH =,
                tstzrange(starts_at, ends_at, '[)') WITH &&
            );
    """)


def downgrade() -> None:
    op.execute("""
        ALTER TABLE eadmin_appointment_slots DROP CONSTRAINT ex_eadmin_slot_overlap;
        ALTER TABLE eadmin_appointment_bookings DROP CONSTRAINT fk_eadmin_booking_citizen_tenant;
        ALTER TABLE eadmin_appointment_slots DROP CONSTRAINT fk_eadmin_slot_institution_tenant;
        ALTER TABLE users DROP CONSTRAINT uq_eadmin_user_tenant_id;
        ALTER TABLE institutions DROP CONSTRAINT uq_eadmin_institution_tenant_id;
    """)
    # Keep shared extension installed; other database objects may depend on it.
