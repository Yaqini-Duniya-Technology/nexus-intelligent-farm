# Reference-driven redesign — 2 January 2027

## Implementation scope

This additive presentation update preserves the authenticated APIs, forms, database model, farm permissions and public visitor isolation. It follows the supplied NEXUS brand, public website, desktop operations and mobile reference images. Existing live records are never replaced by the numbers or agronomic advice illustrated in those references.

The recovered authoritative deployment source was `8de52761d5d7dfd0dde06b4d380765ae77038b9b` on `deploy/isolated-public-demo-2026-12-30`. Development is isolated on `feature/reference-redesign`.

## Delivered

- One reusable network/leaf/field-line symbol, transparent/white/dark horizontal and stacked lockups, symbol and app icons; SVG paths do not require a font download.
- Forest `#143B32`, sage `#97C7A3`, ivory `#F7F6F0`, gold `#D6A35A`, dark readable interface text; local Montserrat and Inter font assets.
- Split public hero, eight individually illustrated capability cards and connected-workspace introduction. Original generated photos are fictional illustrations, never customer evidence. Existing feature-directory and roadmap images remain distinct.
- Grouped dark sidebar, shared workspace controls, five-action mobile navigation and full menu. Working routes remain accessible; incomplete capabilities link readiness previews.
- Farm overview sourced from authorised field, observation, task and livestock records, field selection and layout/list controls, actual species breakdown, recent evidence, pending human-review actions and explicit empty/error states.
- Searchable animal registry table with species filtering. Filtering applies to the retrieved page, clearly labelled; the existing 100-record pagination, actual/test source selector, registration, care, correction and movement workflows remain intact.
- Self-hosted assets and explicit gateway asset allowlist. Manifest metadata does not enable offline workflows; a narrow same-origin manifest CSP directive allows it to load.

## Honesty and remaining work

A field schematic is not a geographic map. No sensor readings, health scores, diagnosis, yield model, real-time market prices or full offline readiness are implied. The existing connection indicator still says saves require a network. No service worker, offline persistence or offline synchronisation has been introduced in this update.

Existing Help includes module instructions and ten detailed livestock-intelligence worked examples. Broader contextual Help coverage and guided mobile capture remain subsequent work. The official YD Tech company logo was not supplied; company attribution remains the registered company name and official website link.

This release is deployed to the isolated public demonstration at https://nexus-ydtech-live-demo.onrender.com. Render deployment `dep-dcsdg4lckfvc73fec5cg` is live at source commit `bd3ae78ce137b96b3f874db8d44112e503a0b7d9`. The public website, demo entry, stored-data overview and animal registry were verified in a fresh unauthenticated browser session and its subsequently created fictional visitor session. Browser automation is not a WCAG certification; keyboard/screen-reader review and constrained-network performance measurement remain required.

## Asset provenance and rebuild

See `reference-photos.json` for the generated-image origins, optimised derivatives and hashes; `reference-fonts.json` for official font origins. Font licenses are retained under `product_assets/fonts/`. `tools/build_reference_brand.py` rebuilds SVG and PNG logo variants using FontTools and CairoSVG. Runtime does not require these build dependencies.

## Verification and rollback

Baseline: 594 tests passed before changes. Targeted gateway, public demo and livestock-intelligence HTTP verification: 25 tests passed. The browser suite checks seven widths (360, 390, 768, 1024, 1280, 1440 and 1920), image uniqueness, real writes, source preservation, owner/viewer isolation, cross-farm denial and logout. Final executed results are recorded below after verification.

Rollback: revert the redesign commit as a unit. There are no schema migrations or genuine farm data mutations. Keep the current Render release unchanged until the release candidate passes validation; redeploy the preceding deployment commit if a later release needs reversal.

### Executed results

- Full regression: `python -m unittest discover -s nexus/farm_app -t .` — **595 passed**, 117.848 seconds.
- Public demo Playwright suite — passed all seven viewport widths and working owner/viewer journeys, including the new animal registry search/species filters. No uncaught page errors were reported.
- Python compilation, JavaScript syntax checks and `git diff --check` — passed.
- Desktop homepage/dashboard and mobile homepage/dashboard screenshots reviewed. Fixed image sizing inherited from HTML attributes, footer/sign-in contrast, hero overlay stacking and field tile text contrast.
- Existing free Render demo updated successfully. No new cloud resources or paid plans were created. Existing account quotas and hosting terms continue to apply.

## Verified cloud release

- All nine application release jobs passed: four Windows/Linux Python 3.13/3.14 combinations, protected core, product foundation, product browser, public-demo isolation browser and inspection browser.
- Broader Python CI passed: **919 tests and 133 subtests**, 113.52 seconds. This includes the farm tests; these counts must not be added together. One existing collection warning concerns the `TestStore` helper class in `test_advisers.py`, which has a constructor.
- Actual HTTPS verification passed: current homepage and assets, health, unauthenticated API denial, independent owner/viewer sessions, a persisted fictional field observation, a persisted fictional livestock care observation, viewer write denial, cross-farm denial, admin denial and logout revocation.
- No application error logs were returned for the post-release query window. This is a bounded observation, not an uptime guarantee.
- Initial access encountered the free-host startup period. The service subsequently woke and returned HTTP 200; free-service idle/wake delay remains a limitation.

During cloud validation, a broad historic `.txt` ignore rule omitted local font licences from clean checkouts. The rule now explicitly retains redistributed font licences. All 64 gateway assets were checked as tracked files. Missing packaged gateway assets now return a generic 404; a regression test verifies this without revealing filesystem paths.

The pre-redesign source is preserved at `rollback/pre-reference-redesign-2027-01-02` (`8de52761d5d7dfd0dde06b4d380765ae77038b9b`). The preceding live deployment was `dep-dcs9c7cs728c73evj92g`. No database schema or genuine records changed.

Cloud evidence:
- https://github.com/Yaqini-Duniya-Technology/nexus-intelligent-farm/actions/runs/53286710023
- https://github.com/Yaqini-Duniya-Technology/nexus-intelligent-farm/actions/runs/53286709922

Public entry points:
- Website: https://nexus-ydtech-live-demo.onrender.com/
- Demo: https://nexus-ydtech-live-demo.onrender.com/demo
- Livestock entry: https://nexus-ydtech-live-demo.onrender.com/demo?workspace=livestock
- Features: https://nexus-ydtech-live-demo.onrender.com/features
- Roadmap: https://nexus-ydtech-live-demo.onrender.com/roadmap
- Worked livestock examples: https://nexus-ydtech-live-demo.onrender.com/help?topic=livestock-intelligence

## Next implementation boundaries

Priorities remain a verified offline observation workflow with duplicate prevention and permission revalidation, clearer task-board and livestock form interactions, and progressive geographic field mapping based on actual authorised boundaries. Full offline sync, production farmer self-registration, supervised pilot applications, live commercial transactions, validated predictive intelligence and unsupervised agricultural actions are not delivered by this design release.
