# Executed verification — 30 December 2026

Environment: Linux, Python 3.12.16, Node 24.24.0. This differs from the project's existing Windows/Python 3.13/3.14 CI targets.

| Check | Actual result |
| --- | --- |
| Original master workspace unittest baseline | 425 passed |
| Master + protected crop-seasons branch baseline | 510 passed |
| Final workspace suite, including new gateway tests | 515 passed, 40.168 seconds |
| New Python modules compilation | Passed |
| New product JavaScript syntax | Passed |
| All 260 feature previews via real HTTP | Passed within gateway tests |
| Protected HTTP writes, viewer denial, cross-farm denial, CSRF/Origin denial, session revocation | Passed within gateway tests |
| Unknown/legacy routes and non-allowlisted assets | Denied in gateway tests |
| Missing / malformed feature filters and escaped search text | Passed within gateway tests |
| Actual local launch against synthetic database | Successful on loopback port 8090 |
| Playwright browser acceptance attempt | Blocked: Chromium wrapper points to absent executable |
| Cloud-browser inspection attempt | Blocked: loopback connection refused; no visual acceptance |
| pytest / simulation regression | Not run: pytest and simulation dependencies unavailable |
| Windows/mobile/assistive technology | Not executed |
| Internet-facing demo isolation / load / cloud recovery | Not executed; public release blocked |
| Paid infrastructure | None created |

The final suite count is the original 510 plus five new gateway test cases. Earlier targeted output accidentally included an imported test class; the import was corrected before this final run. Counts above use the final discovery run only.

The gateway does not enable unscoped legacy modules. Existing tests cover backup/recovery and access-control primitives on fixtures; this does not certify target-cloud disaster recovery or full legal compliance. The incomplete adviser v1.1.0 package is excluded from availability claims.

Additional executed checks: the preserved combined legacy route smoke test passed; `git diff --check` passed; new browser test script JavaScript syntax passed. A narrow source scan found no matches for AWS access-key IDs, PEM private-key headers, GitHub token patterns or credential-bearing PostgreSQL URLs. This is a limited pattern check, not a comprehensive secret or dependency vulnerability audit.

## Continuation — protected resource workflows

The previous 515-test baseline was rerun successfully before this batch (38.360 seconds). After integrating twelve resource workflows, the complete workspace suite executed **535 tests, all passed, in 53.444 seconds**. Twenty new test cases cover permissions, farm/field/reference isolation, all twelve workflow saves, consent and completion rules, actual/test separation, correction history, retry/concurrent duplicate handling, stale versions, stock rollback, audit atomicity, 103-record pagination, corruption boundaries and real-HTTP integration.

The separate 65-route legacy smoke test passed again. New resource JavaScript syntax and pure helper tests passed: reference/source selection, exact decimal-string retention, optional unknown values and unchanged historical timestamp precision. Python compilation, release-version command and whitespace checks passed. The inventory generator now uses explicit LF line endings for reproducible output across operating systems.

The shared CSS now explicitly honours the hidden attribute so role-limited controls and absent pagination buttons stay hidden. Resource save confirmation is retained even if the subsequent refresh fails; a successful correction cannot accidentally be resubmitted as a new record because the old form is cleared after a confirmed save. Actual/Test source follows the selected view, keeping reference lists and saved records consistent.

Real-browser/mobile/assistive-technology acceptance remains unverified in this environment. The new GitHub Actions product-browser job exercises synthetic catalogue/receipt entries and source separation alongside existing product journeys; configuring it is not a passing CI result. No internet-facing tenancy, load or deployment verification has been performed by this batch.

### Verified GitHub-hosted Chromium acceptance

The local-browser limitation was resolved for automated acceptance by the project's GitHub-hosted CI runner, not by exposing the workstation server. At functional source commit `7f06099e9f634228db074d5b1fc2e0a475896dd5`, the `product-browser` job passed in [run 52822812361](https://github.com/Yaqini-Duniya-Technology/nexus-intelligent-farm/actions/runs/52822812361). The log explicitly confirms directory/previews, login, scoped observation persistence, supply catalogue and receipt creation, Actual/Test separation, logout, skip link and imagery. The source also asserts no horizontal overflow at 360/390/768 px for the authenticated resource page and the selected public pages. This is headless Chromium with resized viewports, not a physical Android or screen-reader test.

The separate `inspection-browser` regression and `product-foundation` permission/registry jobs passed on that same functional commit. The first product-browser attempt failed on browser-canonical datetime input handling; the test input and unchanged historical timestamp normalisation were corrected, and the rerun passed. No failing browser result is represented as a pass.

Remaining browser coverage includes role-specific resource correction journeys and the seven additional generic workflows beyond the catalogue/receipt journey. Full WCAG/assistive-technology review, physical Android, public HTTPS demo isolation, load and cloud recovery remain outstanding. Earlier statements that all browser acceptance was blocked describe the initial checkpoint; the specific CI journeys above are now verified.

## Isolated public deployment gate and live verification

The additive public adapter passed 547 local workspace tests (56.538 seconds), with 12 public-security tests executed against separate synthetic namespaces. The final public-security rerun passed after the logout-quota and explicit read-only connection safeguards. A local Gunicorn runtime smoke verified health, normal account sessions, scoped seeded records, secure cookie flags and logout.

At functional commit `c6e7c4211eeaed54f0eef734863fb314035f50ee`, the hosted isolated-public-demo job passed 547 tests (67.520 seconds) plus its two-context browser gate. It verified owner/viewer separation, denied viewer/cross-farm/admin operations, actual resource persistence, 360/390/768 px layouts and logout. The first browser attempt found a default-form ordering bug introduced by WSGI JSON sorting; it was fixed rather than bypassed, and the passing source was deployed.

Render deploy `dep-dcqm1fqvcj2c73a2tfig` reached live. External HTTPS checks then passed against https://nexus-ydtech-live-demo.onrender.com, including real disposable demo account sessions and stored records. An unauthenticated live browser loaded the site, started a fictional session and displayed its dashboard and stock/equipment records. See PUBLIC-DEMO.md for the addresses, infrastructure, exact release and remaining limits. These checks cover the bounded synthetic demo; they do not certify a genuine-data production pilot.



## Livestock foundation — 1 January 2027

Livestock foundation release: 14 new targeted tests passed; final full suite 564 passed locally and in hosted CI. All nine jobs in workflow 53148424262 completed successfully, including Windows/Linux Python 3.13/3.14 and browser regression checks. Live browser verified seeded livestock records and persisted care record #2. Detailed scope, limitations and release identifiers: [LIVESTOCK.md](LIVESTOCK.md).


## Livestock history phase

Final local suite: 573 passed in 113.314 seconds. Hosted isolated-public-demo suite: 573 passed in 86.189 seconds, followed by successful expanded Chromium regression checks. Live breed correction and group unassignment were manually saved and retrieved at revisions 1 and 2. Windows portability and the separate simulation workflow remained running at release verification. See [LIVESTOCK-HISTORY.md](LIVESTOCK-HISTORY.md) for exact source, deployment, limitations and rollback.


## Livestock evidence engine — ten upgrades

The shared workbench now connects animal profiles, weights, descriptive trends, farmer-defined plans, reported completion, daily unit-specific production, summaries, quality checks, explainable signals and human evidence review/export. See [LIVESTOCK-INTELLIGENCE.md](LIVESTOCK-INTELLIGENCE.md) for exact scope, API, executed tests, deployment evidence, limitations and rollback. No trained predictive-model, diagnosis, offline-capture or genuine-pilot claim is introduced.
