# Ten livestock evidence and intelligence upgrades

This phase adds a working farm-state evidence engine and protected workbench at `/livestock-intelligence`. Public entry: `/demo?workspace=intelligence`. It builds on existing registrations, corrections, farm permissions and isolated demo sessions. No framework rewrite, external model, paid service or genuine farmer data import is introduced.

## Implemented scope

| Upgrade | Working behaviour | Boundary |
| --- | --- | --- |
| 1. Searchable animal profiles | Search stored identifiers/names and retrieve current identity plus a paginated evidence timeline | One authorised farm/source; group care is not attributed automatically to each animal |
| 2. Weight records | Dated kilograms, scale/estimate method and optional conditions note | Human-reported, not live telemetry; finite positive bounds; immutable evidence |
| 3. Measured trends | Endpoint average, formula, time span, sample count, reference IDs, latest twenty scale points and accessible table | Needs two scale readings spanning at least a day; estimates excluded; no prediction or species/age benchmark |
| 4. Farmer-defined care plans | Individual-animal title, UTC due date and optional note | No prescribed medical schedule, automatic notification or physical action |
| 5. Reported care completion | One appended completion per plan with explanation | Same animal/farm/source; concurrency and retry guards; completion is not independently verified |
| 6. Daily production | Milk litres, whole egg counts or liveweight-output kg, dated per animal/product | One daily total; explicit unit/species checks; no inventory or sale; animal weight is a separate record |
| 7. Herd/flock evidence overview | Stored species/group identities, current member assignments, open/overdue plans and separate product totals | Counts are registrations/assignments, not physical stock certification; all saved production dates, no productivity benchmark |
| 8. Data quality | Missing optional breed/birth/sex/scale evidence and weight-before-birth contradiction | Missing information does not imply poor health; recorded breed/context is not independently verified |
| 9. Explainable signals | Versioned overdue/today, missing-scale and recorded-weight-decrease rules with record references | Cause remains unknown; no validated predictive model, diagnosis or assurance from absence of a signal |
| 10. Human review and evidence packs | Save current profile/rule version/references with human outcome; reject stale snapshots; download all selected-animal timeline pages and saved review snapshots | Private JSON, not signed certification; no automatic sharing, signal suppression or retraining |

## Technical foundation

`livestock_intelligence.py` holds typed evidence validation and a deterministic, versioned descriptive engine: `livestock-evidence-rules-v1`. The logical loop is record → derive current state → explain → human review → preserve evidence. It creates a foundation for future validated models and authorised device integrations. It is not itself proof of deep-tech market readiness, clinical validity, model accuracy or commercial traction.

The measured endpoint average is `(last scale kg − first scale kg) / elapsed days`. It uses event time after timezone normalisation, not insertion order. Duplicate weight instants are rejected. Less than one day of evidence yields insufficient_evidence. Estimated weights are retained as records and excluded from the calculation. The chart/table shows the latest twenty scale points; the calculation uses all stored scale readings. No optimal growth threshold is invented.

Daily product totals remain separated by product/unit. Milk is accepted for cattle/goats/sheep; eggs only for poultry and whole counts; liveweight output is a reported production quantity for supported species, separate from an individual weight reading. Identity/species checks do not independently verify actual production. Positive quantity caps are input/resource limits, not agronomic thresholds.

Signals are plain rules. Care dates are UTC calendar dates; observation timestamps are entered locally and converted to UTC. No SMS, email, WhatsApp, sensor command, veterinary action or financial transaction runs. Current UTC date affects care signals; a snapshot includes its evaluation date. Historical as-of reconstruction is not exposed or claimed.

## API and additive storage

