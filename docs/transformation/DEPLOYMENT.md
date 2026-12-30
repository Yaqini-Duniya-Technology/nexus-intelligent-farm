# Deployment preparation and release hold

The existing free Render Node showcase and static showcase both deploy automatically from `demo/public-incubator-showcase`. The transformation branch is independent. Do not repoint or overwrite these services as an interim way to expose the local server.

The `product_gateway` module deliberately binds only to 127.0.0.1 and retains strict local Host/Origin checks and local session cookies. It is not a production start command. No deployable cloud blueprint is supplied for this development server because doing so would contradict its security boundary.

## Required cloud implementation before staging

- Reconcile complete authoritative source, including protected produce, market, voice and adviser dependencies.
- Choose and review the actual production HTTP framework/gateway and trusted forwarded-host policy. Retain local checks in the local launcher.
- Make session cookies Secure over HTTPS; apply same-origin CSRF and secure allowed-host configuration end to end.
- Separate disposable demo visitor sessions from genuine pilot accounts and data. Prove quotas, tenant isolation, reset/cleanup and upload restrictions.
- Select durable database/object storage for genuine pilot, define backups, test restore and capacity. Review any PostgreSQL migration and costs before applying it.
- Add bounded global/IP/account login rate controls, request concurrency limits and safe operational logging.
- Configure health/readiness endpoints, secrets in service environment, deployment rollback and monitoring.
- Review privacy/consent/retention and external-provider controls. No external mail, SMS, payment or equipment action is enabled by default.
- Execute browser/mobile/accessibility and isolated-session tests in staging, then request approval for the concrete public deployment.

## Environment variables to design

No cloud authentication secret or connection string is required by the new local presentation. Existing local database path and port are explicit CLI arguments. Future production configuration must include reviewed APP_ENV, PUBLIC_ORIGIN, DATABASE_URL, SESSION_SECRET, allowed proxy/host policy, storage boundaries, feature flags and any separately consented provider credentials. These are design requirements, not implemented environment variables; no misleading `.env` template implies those controls already exist.

Costs incurred by this checkpoint: no paid infrastructure provisioned. Existing service billing was not changed. The user must approve any proposed paid resource before creation.
