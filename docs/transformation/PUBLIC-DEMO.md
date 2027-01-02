# Isolated public demonstration deployment

This is an additive Flask/Gunicorn WSGI deployment adapter over the verified crop/resource services. The loopback-only local launcher is unchanged and is not exposed to the internet. No existing Windows database, farmer record, deployment, privileged account or billing plan is migrated.

## Public-demo boundary

- Visitor chooses crop-farmer owner or read-only reviewer and confirms fictional-only use.
- The server generates a new synthetic SQLite database, creates a normal non-admin account, grants its farm membership and performs the existing secure account login internally. A visitor never receives an operator password or administrative grant.
- Every visitor has an independent database namespace. Session mapping uses hashed real session tokens. The browser cookie is Secure, HttpOnly, SameSite=Strict and has the __Host- prefix. No token is stored in JavaScript local storage.
- Strict configured Host and HTTPS Origin, CSRF on protected mutations, bounded duplicate-rejecting JSON parsing and existing farm/field permissions apply. Forwarded headers do not select a host, origin, database or account.
- Only verified crop records, task work, inspections, seasons and twelve resource workflows are routed. Unknown legacy endpoints, account administration, public credential login/recovery, uploads and external communications are unavailable. No real financial or equipment actions occur.
- All pages display a fictional-data banner. Within the synthetic scenario, the existing Actual/Test distinction is retained; neither source is a real customer's record.

## Resource, storage and expiry controls

One Gunicorn worker with four threads owns the bounded session registry. Each session is serialised with a lock; active-request leases prevent cleanup deleting an in-use database. Cross-visitor requests use separate databases and locks.

Default limits: 12 active namespaces, 8 new demos/minute, 60/hour, 600 total requests/minute, 90 requests/session/minute, 120 domain records/session, 4 MiB stored database before further writes are refused, 64 KiB request bodies. Entries expire after 20 minutes idle or one hour absolute; cleanup runs during subsequent requests and logout/reset. Service restarts/spin-downs invalidate all namespaces. No actual farmer data is copied or backed up here.

Free Render storage is ephemeral and unsuitable for genuine farm records. This intentional disposable demo does not need a paid database or disk. A genuine supervised pilot requires its separately reviewed persistent architecture, consent, backup/restore and data policies. Free service cold starts and shared workspace usage limits apply.

## Runtime

The separate requirements-demo.txt pins the production adapter dependencies without installing Kaggriculture research dependencies. Build: `python -m pip install -r requirements-demo.txt`. Start:

```bash
gunicorn --workers 1 --threads 4 --timeout 30 --bind 0.0.0.0:$PORT 'nexus.farm_app.public_demo:create_app()'
```

Render's documented RENDER_EXTERNAL_HOSTNAME determines the canonical HTTPS origin. NEXUS_PUBLIC_ORIGIN may explicitly supply a reviewed HTTPS origin. No database path, provider credential, external notification or real-account secret is accepted from a visitor. `/healthz` reports only release/readiness mode; private routes are not indexed.

## Deployment and rollback

Create a separate free web service in the confirmed Nexus workspace, using the isolated public-demo branch. Keep auto-deploy off so unrelated later development cannot silently change the reviewed demo. Configure the health path `/healthz`. Existing showcase services remain untouched. On failure, inspect the specific deploy and fix the failed lifecycle stage. A rollback of this demo intentionally discards its synthetic sessions; it does not alter genuine farm data.

Before handing out a URL, require local service/security tests, the synthetic two-context browser gate, dependency advisory review, a live Render deployment and an independent HTTPS/browser check of the deployed service. Service creation or a guessed hostname is not proof of a usable public link.

## Verification scope

Tests cover independent databases, normal owner/viewer permissions, cross-session CSRF, cross-farm denial, admin/upload/legacy route denial, cookie attributes, Host/Origin enforcement, expiry, namespace cleanup, capacity/storage limits and controlled reset. Browser checks use two independent contexts and verify resource persistence and layout. Dependency auditing is limited to known advisories for the resolved public-demo requirements; it is not a penetration test or legal-compliance certification.

## Verified live release — 30 December 2026

- Website: https://nexus-ydtech-live-demo.onrender.com/
- Direct demonstration entry: https://nexus-ydtech-live-demo.onrender.com/demo
- Roadmap: https://nexus-ydtech-live-demo.onrender.com/roadmap
- Help: https://nexus-ydtech-live-demo.onrender.com/help
- Evaluator overview: https://nexus-ydtech-live-demo.onrender.com/evaluator
- Account registration and genuine pilot application remain informational previews; this release creates only isolated, temporary demo sessions.

