# NEXUS transformation baseline — 30 December 2026

## Scope and source authority

This is a source audit and local verification checkpoint, not a completed production-security assessment. No genuine farm database, Windows process, customer record or production secret was accessed. The Windows directory named in the brief is on a different computer and is not mounted here.

GitHub default `master` at `9f834a0` contains the original local operations system and an isolated illustrative public showcase. Eleven remote branches were enumerated. The protected development line ends at `cdc19ea` (`upgrade/protected-crop-seasons`) and contains 12 commits absent from master, including account migrations, session controls, protected inspections and seasons. These were merged without conflicts into `transform/unified-pilot-2026-12-30`. The original branches remain intact. Reverting the merge restores the previous source; no existing database was changed.

Thirty-one historical ZIPs were inspected without executing their installers. Member counts, hashes and file comparisons are recorded in `historical-packages.json`. Earlier operations, evidence, guided, resources, linked-operations, produce-market, storage and account packages contain implementations superseded by this protected branch. They must not be installed over it wholesale.

**A later local implementation exists outside GitHub.** `nexus-adviser-source.zip` identifies `nexus-local-pilot-v1.1.0`, with workspace shell, overview, protected evidence/adviser work and references to `pilot_produce`, `pilot_market` and `pilot_voice`. Those three dependencies are absent from all inspected packages and GitHub. The adviser v1.1.0 patch modifies three files in that export; it is not a standalone application. The pre-pilot session kit is a facilitator tool, not a complete platform. `NEXUS-LOCAL-PILOT-KIT.zip` was not found by title search. This later source cannot safely replace the working branch until its complete dependency tree and tests are supplied. The requested current source-only Windows export remains the authority needed to resolve this gap.

## Actual architecture

Python standard-library local HTTP servers with SQLite and HTML/CSS/JavaScript. Core relationship: farms → fields → observations → tasks → actions/follow-ups. Additional modules maintain evidence, inspection correction chains, seasons, resources, produce lots and market records. A separate Kaggriculture research engine implements decision scoring, planning, execution and historical memory. It does not constitute field-validated agricultural intelligence.

The legacy Operations server exposes the richest modules but is single-user. Its global-state reads are not farm-scoped authorisation. The protected server explicitly allowlists accounts, farm/field records, observations/tasks, inspections and crop seasons. Unknown legacy endpoints are denied. This separation is intentional and must remain until each remaining service has farm-scoped reads, writes, downloads and tests.

Released migrations 1–3 add accounts/memberships, sessions/login attempts/notes and administration/recovery/audit events. Checksummed migration text must remain immutable. Many older module tables are initialized lazily outside that ledger; consolidating those schemas is a future migration project. SQLite is suitable for the local bounded pilot; cloud multi-user persistence and concurrency require a separate capacity and deployment decision. No PostgreSQL migration is justified before source reconciliation.

## Verification baseline

Executed here with Python standard-library unittest:

| Source | Result |
| --- | --- |
| Original master `9f834a0` | 425 tests passed |
| Master plus protected branch `cdc19ea` | 510 tests passed |

The first `pytest` attempt could not run because pytest is absent. Simulation dependencies are not installed; the historical 324-test/720-step research results are historical reports, not rerun results. Browser, Windows, device, full accessibility and public-demo isolation testing are separate gates. No passing claim extends to the incomplete v1.1.0 export.

## Feature and integration findings

`feature-inventory.csv` provides the requested 13 fields per capability. `feature_registry.json` is the machine-readable product directory. A working legacy module is classified Requires Integration, rather than available to a multi-user cloud visitor. Available — Pilot describes only the verified local protected scope. Product status and integration readiness are separate fields so a security restriction is not hidden by a marketing status.

The late adviser export is evidence of development, not evidence of a usable integration. Livestock's intelligence package is empty; no operational animal-record backend was found. Cooperative tenant administration, live marketplace, financial referrals, sensors, messaging, external weather, OAuth, email verification, self-registration and MFA must not be advertised as configured. Voice modules contain review/import pipelines rather than a universally configured speech service.

## UI/UX assessment and direction

Legacy modules have inconsistent navigation, page styling and entry points. The protected account page is a narrow engineering interface; it does not meet the requested onboarding and premium design. The current public URL returned a 20,062-byte HTML showcase with fictional tabular views and explicit disclaimers; it has no stored-record API. The UI must preserve that honesty while connecting to verified workflows.

Use a warm cream canvas, forest-green navigation, emerald actions, restrained harvest accents, readable system fonts, generous touch targets and short contextual explanations. Establish reusable CSS variables and shared page rendering. Keep images first-party, optimized and explicitly illustrative; avoid fonts or trackers fetched from third parties. Use a focused workspace, a separate feature directory and a roadmap rather than dozens of inactive controls.

## Security assessment

