"""Dormant durable event claim ledger for future authenticated partners."""

from alembic import op

revision = "eadmin_connect_replay_store"
down_revision = "eadmin_finance_read_scope"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("""
        CREATE TABLE eadmin_connect_event_claims (
            tenant_id varchar(100) NOT NULL REFERENCES tenants(id),
            partner_id varchar(100) NOT NULL CHECK (length(trim(partner_id)) > 0),
            event_id uuid NOT NULL,
            occurred_at timestamptz NOT NULL,
            claimed_at timestamptz NOT NULL DEFAULT now(),
            PRIMARY KEY (tenant_id, partner_id, event_id)
        );
        ALTER TABLE eadmin_connect_event_claims ENABLE ROW LEVEL SECURITY;
        ALTER TABLE eadmin_connect_event_claims FORCE ROW LEVEL SECURITY;
    """)
    # No runtime policies until partner authentication and grants are qualified.


def downgrade() -> None:
    op.drop_table("eadmin_connect_event_claims")
