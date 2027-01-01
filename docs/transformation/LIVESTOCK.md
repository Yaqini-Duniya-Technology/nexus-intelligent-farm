# Livestock records — bounded pilot foundation

## Functional scope

`/livestock` is a shared authenticated workspace for basic animal registration, species, optional breed/name/birth date, recorded sex and identification; optional herd/flock/batch membership; and dated care observations. `/demo?workspace=livestock` prepares a fictional goat scenario in the existing per-visitor disposable demo. It does not create a real pilot account or persist genuine farmer data.

Supported basic identity categories are cattle, goats, sheep, poultry, pigs, rabbits and fish. A fish batch or poultry flock identity does not enable aquaculture or egg-production management. There is no physical headcount inferred from group records. Care categories organise reported notes; they do not implement structured vaccination, treatment, feeding, breeding or production workflows. No diagnosis, treatment advice, external notifications, uploads, financial transactions or equipment/animal actions execute.

## Data and rollout

The additive module schema is defined in `protected_livestock.initialize`: `nexus_livestock_groups`, `nexus_livestock_animals`, `nexus_livestock_care` and `nexus_livestock_receipts`, with append-only triggers. It follows the existing resource-module convention: tables are created inside the first authorised write transaction, after session/CSRF/membership verification, and roll back if validation or audit fails. Released access migrations 1–3 remain immutable; no destructive migration or PostgreSQL change is introduced.

No genuine farm database was opened or upgraded during development. Before enabling this module against genuine local data, stop writers, run the existing SQLite backup command, verify integrity and retain a source copy. The new-table creation is additive; original crop/resource/account records remain intact. A tested SQLite backup copy preserves livestock rows and audit relationships. Registration editing/deletion is deliberately unavailable in this release. Later care clarifications remain new records; they do not rewrite animal identity. A reviewed correction workflow is a follow-up requirement before wider pilot use.

Rollback source: `3a0edd4febaf6d928a1c8037bc6376c8dee8dc33` (preceding artwork release; associated documentation head `aab36fd249580f7deb60fd1ab1377785e0bc0acc`). Old application code ignores the new module tables; it must not delete them. Public demo sessions are disposable and reset on service restart. Genuine pilot infrastructure remains separate and has not been enabled.

## API

- `GET /api/livestock`: returns assigned farms, current CSRF, supported identity/note categories and empty record arrays before a farm is selected.
- `GET /api/livestock?farm_id=1&source=actual&offset=0`: returns farm-scoped groups, animals and care records, stored totals and pagination. Sources are `actual` and `test`, separately scoped. Page size is 100 of each type; offsets are bounded integers. Actor account IDs stay server-side.
- `POST /api/livestock`: exact keys `farm_id`, `source`, `kind`, `request_id`, `values`. `kind` is `group`, `animal` or `care`. A stable 16–64 character save ID gives idempotent manual retries; changed content with the same ID returns 409. No automatic write replay occurs.
- Group values: `name`, `species`, `group_type`. Poultry uses flock, fish uses batch, other categories use herd.
- Animal values: `identifier`, `name`, `species`, `breed`, `sex`, `born_on`, `group_id`. Optional birth date and group use null; optional name/breed use empty strings. Identification is unique within farm/source, case-insensitive for ASCII.
- Care values: `target_kind` (`animal`/`group`), `target_id`, `category`, `observed_at`, `note`. Time is timezone-aware ISO 8601 or null for submission time. Future or naive timestamps are rejected. Birth dates cannot be in the future.
- Writes require matching Origin and `X-Nexus-CSRF`. Public HTTPS cookies/host checks and local loopback-only gateway rules remain in place. Unknown fields/filters and duplicate query parameters are rejected. Error statuses include 400 invalid input, 401 expired/missing session, 403 permission/reference denial, 409 retry/duplicate identity conflict and 429 public-demo quota.

## Security and limits

Every read/write checks the authenticated farm membership. Owner/editor can create; viewer can read. Platform administration does not imply farm access. Group references and care targets are checked in SQL against the same farm and source; group/animal species must match. Permissions, insertion, retry receipt and audit event share one write transaction. Revocation/disabled-account/expiry checks apply to retries too. Prepared SQL binds all record values; UI uses textContent. No private note or credential is written to logs.

Pilot limits: at most 1,000 records of each type per farm/source, 100 of each per page, optional selectors drawn from the current page. Public sessions also retain the shared 120-record, 4 MiB, rate, capacity and lifetime limits; livestock rows and retry receipts count toward those quotas. Drafts and retry identifiers exist only in tab memory. There is no offline saving, service worker, background sync or persistent draft storage.

## Help and verification

A contextual Help panel and `/help?topic=livestock-care-observations` explain required/optional fields, examples, permissions, retries, history, privacy and veterinary escalation. Only basic registration/group/species capabilities and care observations become Available — Pilot in the central registry; advanced livestock capabilities remain Upcoming.

New tests cover real persistence, owner/editor/viewer permissions, cross-farm and source isolation, reference/species checks, malformed dates/fields, revoked/disabled/expired accounts, platform-admin boundaries, concurrent retries, append-only history, audit rollback, pagination, backup preservation and public-demo isolation/quotas. The browser journey creates a group, animal and care note, checks literal markup rendering, denies a viewer write and confirms visitor separation. Existing crop, inspection, resource and four-viewport journeys remain release gates.

Verification results will be appended after the executed release checks. Physical Android, screen-reader testing, professional veterinary review and a full WCAG audit remain outstanding. No legal or production-security certification is implied.
