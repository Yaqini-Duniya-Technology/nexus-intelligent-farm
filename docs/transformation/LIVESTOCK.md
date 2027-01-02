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

Verified release, 1 January 2027: source `4947c6c43e1954790f5b832643519452646c0b3f`, Render deploy `dep-dcrr3gqvcj2c73889ipg`, live at 15:02:11 Africa/Lagos. Dedicated entry: https://nexus-ydtech-live-demo.onrender.com/demo?workspace=livestock . Existing free service retained; no paid infrastructure or genuine farmer database used.

Executed verification:

- Local livestock/API/demo targeted suite: 14 passed; full suite: 564 passed in 91.094 seconds. Guide assertions updated from 93 to 94; guide suite: 12 passed.
- Hosted full suite: 564 passed in 68.607 seconds. All nine jobs in [release workflow 53148424262](https://github.com/Yaqini-Duniya-Technology/nexus-intelligent-farm/actions/runs/53148424262) completed successfully, including Linux/Windows Python 3.13/3.14 and browser jobs.
- Hosted Chromium exercised group, animal and care creation, literal-text rendering, viewer denial, independent visitor isolation, dedicated livestock entry and populated forms at 360/390/768/1440 pixels. Existing crop/resource/inspection journeys passed.
- Python compilation, JavaScript syntax checks and whitespace checks passed. Local Chromium download failed; browser proof comes from the successful hosted run, not a local browser execution.
- Manual live browser: dedicated entry reached `/livestock`; owner farm selection loaded the fictional goat herd, identified animal and care history. A new fictional care observation saved as record #2 and appeared in retrieved history with stored totals increasing to two. Render first showed its normal free-service wake-up screen, then loaded successfully.

The registry now has 261 capabilities and Help has 94 guides. Registration correction UI, structured veterinary/production workflows, durable supervised pilot accounts and offline synchronisation remain future work. Physical Android, screen-reader testing, professional veterinary review and a full WCAG audit remain outstanding. No legal or production-security certification is implied.


## Livestock history phase

The following additive phase provides bounded animal corrections and same-farm group reassignment. Original registrations remain unchanged. See [LIVESTOCK-HISTORY.md](LIVESTOCK-HISTORY.md) for the current API, scope, verification and rollback semantics. Earlier release evidence above remains a historical snapshot.


## Livestock evidence engine — ten upgrades

The shared workbench now connects animal profiles, weights, descriptive trends, farmer-defined plans, reported completion, daily unit-specific production, summaries, quality checks, explainable signals and human evidence review/export. See [LIVESTOCK-INTELLIGENCE.md](LIVESTOCK-INTELLIGENCE.md) for exact scope, API, executed tests, deployment evidence, limitations and rollback. No trained predictive-model, diagnosis, offline-capture or genuine-pilot claim is introduced.