- `GET /api/livestock-intelligence?farm_id=1&source=actual&animal_id=1&offset=0` uses the same authenticated service and farm transaction as the basic module. It returns assigned farms/CSRF/read-write permission, the existing bounded record lists and an intelligence object.
- The intelligence object includes engine version, generation time/date, farm summary, a bounded directory of registered identities, selected profile, entries, timeline and pagination counts. Actor account IDs are stripped. No profile is inferred until an animal is selected.
- `snapshots=true` explicitly includes full stored review snapshots for evidence export; the default response omits those payloads to reduce bandwidth. Unsupported filters, duplicate query keys and invalid IDs/modes are rejected.
- Existing `POST /api/livestock` adds kinds `weight`, `care_plan`, `care_complete`, `production`, `intelligence_review` with the same exact envelope, stable request IDs, session/farm/CSRF/Origin checks, audit transaction and retry semantics.
- Weight values: `animal_id, kg, method, observed_at, note`.
- Plan values: `animal_id, title, due_on, note`.
- Completion values: `animal_id, plan_id, note`.
- Production values: `animal_id, product, quantity, unit, observed_on, note`.
- Review values: `animal_id, decision, snapshot_id, note`. Decisions are acknowledged/follow_up/disagreed. The server recomputes the current snapshot, rejects stale evidence and stores the actual server-derived profile, not a client-authored result.

New table `nexus_livestock_entries` stores immutable typed JSON plus farm/source, animal, event/submission times, optional plan reference and internal reporter. It has a scoped index, unique one-completion-per-plan index and UPDATE/DELETE rejection triggers. It is created inside the first authorised write transaction; existing account migration checksums and original tables/rows are unchanged. An existing pre-upgrade livestock database can be read without the new table. The module supports at most 1,000 intelligence entries per farm/source, in addition to existing record caps. Public sessions retain their shared 120-record, 4 MiB and rate/lifetime limits; the new entries count toward those quotas.

Human review snapshots contain the current corrected animal identity, rule version, evaluation date, trend inputs/references, quality gaps, signals and evidence IDs. A stable SHA-256 digest checks snapshot identity; it is not a digital signature or independent certification. Reviews do not enter the underlying evidence fingerprint, avoiding recursive snapshots. A review draft keeps the fingerprint from when the user began entering it; another saved measurement cannot silently bind that draft to new evidence.

## UI, accessibility and exports

The shared farm navigation links both Livestock records and Livestock intelligence. The new workbench uses the existing design tokens and distinct original artwork is retained. Collapsible recording forms keep the overview readable. The chart has a descriptive accessible name and a tabular alternative. All user text uses textContent, not HTML. Loading, empty, read-only, failure and unsaved-draft states are explicit.

Exports are initiated deliberately in the browser for a selected animal. They contain the selected current profile, all timeline/entry pages and stored review snapshots. They exclude session tokens, CSRF and actor IDs. Pagination is bounded; fingerprint and counts are checked on each page so changed evidence aborts an inconsistent pack. Generated JSON is not automatically sent anywhere. Public demo packs identify their fictional context; genuine local users must keep exports private and choose recipients deliberately.

No offline persistence or synchronisation is added. Unsaved drafts remain in tab memory; manual retries use stable receipts. Normal reads omit repeated full snapshots. Physical Android, full screen-reader/WCAG acceptance and constrained-network field trials remain separate acceptance work.

## Demo, rollout and rollback

Each temporary visitor database now contains three fictional scale weights, one estimate, a farmer-defined overdue water-check plan and a fictional daily milk total for the existing demonstration goat. This illustrates uncertainty, recorded differences and units without asserting any genuine animal condition. Reviewer sessions use the same fixtures with read-only enforcement and no cross-visitor records.

Before an approved genuine local rollout, stop writers, make and verify a SQLite backup using the existing backup workflow and retain the original copy. No genuine database was opened in this development. No destructive migration is required.

Pre-phase source: `01e62e5374b54742e77480a69a5ba9811aa1a488`; associated documentation/branch head `61645f0d40d56b7aeb2dca2919da0e9ad1180e50`. Application rollback preserves the new table and all evidence; old code ignores it. Do not drop the table. Pause intelligence writes until history-aware code is restored. Public demo sessions are disposable and reset on a service deploy/restart. Production/persistent pilot deployment and paid infrastructure are not enabled by this release.

## Verification and limits

