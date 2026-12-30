# Local launch and rollback

This checkpoint is an additive development gateway. It cannot be bound to a public interface through its CLI. Keep the existing public showcase unchanged until a separate secure staging release is approved.

## Existing local data

Stop the old server. Back up the existing database and source before updating the Windows project. Do not install this branch over a newer unreconciled v1.1.0 local project. First supply the source-only export and compare it with the branch. The new gateway does not require a new database migration; existing checked migrations 1–3 must already be applied. It refuses a missing or incompatible database.

Once the source is reconciled, from the repository root:

```powershell
python -m unittest discover -s nexus/farm_app -t .
python -m nexus.farm_app.product_gateway --database "C:\path\to\the\verified\nexus-farm.sqlite3" --port 8080
```

Replace the example database path with the existing verified database path, never an invented new filename. The gateway entry point is `http://127.0.0.1:8080/`. The loopback server was launched successfully in the build environment on port 8090 against an isolated synthetic database, not the Windows database.

| Address | Purpose |
| --- | --- |
| `/` | Product homepage |
| `/signin` | Existing approved-account login |
| `/account` | Preserved account, notes and recovery controls |
| `/app` | Personal overview using authorised stored counts |
| `/workspace` | Existing protected farms/fields/observations/tasks |
| `/field-inspections` | Existing protected inspections |
| `/protected-seasons` | Existing protected crop seasons |
| `/features` | Searchable capability directory |
| `/roadmap` | Development dependencies |
| `/help` | Searchable 93-guide catalogue |
| `/evaluator` | Evaluation scope and evidence |
| `/pilot` | Pilot programme information; no application submission |
| `/register` | Access requirements; no self-registration |
| `/demo` | Honest demo access status and existing showcase link |
| `/healthz` | Local health response |

## Isolated functional local demonstration

Use a new directory that does not exist. The generator refuses overwriting an existing directory and prompts privately for a password. No real farm information is copied.

```powershell
python -m nexus.farm_app.demo_workspace --directory "$env:LOCALAPPDATA\NEXUS-transformation-demo"
python -m nexus.farm_app.product_gateway --database "$env:LOCALAPPDATA\NEXUS-transformation-demo\nexus-farm.sqlite3" --port 8080
```

The operator chooses the private password. `demo-owner` and `demo-viewer` see farm 1; `demo-other` sees farm 2. All records are synthetic. Give each participant only the appropriate test access privately. This is not an externally accessible or isolated-per-visitor public demo.

## Rollback

Keep the previous source checkout and checked SQLite backup. This checkpoint adds no data migration. Stop the gateway and restart the previous protected launcher against the same compatible database. Do not roll an older source over an unrecognized newer schema. For a future schema change, restore first to a separate directory and validate with the existing `restore_isolated` tool before considering any cutover. Never replace a live database during a running process.

## Browser acceptance

`python -m nexus.farm_app.smoke_product_browser` uses a disposable synthetic fixture. It needs Node, Playwright and a working Chromium executable. Set `NEXUS_CHROMIUM` to the trusted installed executable when needed. This environment's Chromium wrapper points to a missing executable, so browser acceptance did not execute successfully. The cloud browser also could not reach this machine's loopback server. No visual/mobile pass is claimed. Screenshots are optional internal test outputs, not tracked source.

## Protected resources continuation

Release `nexus-protected-resources-v1` adds `/protected-resources` and `/api/protected-resources` to the local gateway. Twelve existing core resource workflows are now integrated with farm permissions, append-only history and actual/test separation. No new schema migration is required. Read [PROTECTED-RESOURCES.md](PROTECTED-RESOURCES.md) before entry; logistics, Evidence Studio and Produce & Market remain separately gated.
