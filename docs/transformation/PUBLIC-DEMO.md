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