Baseline before implementation: 573 tests passed. Final release results and identifiers are recorded after execution below. The expanded browser journey saves weights/plans/completion/production/review, checks calculations/literal text/viewer isolation/mobile layouts and reads a downloaded evidence pack. Service tests cover formulas, uncertainty, concurrency, retry, source/farm/animal boundaries, malformed values/dates/units, immutable history, stale snapshots, backup and audit rollback; adapter tests cover local and public request boundaries and quota tracking.

New evidence cannot yet be edited/voided. Enter full daily totals carefully; report an incorrect record through a clearly labelled care clarification and human disagreement, but note that it remains in the descriptive calculation. Reviewed evidence correction/voiding is a priority before broader pilot use. Group plans, population-level production rates, disease inference, model training, sensor feeds, financial workflows, durable self-service accounts and offline capture are outside this scope. Future predictive claims require representative consented data, held-out evaluation, calibration/uncertainty testing, professional review and monitoring. Existing simulation/research modules remain separate from real-farm inference.


## Executed release evidence

- Baseline: 573 tests passed before implementation.
- New targeted service/HTTP checks: 19 passed in 28.344 seconds. Existing livestock regression subset: 23 passed. Help suite: 12 passed.
- Local complete suite: 592 passed in 148.301 seconds. Python compilation, Node syntax and whitespace checks passed.
- Final candidate `85998b1e4ae32e521e1f25b04835e90f0185a87b`: all nine jobs in [Farm workspace portability run 53183273571](https://github.com/Yaqini-Duniya-Technology/nexus-intelligent-farm/actions/runs/53183273571) completed successfully, including Linux/Windows Python 3.13/3.14, product and inspection browser jobs, account release and isolated public demo.
- Hosted public-demo full suite: 592 passed in 117.398 seconds, followed by the expanded Chromium journey. It saved weights, a care plan, reported completion, daily production and a human review; verified a 2 kg/day descriptive calculation, literal text, viewer/visitor isolation and 360/390/768/1440 pixel layouts; downloaded and parsed a selected-animal evidence pack without session/CSRF/actor IDs.
- Local browser download was unavailable; browser acceptance above comes from executed hosted Chromium tests, not a local browser claim.

The registry contains 270 capabilities with individual readiness labels, and Help contains 95 guides. This does not mean every registered capability is operational.


## Public release — 2 January 2027

Render deploy `dep-dcs8rpivcj2c739boa3g` reached `live` at 06:41:26 Africa/Lagos, running verified source `85998b1e4ae32e521e1f25b04835e90f0185a87b`. Dedicated entry: https://nexus-ydtech-live-demo.onrender.com/demo?workspace=intelligence . Protected workspace: `/livestock-intelligence`; contextual guide: `/help?topic=livestock-intelligence`.

Manual live browser verification launched a fictional farmer session through the dedicated entry, selected the assigned farm and goat, and retrieved its three scale readings, excluded estimate, endpoint trend, data-quality gap and evidence-linked attention signals. A reported completion saved as entry #7; the open/overdue counts fell from one to zero and the overdue signal cleared while the original plan remained in history. A follow-up review then saved as entry #8 with its snapshot identifier and appeared in the retrieved timeline. These records are fictional and temporary.

The separate NEXUS Python workflow 53183273640 also completed successfully. All nine portability/release jobs passed; there are no pending Windows checks in this recorded release evidence. The existing free service, one-worker architecture, temporary-session boundaries and resource limits were retained. No paid infrastructure or genuine farmer database was introduced or modified.

Unauthenticated HTTPS `/healthz` returned HTTP 200 with release `nexus-public-demo-livestock-intelligence-v1`. A bounded Render application-error query from deployment through live verification returned no error entries; this is not a security certification.


## Detailed Help examples

The shared livestock intelligence guide now contains ten separate expandable worked examples, one per upgrade. Each includes a fictional scenario, required/optional information, practical steps, expected result, common mistake, troubleshooting, FAQ and privacy notes. Examples include the 28-to-30 kg over ten days calculation (0.2 kg/day, estimates excluded), a combined 3.5-litre daily milk total, care completion, UTC date rules, missing-data interpretation and versioned review/export. Help remains read-only and does not prefill forms. New rendering escapes example content.
