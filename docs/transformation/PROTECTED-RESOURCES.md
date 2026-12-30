# Protected farm resources — continuation checkpoint

Release: `nexus-protected-resources-v1`. This extends the verified transformation foundation; it does not replace the incomplete later local v1.1.0 package or enable internet hosting.

## Twelve integrated workflows

Supply catalogue, supply movements, reservations, equipment register, maintenance plans, labour activity, budget plans, budget cost lines, permission-based farm contacts, visits/consultations, operational risks and field milestones.

Open `/protected-resources` through the local product gateway. The dashboard and preserved protected pages link to it. The central capability registry launches these twelve workflows and states their local-pilot and browser-verification limits. The original single-user resource modules remain intact.

## Permission and data boundary

`protected_resources.read` opens one transaction, verifies the session and farm membership, and joins resource entries to the selected farm in SQL. It never reads every farm's ledger then filters a response. Owned corrupt records are rejected; corrupt unrelated-farm records are not loaded. Viewer reads only. Owners/editors write within the assigned farm. Being a platform administrator does not grant farm access.

Writes require strict local Host/Origin handling and session CSRF. Account, membership, field, root and reference checks, resource mutation and append-only security event share the existing SQLite transaction. The reporter is the signed-in username, not caller-supplied role text. Supply/equipment/budget/contact references must match the same field and actual/test source. Unknown workflows and unexpected value fields are rejected. No unscoped legacy handler is called.

The existing append-only `resource_entries` schema and validator are reused. New optional `farm_id` arguments scope `farm_resources.load` and `save`; default legacy behaviour remains unchanged for its existing launcher. No released migration is edited, no genuine database is opened, and no original record is replaced. First authorised save initializes the existing ledger schema in that same transaction if absent; failed saves roll that initialization back.

## Recording and corrections

1. Select the assigned farm, field and Actual or Test view.
2. Add a supply catalogue item before recording opening stock as a receipt. Catalogue creation alone adds no stock.
3. Add movements/reservations against a same-field/source supply, equipment maintenance against an equipment record, budget lines against a budget or visits against a contact.
4. To correct, select the current record, enter a reason and save. The root ID stays fixed, the old payload remains and stale base versions are rejected with HTTP 409.
5. If a save response is uncertain, inspect stored records before retrying. An identical submission by the same account reuses its stored entry without a duplicate audit event. Concurrent identical requests insert once.

Recorded available stock is balance minus active reservations. Reservation completion does not issue stock. Receipt/issue quantities, negative-stock guards, linked-unit freezing, consent requirements for contact details and actual-completion-time checks reuse the original service rules. Labour and budgets remain reported work and plans, not payments or actual cash expenses.

Current/history lists show up to 100 versions per page with explicit totals. Test records never enter Actual balances. References and balances cover the selected permitted field/source, not merely the current page. Large farm ledgers still require capacity measurement; pagination does not make all calculations constant-time.

## UI and Help

The shared design provides explicit empty states, source labels, read-only viewer behaviour, field-level forms, correction controls, previous/next pages and contextual instructions. All user-entered values are rendered with textContent. Decimal values remain strings until validated by the Decimal-based backend; unknown optional values remain null. Unchanged historical timestamps retain their original precision during correction.

An unsaved form stays in page memory after an error or same-context refresh. Changing the farm/filter or starting another record prompts before discarding a draft. There is no offline storage, autosave, external messaging, real payment, equipment operation or live agricultural diagnosis. Browser/mobile/assistive-technology acceptance must be completed separately; server HTTP tests and JavaScript helper tests are not a browser pass.

## Verification and deployment

The original 515-test baseline was rerun successfully before changes. New tests cover all twelve workflow saves, farm/field/reference separation, role/session/CSRF controls, append-only corrections, retry and concurrent duplicate protection, stale edits, stock rollback, contact permission, completion timestamps, pagination, legacy-byte preservation, corruption boundaries and HTTP navigation. See TESTING.md for final executed results.

The pipeline now includes the new permission tests and JavaScript rules, plus a synthetic-data browser job. A queued or configured CI job is not counted as passed. The browser executable fallback uses Playwright's installed browser rather than assuming `/usr/bin/chromium` exists.

Launch remains `python -m nexus.farm_app.product_gateway --database <existing verified database path> --port 8080`, with `http://127.0.0.1:8080/protected-resources` on that computer. Do not type angle-bracket placeholders in PowerShell; use the real quoted path. The command `python -m nexus.farm_app.product_gateway --version` reports this source release.

No Render settings, public service branch, production account, genuine farm data or billing configuration were changed. Internet release remains held pending complete source reconciliation and the cloud/browser/security gates in DEPLOYMENT.md.

## Verified browser follow-up

GitHub-hosted Chromium subsequently passed the product/resource journey at functional commit `7f06099e9f634228db074d5b1fc2e0a475896dd5`, including catalogue/receipt persistence, Actual/Test separation and 360/390/768 px resource/public viewport checks. The inspection-browser regression and product-foundation jobs also passed. See TESTING.md for the run and coverage limits. This supersedes the earlier blanket browser-blocked status for those specific journeys; remaining workflow, accessibility and physical-device acceptance is still required.
