"""Allow only tenant-scoped national administrators to read tariffs."""

from alembic import op

revision = "eadmin_finance_read_scope"
down_revision = "eadmin_appointment_integrity"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("""
        CREATE POLICY eadmin_tariffs_governed_read ON eadmin_tariffs
            FOR SELECT USING (
                tenant_id = NULLIF(current_setting('app.current_tenant_id', true), '')
                AND current_setting('app.current_role', true) IN ('MINISTRE', 'SUPER_ADMIN')
                AND EXISTS (
                    SELECT 1 FROM administrative_services s
                    WHERE s.tenant_id = eadmin_tariffs.tenant_id
                    AND s.service_id = eadmin_tariffs.service_id
                    AND s.version = eadmin_tariffs.catalog_version
                    AND s.policy_status = 'approved' AND s.is_active
                    AND length(trim(s.source_reference)) > 0
                    AND s.effective_from <= now()
                    AND (s.effective_to IS NULL OR s.effective_to > now())
                )
                AND effective_from <= now()
                AND (effective_to IS NULL OR effective_to > now())
            );
    """)


def downgrade() -> None:
    op.execute("DROP POLICY eadmin_tariffs_governed_read ON eadmin_tariffs")
