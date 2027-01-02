# Design system and imagery

CSS tokens are in `nexus/farm_app/product_assets/design.css`: forest #123c2c, deep forest #0c261d, emerald #186b47, cream #f7f5ee, paper #fffefa, earth #695c4b and harvest #e3bf70. Components share buttons, cards, status badges, forms, navigation, page headings, notices, empty states and responsive grids. System fonts avoid third-party font requests. The light palette is intentional; dark mode is not claimed.

The public shell provides skip navigation, semantic landmarks, label associations, visible keyboard focus, readable touch controls and reduced-motion handling. Browser/mobile/screen-reader acceptance and a full WCAG 2.2 AA audit are pending. CSS breakpoints are implemented; that is not a substitute for device testing.

## Asset provenance

`farm-hero.webp` and `farm-hero-small.webp` are optimized derivatives of an original image generated for this project on 30 December 2026 using the connected image-generation tool. Fictional Nigerian farmers, crops and goats illustrate the product vision; they are not customers, partners or observed field trials. No third-party photograph was downloaded or attributed to a real farmer. Do not use this illustration as customer evidence.

The original PNG remains in the workspace generated-images directory. ImageMagick produced stripped WebP derivatives at 1680 and 800 px, respectively 244,358 and 81,916 bytes. The hero uses a responsive picture source, explicit dimensions and descriptive alternative text. The sign-in illustration uses the smaller asset. No additional image pack, real-farmer likeness permission or third-party license is asserted. Generate or license further crops, animal and feature images before claiming the complete imagery brief is delivered.

The favicon is original project-authored SVG lettering. Pages display the exact company attribution, linked to https://yd.ydtech.workers.dev.

## Protected resources

A shared resource form renders the twelve reviewed server specifications. It uses text-only insertion for stored values, clear Actual/Test view separation, current/history labels, correction reasons, field/source-filtered references and explicit pagination. The source of a new entry follows the selected view. The hidden attribute takes precedence over component display styles. No new external asset, tracker or dependency was introduced.

The GitHub-hosted Chromium acceptance job later verified selected public/product flows and the authenticated resources page at 360/390/768 px without horizontal overflow. This is automated viewport evidence, not physical-device or full WCAG conformance. Complete screen-reader and remaining role/workflow acceptance remain outstanding.


## Premium experience implementation — 31 December 2026

Branch `design/premium-farm-experience` introduces an editorial split-image homepage, a dedicated demo welcome/role selection screen, and a crop workspace shell organised into My Farm, Daily Work, and Support & Discovery. On narrow screens the sidebar becomes a horizontal navigation strip. It preserves the existing dashboard IDs, server permissions, session flow and stored-record statistics.

Shared palette: forest #123D2A, emerald #22734A, cream #F7F6EF, white #FFFFFF, charcoal #202B25, secondary text #526158, earth #A85636 and accent gold #D8AF4B. Status labels remain textual; development, upcoming and experimental receive separate colours. Typography declares Manrope and Source Sans 3 with system fallbacks; font files have not been bundled, so installed/system fallbacks apply. No external font requests or added JavaScript dependencies.

The existing original generated illustration is reused with new framing and an explicit non-customer caption. This phase does not deliver a new licensed crop/livestock photography collection. Next imagery work should provide species-specific and cooperative assets with source records and responsive derivatives.

Verification: Python compilation and whitespace checks completed. The pre-edit baseline ran 547 tests with 12 public-demo tests skipped before runtime dependencies were installed. Post-edit: all 547 tests passed in 88.336 seconds with public-demo dependencies installed and no skips. Local browser execution was blocked by a missing Chromium executable; Playwright browser download was denied by the network (HTTP 403). Hosted browser gates include additional homepage, demo entry and dashboard overflow checks at 360/390/768/1440 px. Do not claim those new checks passed before their CI results.

Rollback: leave the live service on its previously verified release until these changes pass their browser gate. Revert this isolated design commit or redeploy the preceding functional release if necessary. No database/schema migration is involved.


### Verified design release

