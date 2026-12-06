# Gov360 Africa — V00 qualification

Baseline: c7e5853bc3f35ded069ea5cc874be71f2db55a16 (2026-12-06 inspection).

Observed: 10 successful and 2 failed workflows on baseline. Failed runs 32072118445 and 32072117845 returned no jobs; root cause unconfirmed. Main branch reported protected=false; verify rulesets before changing settings.

## Mandatory acceptance
- Reproduce CI and image gate on exact SHA; archive logs and exit codes.
- Remove masking of mandatory lint, type, E2E, RBAC, tenant and security checks only after fixing failures. Never lower coverage threshold.
- Use one isolated PostgreSQL/Redis/MinIO stack; apply full migrations; assert HTTP readiness before real Playwright tests.
- Verify deny-by-default cross-institution access using non-owner PostgreSQL runtime principal.
- Run backup/restore in disposable environment, record RPO/RTO and integrity.
- Require fresh checks, independent review and no deployment without explicit approval.
- Security findings require documented remediation or formal exception with expiry.

Status: NO-GO production; no new tests executed by this documentation change.
