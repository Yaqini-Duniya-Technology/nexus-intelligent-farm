# Livestock corrections and same-farm assignment history

This additive phase extends the basic livestock pilot at `/livestock`. It introduces no physical farm actions, inter-farm transfers, external services, genuine farm imports or paid infrastructure.

## Behaviour

Authorised owners/editors can correct an animal's name, breed, recorded sex or birth date. Name, breed and birth date can be cleared. Identification/species changes and group identity edits are excluded. Care notes remain immutable; later clarifications should be new notes.

Owners/editors can assign an animal to a compatible group in the same farm/source or explicitly unassign it. This is a reported assignment at submission time, not proof of physical movement. Backdating, location tracking and transfers between farms are unavailable.

Every change requires a reason. The workspace shows before/after values and the current animal revision. Original registration rows are never updated. A stale animal revision returns HTTP 409; refresh, review current information and re-enter the intended change. Exact retries use the existing stable request receipt. Concurrent distinct writes against one revision cannot both succeed.

## API and schema

Existing `POST /api/livestock` envelope is unchanged. New kinds:

- `correction`: values `animal_id`, `expected_revision`, `reason`, `changes`. Changes is a nonempty subset of `name`, `breed`, `sex`, `born_on`.
- `movement`: values `animal_id`, `expected_revision`, `reason`, `group_id` (positive integer or null for unassignment).

`GET /api/livestock` now adds paginated `history` and its total; each visible animal includes a derived `revision` and current corrected fields/group. History contains immutable before/after values, submission time and reason. Internal actor IDs are withheld.

`nexus_livestock_history` is created additively in the same authorised write transaction as the existing module schema. It has per-animal unique revisions, farm/source index and UPDATE/DELETE guards. Reads against the preceding schema work before the first authorised write creates the table. Released account migration checksums remain unchanged.

Session, CSRF, Origin, role, farm/source/reference validation, insertion, receipt and audit remain inside existing protection boundaries. Platform administration gives no implicit farm membership. The server rejects unsupported fields, invalid dates, no-op changes, species mismatch, cross-source/farm targets and stale revisions. History entries count toward existing public session quotas and have a 1,000-entry per farm/source limit. The UI renders all entered text as literal text.

## Data preservation and rollback

No genuine farmer database is changed by this development or the fictional demo. For an authorised genuine local rollout, stop writers, create and verify a SQLite backup using the existing backup tool, then retain the original database copy. Never drop the history table to roll back application code.

Pre-phase application source: `4947c6c43e1954790f5b832643519452646c0b3f`; preceding documentation head: `b65aa3930f47568961bc3bb80db1cdbf4766442a`. Old code ignores history and displays original registrations, so rolling it back hides corrections and current assignments. Preserve the database and pause livestock editing until restoring history-aware code. Public demo data is disposable and resets when the service restarts.

## Verification

Executed verification: final local suite 573 tests passed in 113.314 seconds; targeted history/public API suite 12 passed in 15.025 seconds. Hosted public-demo suite 573 passed in 86.189 seconds, followed by successful Chromium regression checks including correction, unassignment, history, literal text, read-only viewer and mobile layouts. Python compilation, Node syntax and whitespace checks passed.

Hosted evidence: [Farm workspace portability run 53178472342](https://github.com/Yaqini-Duniya-Technology/nexus-intelligent-farm/actions/runs/53178472342), candidate `01e62e5374b54742e77480a69a5ba9811aa1a488`. Local browser launch was unavailable because the installed Chromium wrapper lacked its executable; the successful hosted browser job supplies browser acceptance evidence.

Render deploy `dep-dcrupj5ckfvc73e6lde0` reached `live` at 19:14:07 Africa/Lagos on 1 January 2027, running candidate `01e62e5374b54742e77480a69a5ba9811aa1a488`. Entry: https://nexus-ydtech-live-demo.onrender.com/demo?workspace=livestock . Existing free service, start command, quotas and isolated disposable sessions retained; no paid service created.

Manual live browser verification: started a fictional owner session, selected the assigned farm, saved a breed correction from Not verified to DEMO local goat type, then unassigned the animal from group #1. The current animal advanced from revision 0 to 1 to 2; both reasoned before/after history cards appeared and the original care record remained available. The automated suite separately checks immutable originals and cross-tenant/read-only boundaries.

At release verification, Linux Python 3.13/3.14, inspection-browser, product-browser, product-foundation, authenticated-core-release and isolated-public-demo jobs passed. Windows Python 3.13/3.14 portability jobs and the separate simulation workflow were still running; no completion claim is made for them. This release is verified on the Linux public-demo runtime. An unauthenticated HTTPS health request returned HTTP 200 with release nexus-public-demo-livestock-history-v1. A Render app-error query covering the verified deployment window returned no error entries; this is a bounded log observation, not a security certification. New tests cover before/after projections, immutable originals, audit rollback, stale/concurrent revisions, retry/revocation, same-farm reassignment/unassignment, cross-source/farm/species denials, legacy-schema compatibility and backup recovery. The public adapter test covers stored corrections, 409 conflicts, viewer denial and independent visitors. The browser journey adds real corrections and unassignment, literal text rendering and populated responsive layouts.

The Help guide is expanded without duplicating it. The central registry has 262 capabilities; group reassignments and bounded animal corrections are pilot capabilities. Offline synchronisation, durable supervised accounts, detailed veterinary/production workflows, physical-device/screen-reader acceptance and full WCAG certification remain outstanding.


## Livestock evidence engine — ten upgrades

The shared workbench now connects animal profiles, weights, descriptive trends, farmer-defined plans, reported completion, daily unit-specific production, summaries, quality checks, explainable signals and human evidence review/export. See [LIVESTOCK-INTELLIGENCE.md](LIVESTOCK-INTELLIGENCE.md) for exact scope, API, executed tests, deployment evidence, limitations and rollback. No trained predictive-model, diagnosis, offline-capture or genuine-pilot claim is introduced.
