# Reference-driven redesign — 2 January 2027

## Implementation scope

This additive presentation update preserves the authenticated APIs, forms, database model, farm permissions and public visitor isolation. It follows the supplied NEXUS brand, public website, desktop operations and mobile reference images. Existing live records are never replaced by the numbers or agronomic advice illustrated in those references.

The recovered authoritative deployment source was `8de52761d5d7dfd0dde06b4d380765ae77038b9b` on `deploy/isolated-public-demo-2026-12-30`. Development is isolated on `feature/reference-redesign`.

## Delivered locally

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

This is a locally tested redesign candidate. It has not yet been published or deployed. Browser automation is not a WCAG certification; keyboard/screen-reader review and constrained-network performance measurement remain required.

## Asset provenance and rebuild

See `reference-photos.json` for the generated-image origins, optimised derivatives and hashes; `reference-fonts.json` for official font origins. Font licenses are retained under `product_assets/fonts/`. `tools/build_reference_brand.py` rebuilds SVG and PNG logo variants using FontTools and CairoSVG. Runtime does not require these build dependencies.

## Verification and rollback

Baseline: 594 tests passed before changes. Targeted gateway, public demo and livestock-intelligence HTTP verification: 25 tests passed. The browser suite checks seven widths (360, 390, 768, 1024, 1280, 1440 and 1920), image uniqueness, real writes, source preservation, owner/viewer isolation, cross-farm denial and logout. Final executed results are recorded below after verification.

Rollback: revert the redesign commit as a unit. There are no schema migrations or genuine farm data mutations. Keep the current Render release unchanged until the release candidate passes validation; redeploy the preceding deployment commit if a later release needs reversal.

### Executed results

- Full regression: `python -m unittest discover -s nexus/farm_app -t .` — **594 passed**, 158.008 seconds.
- Public demo Playwright suite — passed all seven viewport widths and working owner/viewer journeys, including the new animal registry search/species filters. No uncaught page errors were reported.
- Python compilation, JavaScript syntax checks and `git diff --check` — passed.
- Desktop homepage/dashboard and mobile homepage/dashboard screenshots reviewed. Fixed image sizing inherited from HTML attributes, footer/sign-in contrast, hero overlay stacking and field tile text contrast.
- No deployment performed and no cloud resources created or charged.