Functional commit `1c3dc564d1b561453505276ecb4eebb1e5324152` passed product-foundation, product-browser, inspection-browser, authenticated-core-release and Linux Python 3.13/3.14 workspace jobs in GitHub run [52961934817](https://github.com/Yaqini-Duniya-Technology/nexus-intelligent-farm/actions/runs/52961934817). The isolated-public-demo job passed the 547-test suite and independent owner/viewer browser workflow, including redesigned homepage/demo entry/dashboard overflow checks at 360/390/768/1440px. The first attempt caught dashboard overflow at 360px; the sidebar grid cell was allowed to shrink and the retained assertion passed. Windows jobs were still running at release verification; no Windows result is claimed here.

Render deployment `dep-dcr4ctflk1mc738703jg` reached live on 31 December 2026 at 12:12:04 UTC. Live browser inspection verified the new homepage and demo welcome, started a fictional crop-owner session, selected Green Valley Farm, and displayed two fields, one observation and one review task from stored synthetic records. The original illustration, limits and fictional-only banner remain. No new paid resources or schema changes. Same public URL: https://nexus-ydtech-live-demo.onrender.com/ .

Remaining design scope: unique species/category imagery, bundled font assets, consistent shell across legacy workflow forms, full accessibility review and genuine-device usability tests. This is the first three-screen design pass, not completion of the full transformation.


## Farming solutions and shared workflow shell — 31 December 2026

Branch `design/farming-solutions-and-workflows` adds image-led crop, livestock and mixed-farming pages, a visible farming-environment switch, three-step workflow explanations, explicit readiness badges and category images on homepage cards. Livestock and mixed operations remain Upcoming; no backend readiness is inferred from their new presentation. Mixed uses the existing original farm illustration.

Two new original scenes were generated with the connected image tool: maize/cassava cultivation and goats in a fenced paddock. No real person/customer photographs were used. Original PNGs remain in generated_images, with automatically saved image-generation outputs. The WebP derivatives in product_assets are project assets, not third-party stock photography or evidence of customer farms. The illustration captions and alt text make that distinction explicit.

Asset register:
- crop-fields.webp: 1200×800, 263,288 bytes; crop-fields-small.webp: 600×400, 75,620 bytes. Original exec-92d72507-333f-49a3-9a7d-f89cce4956d0.png.
- goat-paddock.webp: 1200×800, 252,018 bytes; goat-paddock-small.webp: 600×400, 68,762 bytes. Original exec-f36d42a3-ec6a-446c-bd69-b5f692de436a.png.
- Generated illustrative assets, 31 December 2026; no third-party image licence required or customer endorsement asserted. ImageMagick used only for responsive resizing/compression. Explicit dimensions, mobile picture sources and lazy-loaded homepage thumbnails limit layout shift and bandwidth.

The shared workspace_shell now supplies the same grouped navigation to overview, resources, field operations, seasons and inspections in both the loopback gateway and isolated public adapter. legacy_workspace adapts only three checked-in templates; it preserves operational forms, all IDs and script URLs and replaces their old page-level styling with scoped shared styles. It does not expose additional routes or change server authorisation. Original templates remain intact for their standalone launchers.

Release gates: full local workspace suite; existing product, inspection and isolated-public-demo browser journeys; expanded public solution and protected-workflow viewport checks. No deployment or pass result is claimed until recorded below. Rollback target: preceding functional design release 1c3dc564d1b561453505276ecb4eebb1e5324152. No migration or real-data change.


### Verified farming design release

Final functional release: `58e5e220f313721e6421c8b40feb1fa61c4e4e9d`. Render deployment `dep-dcr4ua942hec73d5f3cg` reached live on 31 December 2026 at 12:49:14 UTC. No compute upgrade, paid resource or schema migration.

Local verification executed 547 workspace tests successfully (83.051 seconds). After stylesheet URL versioning, the 17 product-gateway/public-demo tests passed (11.186 seconds). Existing IDs and script references were compared before/after adapting all three protected templates; no duplicate IDs were found. Responsive asset blob hashes matched local files.

GitHub run [52967469076](https://github.com/Yaqini-Duniya-Technology/nexus-intelligent-farm/actions/runs/52967469076) passed product-foundation, product-browser, inspection-browser, authenticated-core-release, isolated-public-demo, Linux Python 3.13/3.14 and Windows Python 3.13 jobs. Windows Python 3.14 was cancelled and is not reported as a pass. Public browser coverage includes independent owner/viewer sessions, permissions and stored-record persistence, solution/workflow layout checks at 360/390/768/1440 px and displayed solution-image proportions.

Live visual inspection found an image-height issue not caught by overflow checks. It was corrected with automatic image height, an explicit aspect-ratio assertion, and a versioned CSS URL to refresh returning browser caches. The final live crop and livestock pages were visually inspected with their images, mode navigation and readiness labels. Protected workflow interaction is covered by hosted browser tests; a new live genuine-data pilot is not claimed.

Remaining: additional cattle/poultry and cooperative illustrations, bundled typography, Help/feature-directory design, richer empty states, physical Android and assistive-technology review. Mixed farming continues using the original general farm scene rather than a newly generated third asset.


## Help and feature discovery phase

The feature directory now uses a shared renderer for local and public environments, with the public registry supplying restricted statuses. Six task-oriented category entry points complement the full category/status/search controls. Results retain pagination and now include a previous-page link, a readiness explanation and useful empty states. Registry status values and protected operational routes remain unchanged.

Help retains the full 93-guide catalogue. Six starting tasks, category search, twelve-guide result pages and individual guide reading pages replace the all-guides accordion wall. Full field explanations, fictional examples, save effects and steps remain available in each topic. New query parameters are validated in both gateways; missing topic IDs and invalid pagination fail safely. Links to feature readiness distinguish legacy guides from available tools.

No external fonts, analytics, JavaScript library or new imagery was added. The new shared styles use the existing forest/cream palette and server-rendered links/forms. CSS URLs are versioned to invalidate older presentation caches. Browser coverage adds Help, a guide detail and feature directory at four viewports plus practical-guide search. New route tests cover guide retrieval, pagination, empty results, unknown guide IDs and malformed offsets. Rollback target is prior functional presentation release 58e5e220f313721e6421c8b40feb1fa61c4e4e9d. No database migration or real data change. Results will be recorded after release verification.


### Verified Help/discovery release

Functional source `f1fb58fde72b6962b3225d415f810a4cbfd5666c`, Render deploy `dep-dcr8ug59fdbs73arpkbg`, reached live on 31 December 2026 at 17:22:41 UTC. Local full regression executed 547 tests successfully in 83.242 seconds; the subsequent 18-test targeted suite passed, including the new discovery route test. Hosted isolated-public-demo executed the final 548 tests in 87.924 seconds and passed its expanded browser journey.

GitHub run [53007218223](https://github.com/Yaqini-Duniya-Technology/nexus-intelligent-farm/actions/runs/53007218223) passed product-foundation, product-browser, inspection-browser, authenticated-core-release, isolated-public-demo and Linux Python 3.13/3.14 jobs. Windows jobs were still in progress when documented, so no final Windows result is claimed. Browser coverage includes guide search and detail content, viewport checks at 360/390/768/1440px, and existing session/permission/record workflows.

Live browser inspection verified the Help landing page with 93 guides, opened the observation guide and its steps/field examples/readiness link, and verified the 260-capability directory with category/status controls and Restricted labels. Physical Android, screen readers and full WCAG review remain outstanding. No new infrastructure, database changes or claims of real-user traction.


## Daily record-entry guidance phase

Branch design/daily-record-guidance adds a small shared presentation script to private product pages. It supplies visible field hints with aria-describedby, linked summaries for native constraint errors, invalid-field styling and clearing feedback after corrections/resets. It does not submit requests, alter payloads, add business rules, store drafts or bypass server validation. The guidance handles dynamically created resource controls and preserves existing label names.

The observation form gains a responsive two-column desktop layout, clearer required/optional explanations, and a plain-language heading. Existing browser validation, CSRF, farm permissions, draft-discard confirmations, inspection retry/conflict protection and save handlers remain intact. Empty field/observation/task/work/follow-up lists now explain the next step; season and inspection empty states give useful context. Record guidance is scoped to shared protected forms; standalone legacy servers retain their original route boundaries.

The public browser gate now checks that an incomplete observation sends no save request, retains entered notes, exposes a linked validation summary and field description, then successfully saves after the missing field is supplied. Existing role/isolation/resource/inspection/viewport tests remain. No offline/autosave claim is made: unsaved text is held only by the existing page memory and can be lost on reload/closure. Rollback source: preceding functional discovery release f1fb58fde72b6962b3225d415f810a4cbfd5666c. No database migration.


### Verified daily form release

Functional source `13ec31e6daedb4087312da27cb48fe1493c059b1` reached live as Render deploy `dep-dcr9553l550s73c2f46g` on 31 December 2026 at 17:36:53 UTC. Local full suite: 548 tests passed, 86.752 seconds. Hosted isolated-public-demo gate reran 548 tests in 69.101 seconds and passed its browser journey, including no POST on an invalid observation, retained note, field description and successful corrected save.

GitHub run [53009353538](https://github.com/Yaqini-Duniya-Technology/nexus-intelligent-farm/actions/runs/53009353538) passed product-foundation, product-browser, inspection-browser, authenticated-core-release, isolated-public-demo and Linux Python 3.13/3.14 jobs. Windows jobs were still in progress when documented; no final Windows result is claimed.

Live browser verification created a fictional crop session, selected its farm, entered a fictional note while omitting the field, observed the linked validation summary and retained text, selected the field, and saved. The refreshed stored list showed the observation and its new pending review task. Visual inspection confirmed the responsive two-column form and contextual helper text. No genuine farm records were accessed or changed.

Coverage limits: live manual inspection focused on observation entry. Existing hosted journeys cover inspections/resources and layout; this phase is not a complete screen-reader, physical-device, or all-fields usability audit. Unsaved drafts remain page-memory only, not offline storage.


## Guided first visit and evaluator review

The first-visit guide provides five suggested steps through existing farm selection, observations, inspections/seasons, resources and readiness. A dedicated evaluator version explains the working demo and links to source documentation without claiming traction, validated AI outcomes or a complete real-data pilot. It supersedes the older static-showcase evaluator copy.

Public guide calls to action preselect Crop farmer or read-only Reviewer on /demo?role=owner or viewer. GET requests do not create sessions, and unknown roles/parameters are rejected. Account creation still requires the visitor's fictional-only confirmation and existing POST /api/demo/start flow. The dashboard receives its guide mode from the server's existing demo instance, not a client-supplied privilege flag. Viewer guidance explicitly says records cannot be saved or corrected; backend permission enforcement is unchanged.

A collapsed first-visit panel and navigation/footer links keep guidance discoverable. Steps are suggestions, not completion/progress claims. No records, task approvals or external messages are created by reading or following the guide links. There is no tracker, completion storage or new browser-storage dependency. Local gateway guidance uses approved-account instructions.

Tests add guide/session-boundary checks, invalid-role handling and read-only denial. Browser journeys verify role preselection, reviewer instructions and four-viewport layouts of both guide pages while retaining real record and isolation checks. Rollback target: prior functional record-guidance release 13ec31e6daedb4087312da27cb48fe1493c059b1. No schema migration or paid infrastructure. Release evidence will be added after execution.


### Verified guided-visit release

Functional source `ea95e7a4d3402781e0c391fd00bba0479aa4d4df` reached live as Render deploy `dep-dcr9a8ou01pc7385uucg` on 31 December 2026 at 17:47:51 UTC. Local suite: 549 tests passed in 72.901 seconds. Hosted isolated-public-demo reran 549 tests in 93.633 seconds and passed its browser journey.

GitHub run [53010746933](https://github.com/Yaqini-Duniya-Technology/nexus-intelligent-farm/actions/runs/53010746933) passed product-foundation, product-browser, inspection-browser, authenticated-core-release, isolated-public-demo and Linux Python 3.13/3.14 jobs. Windows jobs remained in progress when documented; no final Windows result is claimed. Browser assertions verify role preselection, reviewer-specific instructions, denied writes, guide layouts at 360/390/768/1440px and existing stored-record workflows.

Live visual inspection verified the new evaluator page and followed its read-only entry link. The visible demo selector correctly showed Reviewer, with fictional-only acknowledgement still unchecked and required. No new session was automatically created by reading the guide. Manual live inspection did not repeat every guide step; hosted journeys cover the permissions and workspace interactions. No paid resources, migrations, genuine farmer data or fabricated progress.


## Ten coordinated mobile-farm design upgrades

1. Farm record identity overview renders only the selected farm name and retrieved field records. It is explicitly not a map, survey or live sensor view; no geometry, production or financial values are invented.
2. Saved fields, observations, review tasks, actions and follow-ups use readable cards with concise summaries and expandable original details. Record text is created with textContent, not HTML. Dates use the browser timezone; original detail text remains available.
3. Protected mobile pages use a five-part bottom navigation (Overview, Records, Resources, Help, More), replacing the mobile sidebar and hiding redundant public navigation. More links retain access to seasons, inspections, features, getting started and roadmap. Escape closes the menu; Help links back to the protected overview.
4. Record-state labels distinguish Pending review, Approved for work, Work recorded and reported outcomes from product readiness badges. Unknown states remain neutral; no new state is inferred.
5. A small original inline SVG icon family is shared by workspace navigation. Visible labels remain and SVGs are hidden from assistive naming. No third-party icon package or icon font is used.
6. Locally bundled Manrope regular/bold WOFF2 files (31,288/31,508 bytes) replace platform-dependent typography. Source: installed Manrope_400Regular.ttf and Manrope_700Bold.ttf, copyright 2018 Manrope Project Authors, SIL OFL 1.1. Full licence is distributed as product_assets/fonts/OFL-Manrope.txt. FontTools/Brotli performed format conversion only. CSP permits fonts from self; no external font service is contacted.
7. Original generated cattle and poultry illustrations extend the livestock preview. Sources exec-dd583a4c-c5ab-4847-a7a5-6cf5198023ce.png and exec-011e0d0b-7301-41e8-8bf3-c317241c6f95.png, 31 December 2026. Compressed WebP derivatives are 720×480, 105,930 and 96,196 bytes, lazily loaded with captions/alt text. They are illustrative scenes, not customers, and livestock workflows remain Upcoming. Original image-tool outputs are saved separately; only compressed project assets are in Git.
8. Dashboard loading has aria-busy, a refresh button, actual retrieval time and a manual retry action. Failed retrieval clears visible statistics and hides the farm identity until a valid response; it does not fabricate zero counts or retry writes.
9. Focus scroll margins, large mobile targets, Escape handling, high-contrast preferences, explicit status words and long-text wrapping refine accessibility. This is not a full WCAG, screen-reader or physical-Android certification.
10. A browser connection indicator responds to online/offline events. It explicitly does not confirm server availability or synchronisation. Existing drafts remain tab-memory only; no offline persistence, autosave, replay queue or background transmission is introduced.

New browser checks cover stored field overview, local font readiness, connection-event presentation, failed dashboard read/retry, mobile More/Escape, literal markup in saved notes and record-state labels. Existing owner/viewer isolation, form, resource and viewport gates remain. Asset/security tests verify the same-origin font allowlist and unknown-font denial. No database migration or paid infrastructure. Rollback source: preceding guided-visit functional release ea95e7a4d3402781e0c391fd00bba0479aa4d4df. Verification results follow after execution.


### Verified ten-upgrade release

Functional source `5ca23c55e48ae1b9283511b89cba96df2eaee977` reached live as Render deploy `dep-dcr9s3ajnfac739e8ovg` on 31 December 2026 at 18:25:51 UTC. Local baseline suite passed 549 tests in 75.183 seconds; after adding the asset test, the targeted suite passed 20 tests in 12.048 seconds. The hosted isolated-public-demo gate passed the complete updated 550-test suite in 78.095 seconds and its browser journey. Python compilation, JavaScript syntax checks and git diff whitespace checks passed.

GitHub run [53016283179](https://github.com/Yaqini-Duniya-Technology/nexus-intelligent-farm/actions/runs/53016283179) passed product-foundation, product-browser, inspection-browser, authenticated-core-release, isolated-public-demo and Linux Python 3.13/3.14 jobs. Windows Python 3.13/3.14 jobs remained in progress when documented; no final Windows result is claimed. Automated browser checks cover local font readiness, connectivity messaging, failed overview read and retry, mobile More/Escape, literal markup in stored observations, record statuses and existing isolation/save journeys. Responsive checks use 360/390/768/1440px viewports.

Manual live browser verification launched a new fictional crop session, selected its farm, verified two stored field summaries and actual retrieved counts, opened the record workspace and verified field/observation cards and Pending review. Visual inspection verified the overview typography, hierarchy and the cattle/poultry/goat gallery. This was a desktop cloud-browser inspection; physical Android, screen-reader testing and a complete WCAG audit remain outstanding.

Live entry: https://nexus-ydtech-live-demo.onrender.com/demo . No paid resources, genuine farmer data changes or schema migrations. Auto-deploy remains off. Rollback functional source: `ea95e7a4d3402781e0c391fd00bba0479aa4d4df`; redeploy that source using the existing service configuration. Demo sessions are disposable and reset during deployment. Connection messaging does not implement offline saving or synchronisation. Livestock tools remain Upcoming previews.


## Visual feature discovery and explanatory roadmap

The feature directory now uses six responsive image cards with farmer-facing purposes, category links and explicit summary readiness. It reuses original project crop, farmer/tablet and poultry WebP assets; imagery remains illustrative and is not evidence of available functionality. Individual capability status, filters and pagination remain authoritative and unchanged.

The roadmap now has four illustrated stages: useful farm records, supervised pilot readiness, livestock/offline foundations, and connected services. Each explains user benefit, present scope, remaining work and release dependencies. The current isolated public demo is distinguished from a persistent real-farm pilot. No dates, percentages, live marketplace, AI validation or offline availability are fabricated. Native HTML works without JavaScript; images have explicit dimensions, lazy loading and descriptive alternatives. Four-viewport browser coverage now includes the roadmap and verifies all category/stage images decode. No new external asset requests or database changes. Rollback: prior functional source 5ca23c55e48ae1b9283511b89cba96df2eaee977.


### Verified illustrated discovery release

Functional source `65d8f08e2bf186babb84b1786507a508687769c7` reached live as Render deploy `dep-dcraca8u01pc7389f0m0` on 31 December 2026 at 19:00:34 UTC (20:00:34 Africa/Lagos). Local full suite passed 550 tests in 75.065 seconds. Hosted isolated-public-demo passed 550 tests in 76.135 seconds and the expanded browser journey, including six feature images, four roadmap images, image decoding and four-viewport overflow checks. Direct local checks also verified all ten image URLs and category filter routes.

All nine jobs in [workflow run 53021308751](https://github.com/Yaqini-Duniya-Technology/nexus-intelligent-farm/actions/runs/53021308751) completed successfully: Linux and Windows Python 3.13/3.14, product-foundation, authenticated-core-release, product-browser, inspection-browser and isolated-public-demo. Results were checked again on 1 January 2027. JavaScript syntax and git diff checks passed.

Manual live desktop browser inspection verified the six image-led category cards and the explanatory four-stage roadmap, including current demo scope, pilot dependencies and explicit livestock/offline limitations. Physical Android, screen-reader verification and full WCAG review remain outstanding. Existing original imagery is reused, so some category images repeat. No genuine farmer data, schema or infrastructure costs changed. Auto-deploy remains off. Rollback to prior functional source `5ca23c55e48ae1b9283511b89cba96df2eaee977` using the existing service configuration; temporary visitor sessions reset on deployment.



## Dedicated imagery for each public section — 1 January 2027

This release replaces all reused artwork across the homepage, six feature categories and four roadmap stages. Eleven new original generated scenes are assigned exclusively to their own placements. The homepage keeps its existing unique hero, crop and goat scenes and receives a dedicated mixed-farm scene. Feature scenes separately depict observation notes, supply storage, poultry care, produce weighing, a farm overview and rural phone access. Roadmap scenes depict evidence collection, supervised training, animal identification and logistics. All are illustrative fictional settings, not customer photographs or proof of feature readiness.

A browser regression assertion normalises responsive image filenames and rejects duplicate scene references across all three pages. Existing readiness text and workflow links remain unchanged. New assets use same-origin explicit allowlisting, descriptive alt text, explicit dimensions, lazy loading and compressed 720×480 WebP derivatives. Full original generations remain separately saved. No database, auth, permissions or infrastructure changes. Rollback: preceding functional source 65d8f08e2bf186babb84b1786507a508687769c7.

Workspace maintenance removed the previous checkout. Git clone was blocked by certificate/network errors, so changed text sources were recovered through the GitHub connector at authoritative commit 2bac0f6870c8e8d040989d60e1ce19e35606d472. Remote Git trees preserve the full repository; this scratch directory is not a complete local checkout. Local checks cover Python compilation, JavaScript syntax and rendered scene-reference uniqueness. Full regression and browser tests run in the complete hosted checkout before release.


### Verified dedicated-artwork release

Functional source `3a0edd4febaf6d928a1c8037bc6376c8dee8dc33` reached live as Render deploy `dep-dcrqb1ui0phs73c7u260` on 1 January 2027 at 13:09:59 UTC (14:09:59 Africa/Lagos). Eleven new 720×480 WebP files total 809,974 bytes. `unique-artwork.json` records the original-generation filenames and dedicated placements. Existing responsive hero variants represent one scene and are normalised when checking reuse.

Hosted isolated-public-demo passed 550 tests in 61.785 seconds and its complete browser journey. Run https://github.com/Yaqini-Duniya-Technology/nexus-intelligent-farm/actions/runs/53142746817 passed product-foundation, authenticated-core-release, product-browser, inspection-browser, isolated-public-demo and both Linux Python jobs. Windows jobs were still in progress at documentation time, so final Windows success is not claimed. The browser journey checks 14 distinct artwork references and SHA-256 digests across homepage, Features and Roadmap, checks image decoding, and retains four-viewport layout and role/isolation/save journeys.

Local Python compilation, Node syntax, rendered scene-reference uniqueness and distinct hashes for all eleven new files passed. Live desktop visual inspection confirmed the new feature image cards. Physical Android, screen-reader and full accessibility review remain outstanding. No genuine farm data, authentication, schema or paid infrastructure changed. Auto-deploy remains off; documentation-only follow-up does not redeploy runtime. Rollback functional source: `65d8f08e2bf186babb84b1786507a508687769c7`.

Live unauthenticated HTTP verification confirmed all three pages and all 14 image URLs returned 200 with WebP content. All 14 canonical paths and byte hashes were distinct: homepage 4, feature categories 6, roadmap stages 4.



## Livestock foundation — 1 January 2027

The shared navigation now opens working Livestock records. Three responsive forms cover group registration, animal identity and care observations, followed by stored records and honest pilot limitations. Existing distinct homepage/feature/roadmap artwork is preserved. Hosted browser checks cover populated forms at 360/390/768/1440 pixels. See [LIVESTOCK.md](LIVESTOCK.md).


## Livestock history phase

Livestock records now includes correction and group reassignment forms, current animal revisions and before/after history cards. Changes require a reason; unsupported identity edits and transfers are explained beside the controls. Existing distinct agricultural artwork is retained. See [LIVESTOCK-HISTORY.md](LIVESTOCK-HISTORY.md).


## Livestock evidence engine — ten upgrades

The shared workbench now connects animal profiles, weights, descriptive trends, farmer-defined plans, reported completion, daily unit-specific production, summaries, quality checks, explainable signals and human evidence review/export. See [LIVESTOCK-INTELLIGENCE.md](LIVESTOCK-INTELLIGENCE.md) for exact scope, API, executed tests, deployment evidence, limitations and rollback. No trained predictive-model, diagnosis, offline-capture or genuine-pilot claim is introduced.
