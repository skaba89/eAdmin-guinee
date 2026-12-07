"""Mandatory proof against the isolated migrated PostgreSQL CI database."""

import os

import psycopg2
from psycopg2 import sql

TABLES = (
    "eadmin_tariffs", "eadmin_payment_intents",
    "eadmin_appointment_slots", "eadmin_appointment_bookings",
)


def main():
    if os.environ.get("ENVIRONMENT") != "test":
        raise RuntimeError("Only isolated test environment is permitted")
    url = os.environ["DATABASE_URL"].replace("postgresql+asyncpg://", "postgresql://")
    with psycopg2.connect(url) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT current_database()")
            if cur.fetchone()[0] != "eadmin_migrations":
                raise RuntimeError("Unexpected test database")
            cur.execute("CREATE ROLE eadmin_module_proof NOSUPERUSER NOBYPASSRLS NOLOGIN")
            cur.execute("GRANT USAGE ON SCHEMA public TO eadmin_module_proof")
            cur.execute("GRANT SELECT ON administrative_services TO eadmin_module_proof")
            for table in TABLES:
                cur.execute(
                    "SELECT relrowsecurity, relforcerowsecurity FROM pg_class WHERE oid = %s::regclass",
                    (table,),
                )
                assert cur.fetchone() == (True, True), table
                cur.execute(
                    sql.SQL("GRANT SELECT, INSERT ON {} TO eadmin_module_proof").format(
                        sql.Identifier(table)
                    )
                )
            cur.execute("""
                INSERT INTO tenants (
                    id, name, is_active, max_users, max_documents, max_storage_mb,
                    primary_color, secondary_color, accent_color
                ) VALUES ('module-proof', 'CI proof', true, 10, 10, 10,
                    '#CE1126', '#FCD116', '#009460')
            """)
            cur.execute("""
                INSERT INTO administrative_services (
                    id, tenant_id, service_id, version, category_id, category_name,
                    name, description, fee_label, expected_processing_label,
                    sla_business_days, required_documents, routing_terms,
                    policy_status, source_reference, document_template_status, is_active
                ) VALUES ('10000000-0000-0000-0000-000000000001', 'module-proof',
                    'proof', 1, 'proof', 'Proof', 'Proof', '', 'test', '',
                    1, '[]', '[]', 'approved', 'CI institutional reference', 'not_configured', true)
            """)
            cur.execute("""
                INSERT INTO eadmin_tariffs
                    (id, tenant_id, service_id, catalog_version, amount_gnf, source_reference, effective_from)
                VALUES ('10000000-0000-0000-0000-000000000002', 'module-proof',
                    'proof', 1, 100, 'CI proof', now())
            """)
            cur.execute("SET LOCAL ROLE eadmin_module_proof")
            cur.execute("SELECT set_config('app.current_tenant_id', 'module-proof', true)")
            cur.execute("SELECT set_config('app.current_role', 'CITOYEN', true)")
            for table in TABLES:
                cur.execute(sql.SQL("SELECT count(*) FROM {}").format(sql.Identifier(table)))
                assert cur.fetchone()[0] == 0, table
            cur.execute("SELECT set_config('app.current_role', 'MINISTRE', true)")
            cur.execute("SELECT amount_gnf FROM eadmin_tariffs")
            assert cur.fetchall() == [(100,)], "Authorized own-tenant tariff must be visible"
            cur.execute("SELECT set_config('app.current_tenant_id', 'other-tenant', true)")
            cur.execute("SELECT count(*) FROM eadmin_tariffs")
            assert cur.fetchone()[0] == 0, "Cross-tenant tariff must stay hidden"
            cur.execute("SELECT set_config('app.current_tenant_id', 'module-proof', true)")
            cur.execute("SELECT set_config('app.current_role', 'CITOYEN', true)")
            cur.execute("SAVEPOINT denied_write")
            try:
                cur.execute("""
                    INSERT INTO eadmin_tariffs
                        (id, tenant_id, service_id, catalog_version, amount_gnf, source_reference, effective_from)
                    VALUES ('10000000-0000-0000-0000-000000000003', 'module-proof',
                        'proof', 1, 100, 'CI proof', now())
                """)
            except psycopg2.errors.InsufficientPrivilege:
                cur.execute("ROLLBACK TO SAVEPOINT denied_write")
            else:
                raise RuntimeError("Dormant table accepted runtime insertion")
        conn.rollback()
    print("PASS: FORCE RLS; citizen denied; minister own-tenant read; cross-tenant denied; runtime write denied")


if __name__ == "__main__":
    main()