Render service `srv-dcqm1favcj2c73a2temg`, free Python compute, Singapore; HTTP health `/healthz`; one Gunicorn worker and four threads. Deploy `dep-dcqm1fqvcj2c73a2tfig` reached **live** at functional commit `c6e7c4211eeaed54f0eef734863fb314035f50ee`. Auto-deploy is off. Existing Node/static showcase services were not reconfigured.

The full 547-test local suite passed. The hosted public-demo gate reran 547 tests successfully and passed independent owner/viewer browser journeys in [GitHub run 52826845755](https://github.com/Yaqini-Duniya-Technology/nexus-intelligent-farm/actions/runs/52826845755). A WSGI JSON-key ordering issue caught by the first browser attempt was fixed before release; the passing commit is the one deployed.

Production Gunicorn smoke passed before deployment. Independent post-live HTTPS verification confirmed public pages, health/release, cookie attributes, two separate visitor sessions, observation persistence, viewer/cross-farm/admin denial, recorded stock balance and logout/revocation. Live browser inspection confirmed the anonymous entry page, demo account workspace, two recorded fields, one observation/task and the resource workspace with twenty fictional sacks and equipment/maintenance records. Application error-log query returned no errors at that inspection.

Known-advisory auditing of the resolved requirements-demo.txt dependency set reported no known vulnerabilities at this checkpoint. This is not a general penetration-test, field-model validation or legal-compliance claim. No paid compute, disk or managed database was provisioned. Render's free cold-start, ephemeral-storage and shared included-usage limitations apply.

Visitors choose Crop farmer or Reviewer, confirm fictional-only use and select Start Live Demo. No privileged credentials are supplied or exposed. Do not enter real farm data into this disposable environment. Physical Android, assistive-technology, unintegrated Evidence Studio/logistics/market capabilities and the genuine supervised pilot remain separate development work.


## Premium presentation release — 31 December 2026

The same service now serves functional commit `1c3dc564d1b561453505276ecb4eebb1e5324152`, deployed as `dep-dcr4ctflk1mc738703jg` and verified live. Homepage, demo welcome and crop dashboard presentation were redesigned without database migrations or changed access boundaries. Local 547-test suite and hosted Linux/product/public browser release gates passed; expanded viewport checks caught and verified a repaired mobile sidebar overflow. Live browser verified the public entry and stored fictional dashboard counts. See DESIGN.md for evidence and remaining design scope.

Rollback target remains prior functional release `c6e7c4211eeaed54f0eef734863fb314035f50ee`; no database migration needs reversal. Disposable visitor sessions reset during deployment as documented. Auto-deploy remains off.


## Farming solution and workflow presentation — 31 December 2026

Functional release `58e5e220f313721e6421c8b40feb1fa61c4e4e9d` is live as deploy `dep-dcr4ua942hec73d5f3cg`. It adds original responsive crop/goat illustrations, crop/livestock/mixed discovery pages and common navigation across protected farm operations, seasons, inspections and resources. Livestock and mixed capabilities remain previews. Existing backend permissions, temporary fictional sessions and operational limits are preserved.

547 local tests, a subsequent 17-test gateway/public-security check, and hosted product/inspection/public-demo browser gates passed. Final crop/livestock presentation was inspected live. See DESIGN.md for asset provenance, test scope, corrected image sizing and the cancelled Windows 3.14 job. Rollback target: preceding presentation release `1c3dc564d1b561453505276ecb4eebb1e5324152`. No database changes need reversal.


## Help and feature discovery release

Functional source `f1fb58fde72b6962b3225d415f810a4cbfd5666c` is live as Render deploy `dep-dcr8ug59fdbs73arpkbg`. Help at /help now provides task entry points, category search, paginated access to all 93 guides and full individual guide pages. Features at /features provides six category entry points and shared filtered/paginated access to all 260 capabilities with public restrictions preserved.

Final hosted release gate passed 548 tests plus product/public browser journeys; live visual inspection confirmed Help, observation guide and directory. See DESIGN.md for exact scope and Windows job limitations. The preceding functional presentation source 58e5e220f313721e6421c8b40feb1fa61c4e4e9d remains the rollback target. No migrations or paid infrastructure changes.


## Daily record-entry guidance release

Functional source `13ec31e6daedb4087312da27cb48fe1493c059b1` is live as Render deploy `dep-dcr9553l550s73c2f46g`. Protected forms now have contextual field guidance and linked native-validation summaries. Observation entry has clearer required/optional explanations and responsive layout; empty record lists explain the next step. Backend validation, farm permissions and payloads are unchanged.

Local and hosted release suites each passed 548 tests; hosted product/inspection/public browser checks passed. Live browser verified incomplete-form feedback, retained fictional note, correction, actual observation persistence and its review task. See DESIGN.md for details and pending Windows verification. Rollback target remains prior functional discovery release f1fb58fde72b6962b3225d415f810a4cbfd5666c. No migration or paid infrastructure. Unsaved text is not autosaved or available after closing/reloading the tab.


## Guided first visit and evaluator review

Functional release `ea95e7a4d3402781e0c391fd00bba0479aa4d4df` is live as Render deploy `dep-dcr9a8ou01pc7385uucg`. /getting-started now provides a suggested first farm workflow; /evaluator provides a review path, role-specific demo entry and technical documentation links. The dashboard has a collapsed first-visit introduction, including explicit read-only guidance for reviewers.

549 local and hosted tests passed alongside product, inspection and public browser gates. Live visual inspection verified the evaluator guide and read-only role preselection. Opening a guide does not create a session, save farm records or mark tasks complete. Public visitor confirmation, session isolation and server-side role enforcement remain unchanged. Rollback source: prior functional record-guidance release 13ec31e6daedb4087312da27cb48fe1493c059b1. No migrations or paid infrastructure.


## Ten coordinated design upgrades — verified release

Functional source `5ca23c55e48ae1b9283511b89cba96df2eaee977` is live as deploy `dep-dcr9s3ajnfac739e8ovg` (31 December 2026, 18:25:51 UTC). It adds a stored-field identity overview, readable record cards, mobile bottom navigation, distinct record-status labels, original SVG icons, locally licensed Manrope fonts, cattle/poultry imagery, overview retry/loading feedback, accessibility refinements and honest browser connection messaging.

Hosted release verification passed 550 tests plus public/product/inspection browser gates. Live desktop browser inspection verified fictional farm selection, field summaries, saved record presentation and the livestock gallery. Windows jobs remained pending completion; physical-device and full accessibility audits remain outstanding. DESIGN.md records exact test scope, image provenance and licensing.

Demo: https://nexus-ydtech-live-demo.onrender.com/demo . All records remain fictional, temporary and isolated. Offline saving/autosave/synchronisation are not implemented; livestock workflows remain Upcoming. No paid infrastructure, migrations or real farm records changed. Rollback functional source: `ea95e7a4d3402781e0c391fd00bba0479aa4d4df`. Auto-deploy remains off, so this documentation-only commit does not require runtime redeployment.


## Illustrated feature directory and roadmap

Live functional source: `65d8f08e2bf186babb84b1786507a508687769c7`, Render deploy `dep-dcraca8u01pc7389f0m0`. The feature directory has six image-led category cards. The roadmap has four illustrated stages with plain-language benefits, present scope, dependencies and next steps. Existing original project imagery is reused and labelled illustrative.

550 local and 550 hosted tests passed. All nine portability/release jobs succeeded, including Windows/Linux Python 3.13/3.14 and three browser gates. The browser journey now checks all ten images and roadmap layouts at 360/390/768/1440px. Both pages were visually inspected live. No operational livestock, offline saving, real-farm pilot or external commercial services are implied. DESIGN.md records evidence and remaining accessibility limitations.

Features: https://nexus-ydtech-live-demo.onrender.com/features
Roadmap: https://nexus-ydtech-live-demo.onrender.com/roadmap

Rollback functional source: `5ca23c55e48ae1b9283511b89cba96df2eaee977`. No migrations or paid infrastructure. This documentation-only follow-up does not require another runtime deployment.



## Livestock foundation — 1 January 2027

Basic livestock records are now deployed at https://nexus-ydtech-live-demo.onrender.com/demo?workspace=livestock . Each visitor receives a fictional goat herd, identified goat and care note in a temporary isolated database. Farmer writes and reviewer read-only restrictions retain existing quotas and actual/test separation. Live care-note persistence was manually verified. Full release evidence and rollback: [LIVESTOCK.md](LIVESTOCK.md).


## Livestock history phase

The livestock history phase adds reasoned corrections and same-farm group assignment history to the existing isolated demo. Temporary-session limits, reviewer restrictions and actual/test separation remain in place. No genuine pilot database is exposed. See [LIVESTOCK-HISTORY.md](LIVESTOCK-HISTORY.md).


## Livestock evidence engine — ten upgrades

The shared workbench now connects animal profiles, weights, descriptive trends, farmer-defined plans, reported completion, daily unit-specific production, summaries, quality checks, explainable signals and human evidence review/export. See [LIVESTOCK-INTELLIGENCE.md](LIVESTOCK-INTELLIGENCE.md) for exact scope, API, executed tests, deployment evidence, limitations and rollback. No trained predictive-model, diagnosis, offline-capture or genuine-pilot claim is introduced.