Existing strengths: PBKDF2-SHA256 (600,000 iterations); hashed session tokens; server-side memberships checked per operation; idle and absolute session limits; revocation; session CSRF tokens; strict Origin checks; bounded request parsing; parameterized SQL in protected services; append-only security events; checksummed access migrations; explicit backup/recovery tooling; protected inspection retry receipts and chronology/correction checks.

Public-release blockers: the local server intentionally accepts loopback Host and HTTP Origin only; cookies lack Secure because this is loopback HTTP; standard-library development HTTP servers are not an internet gateway; login throttling is per username and does not bound distributed password spraying; no cloud proxy/host trust configuration; no externally verified tenancy coverage for legacy modules; no public demo session quotas/reset isolation; no configured verified email/account recovery provider; no tested abuse controls for external uploads. Do not relax local checks to deploy it.

Further review: dependency/advisory scan, backup restore under the target environment, encrypted storage and retention, admin MFA, file policy/quarantine, pagination, request concurrency and account deletion with retained audit evidence. No secret-value audit is claimed merely from checking filenames. No critical cloud risk should be considered resolved by cosmetic UI changes.

Privacy work must cover lawful basis and clear notices, data minimisation, rights handling, retention/deletion, processor agreements, breach handling and any cross-border hosting. Obtain qualified review against the Nigeria Data Protection Act and current NDPC requirements. The NDPC site could not be retrieved during this checkpoint; legal compliance is not asserted.

## Prioritised implementation and release gates

1. Preserve Git and package provenance; reconcile the current Windows source and the incomplete v1.1.0 dependencies. Do not migrate genuine data during discovery.
2. Add a shared design system, honest central feature registry, searchable directory, roadmap, Help and evaluator pages on an additive local gateway. Preserve protected route services.
3. Complete protected resources, evidence/adviser, produce/market and export integrations using the authoritative source. Every ID and file download must be joined to farm ownership under the existing permission transaction. Require owner/editor/viewer/adviser and cross-farm regression coverage.
4. Add minimal, verified onboarding and crop/livestock/mixed preferences through an additive, backed-up migration. Do not enable animal or cooperative operations without their data model and permissions.
5. Implement one idempotent offline observation queue with user/farm separation, explicit storage consent, logout cleanup and revocation checks at synchronization. Test lost responses and conflicts before expanding.
6. Design an isolated public demo service with ephemeral session tenants and quotas. Keep genuine supervised-pilot accounts and storage separate. Use a production HTTP stack/gateway and tested HTTPS/Origin/cookie policy; retain loopback restrictions in the local application.
7. Deploy a new staging service only after reviewing the existing Render configuration, source branch, costs and rollback. Test unauthenticated access and separate test sessions, then obtain approval for consequential public cutover.

## Deployment strategy and blockers

Prefer retaining the current showcase until staging is verified. A new demo may use disposable SQLite per isolated session if bounded and tested; a durable genuine multi-user pilot needs explicit persistent storage, backups and concurrency sizing. Evaluate PostgreSQL at that gate, not as an unapproved rewrite. Build/run/health configuration must be tied to the authoritative release.

Render discovery found workspace `Nexus`; no workspace was selected in the connector. Confirmation was requested before inspecting its resources, as required by that connector. No cloud resource, paid service, deployment or existing public URL was changed. The public showcase fetch verifies only the current page response, not the future demo. Source access to the latest local release and confirmed cloud scope remain dependencies. A public release is blocked until those are resolved and the security/isolated-demo tests pass.

## Confirmed Render inspection

After the user confirmed the Nexus workspace, read-only connector inspection found:

| Service | Configuration | Consequence |
| --- | --- | --- |
| `nexus-ydtech-showcase` | Free Node web service, Singapore, `demo/public-incubator-showcase`, `node demo/server.js`, auto-deploy on commits | Preserve its branch; do not push transformation work to it |
| `nexus-ydtech-demo` | Static site publishing `demo` from the same branch, auto-deploy on commits | A second showcase surface, not a durable authenticated farm application |

The showcase's latest listed deployment was live at commit `1e5018a`. Neither service has been reconfigured or redeployed by this work. No health-check path is configured on the web showcase. The service's free plan is verified, but no broader account billing estimate is asserted. A transformation branch push alone will not update either service because both track the existing showcase branch.

## Continuation: protected core resource integration

A fresh source/branch and saved-file check found no newer authoritative v1.1.0 dependencies. Independent integration proceeded using the verified existing resource ledger: twelve core workflows now have a protected gateway, SQL-scoped reads, transactional writes, reference permissions, retry protection, correction history and source separation. The feature registry marks these specific workflows Available — Pilot, with browser acceptance explicitly pending. This supersedes their earlier Requires Integration classification; it does not enable every legacy resource/logistics/market workflow. See PROTECTED-RESOURCES.md for scope and data preservation evidence.
