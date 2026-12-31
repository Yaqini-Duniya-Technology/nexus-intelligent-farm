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

Verification: Python compilation and whitespace checks completed. The pre-edit baseline ran 547 tests with 12 public-demo tests skipped before runtime dependencies were installed. Post-edit results are recorded in the working test log until final verification. Local browser execution was blocked by a missing Chromium executable; Playwright browser download was denied by the network (HTTP 403). Hosted browser gates include additional homepage, demo entry and dashboard overflow checks at 360/390/768/1440 px. Do not claim those new checks passed before their CI results.

Rollback: leave the live service on its previously verified release until these changes pass their browser gate. Revert this isolated design commit or redeploy the preceding functional release if necessary. No database/schema migration is involved.
