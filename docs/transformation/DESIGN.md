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
