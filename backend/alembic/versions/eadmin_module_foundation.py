"""Create dormant module persistence with deny-by-default RLS.

Revision ID: eadmin_module_foundation
Revises: notification_outbox_tenant_rls
"""

from alembic import op

revision = "eadmin_module_foundation"
down_revision = "notification_outbox_tenant_rls"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("""
        CREATE TABLE eadmin_tariffs (
            id uuid PRIMARY KEY,
            tenant_id varchar(100) NOT NULL REFERENCES tenants(id),
            service_id varchar(100) NOT NULL,
            catalog_version integer NOT NULL CHECK (catalog_version > 0),
            amount_gnf bigint NOT NULL CHECK (amount_gnf BETWEEN 0 AND 1000000000000),
            source_reference varchar(500) NOT NULL CHECK (length(trim(source_reference)) > 0),
            effective_from timestamptz NOT NULL,
            effective_to timestamptz,
            CHECK (effective_to IS NULL OR effective_to > effective_from),
            FOREIGN KEY (tenant_id, service_id, catalog_version)
                REFERENCES administrative_services(tenant_id, service_id, version),
            UNIQUE (tenant_id, service_id, catalog_version),
            UNIQUE (tenant_id, id)
        );
        CREATE TABLE eadmin_payment_intents (
            id uuid PRIMARY KEY,
            tenant_id varchar(100) NOT NULL REFERENCES tenants(id),
            tariff_id uuid NOT NULL,
            idempotency_key varchar(128) NOT NULL CHECK (length(trim(idempotency_key)) > 0),
            request_fingerprint varchar(64) NOT NULL CHECK (request_fingerprint ~ '^[0-9a-f]{64}$'),
            amount_gnf bigint NOT NULL CHECK (amount_gnf > 0 AND amount_gnf <= 1000000000000),
            status varchar(16) NOT NULL DEFAULT 'created'
                CHECK (status IN ('created','pending','confirmed','failed','expired','refunded')),
            created_at timestamptz NOT NULL DEFAULT now(),
            FOREIGN KEY (tenant_id, tariff_id) REFERENCES eadmin_tariffs(tenant_id, id),
            UNIQUE (tenant_id, idempotency_key)
        );
        CREATE TABLE eadmin_appointment_slots (
            id uuid PRIMARY KEY,
            tenant_id varchar(100) NOT NULL REFERENCES tenants(id),
            institution_id varchar(100) NOT NULL REFERENCES institutions(id),
            starts_at timestamptz NOT NULL,
            ends_at timestamptz NOT NULL,
            CHECK (ends_at - starts_at BETWEEN interval '5 minutes' AND interval '4 hours'),
            UNIQUE (tenant_id, institution_id, starts_at),
            UNIQUE (tenant_id, id)
        );
        CREATE TABLE eadmin_appointment_bookings (
            id uuid PRIMARY KEY,
            tenant_id varchar(100) NOT NULL REFERENCES tenants(id),
            slot_id uuid NOT NULL,
            citizen_id uuid NOT NULL REFERENCES users(id),
            created_at timestamptz NOT NULL DEFAULT now(),
            cancelled_at timestamptz,
            FOREIGN KEY (tenant_id, slot_id) REFERENCES eadmin_appointment_slots(tenant_id, id)
        );
        CREATE UNIQUE INDEX uq_eadmin_active_booking
            ON eadmin_appointment_bookings (tenant_id, slot_id)
            WHERE cancelled_at IS NULL;
        ALTER TABLE eadmin_tariffs ENABLE ROW LEVEL SECURITY;
        ALTER TABLE eadmin_tariffs FORCE ROW LEVEL SECURITY;
        ALTER TABLE eadmin_payment_intents ENABLE ROW LEVEL SECURITY;
        ALTER TABLE eadmin_payment_intents FORCE ROW LEVEL SECURITY;
        ALTER TABLE eadmin_appointment_slots ENABLE ROW LEVEL SECURITY;
        ALTER TABLE eadmin_appointment_slots FORCE ROW LEVEL SECURITY;
        ALTER TABLE eadmin_appointment_bookings ENABLE ROW LEVEL SECURITY;
        ALTER TABLE eadmin_appointment_bookings FORCE ROW LEVEL SECURITY;
    """)
    # No policies or runtime grants: modules remain dormant until reviewed APIs
    # and narrowly scoped policies are introduced together.


def downgrade() -> None:
    op.drop_table("eadmin_appointment_bookings")
    op.drop_table("eadmin_appointment_slots")
    op.drop_table("eadmin_payment_intents")
    op.drop_table("eadmin_tariffs")
