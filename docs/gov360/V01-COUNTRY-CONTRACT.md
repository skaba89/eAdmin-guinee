# Gov360 Africa — country configuration contract (proposal)

Retain eAdmin Guinée as first edition. No runtime changes in this PR.

## Invariants
- Country profile resolved server-side from trusted deployment configuration, never client input.
- Separate national deployments, database credentials, storage and encryption keys by default.
- Institution and tenant isolation remains mandatory; no implicit cross-country sharing.
- Country-specific identity providers, currency, locale, official document branding, service catalog and retention rules must be approved and versioned.
- Existing Guinea documents retain exact historical version and hash. Unknown profile fails closed. No silent fallback for official documents.
- No claims of official identity verification or qualified signature without external authorization.

## Acceptance
Guinea compatibility fixtures; second synthetic country profile; unknown country rejection; cross-country negative access tests; historical document integrity; no hardcoded national branding in generic rendering. No production migration before review.
