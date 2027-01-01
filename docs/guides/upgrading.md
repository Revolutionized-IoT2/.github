# Upgrading deployments

Applies to: operators of orchestrator, node, Elsa, InfluxDB connector and UI containers.
Current values for variables: [env-vars.md](../contracts/env-vars.md); ports, users and volumes: [images.md](../contracts/images.md).

## Procedure

1. Read the sections below, and the `CHANGELOG.md` of each repository whose image you update.
2. Back up: `deploy/backup.sh` (or `backup.ps1`) saves every volume, InfluxDB and `.env`
   ([backup-and-restore.md](backup-and-restore.md)). Without the compose install, back up the
   orchestrator's `/app/StoredObjects`, `/app/MatterCredentials` and `/app/Backups`, Elsa's
   `/app/Data` and the node's `/app/Data`.
3. Pull and restart the containers. With the compose install, `git pull` in `deploy/` updates the
   pinned image tags; then run `docker compose up -d --wait`. Update a **Node image and its plugin package together**:
   plugins run inside the node's `RIoT2.Core` version. Update the node image first, then install
   the plugin zip; since Node 1.14.0 the node refuses a plugin built for a newer Core.
4. Check `GET /health` on each service (or `docker compose ps`), and the node list in the UI.

## Device recovery and Elsa 3.12 (Core 2.6.0, Node 2.6.0, Devices 2.4.0, Elsa 2.5.0, Orchestrator 1.29.0, UI 1.17.0)

Failed devices are retried and shown on the System page ([I66](../increments/phase-4b.md#i66-device-recovery-m),
[I67](../increments/phase-4b.md#i67-health-events-restart-and-system-state-m),
[ADR 0024](../adr/0024-device-recovery-health-and-restart.md)). The images also move to .NET 10.0.16, which fixes
`System.Text.Json` vulnerabilities.

- **Back up first.** The first start of Orchestrator 1.29.0 and Elsa 2.5.0 migrates the workflow database to Elsa
  3.12.0. Going back to the older images needs the backup of `/app/StoredObjects` and Elsa's `/app/Data`.
- Update the Node image first, then install the Devices 2.4.0 plugin zip. Then update Elsa, the orchestrator and the UI.

## EV charging cost report (Core 2.5.0, Node 2.5.0, Devices 2.3.0, Elsa 2.3.0, Orchestrator 1.28.0, UI 1.16.0)

Additive ([I64](../increments/phase-4b.md#i64-ev-charging-cost-ledger-and-report-m),
[I65](../increments/phase-4b.md#i65-charging-sessions-card-s), [ADR 0023](../adr/0023-node-documents.md),
[guide](ev-charging-report.md)). The tariff defaults to 0: costs are unchanged until it is set.

- Update the Node image first, then install the Devices 2.3.0 plugin zip (it needs Core 2.5.0). Then update Elsa, the
  orchestrator and the UI. An older orchestrator answers `404` for the report files.
- Reports are in the node's `Data/documents` (the `node-data` volume).

## Eufy Security without eufy-security-ws (Devices 2.2.0, Node 2.4.0)

**Breaking for the Eufy Security device.** It connects to the eufy cloud and the stations itself, so the
eufy-security-ws container is no longer needed.

- Update the Node image first (it adds ffmpeg, which the new snapshot command needs, and Node.js for the eufy-sdk
  device), then install the RIoT2.Net.Devices 2.2.0 plugin zip.
- Set the device up again: its parameters are now `email`, `password`, `countryCode` (the account's country, default
  `US`) and optionally `ffmpegPath`; `serviceIp` and `port` are gone. Add it again from its template once it has
  connected, to get the stations' `guardMode` and `alarm`, the cameras' reports and `snapshot` commands, `eufy|status`
  and `eufy|verify`. Guard mode values are unchanged.
- On the first start the eufy cloud may ask for a captcha or send a verification code: `eufy|status` shows
  `CaptchaRequired` (with the image's URL) or `TwoFactorRequired`; answer with the `eufy|verify` command. The login
  is kept in the node's `Data/` (`eufy-session-*.json`, `eufy-push-*.json`), so back up and keep that volume private.
- Then stop and remove the eufy-security-ws container.
- T9000 and T8N00 stations and T8223/T8224 doorbells: events still arrive, but guard mode and snapshots are refused.
- **Eufy Security (eufy-sdk)** is a new, parallel device with the same parameters and templates, which runs eufy-sdk
  itself in a Node.js child process; the Node image includes Node.js 24 for it. It keeps its own login files
  (`Data/eufy-sdk-session-*.json`, `Data/eufy-sdk-push-*.json`) and can run next to Eufy Security on the same account,
  for example to compare the two; then each asks for its own captcha or verification code on its first start.

## Netatmo devices (Devices 2.2.0)

**Breaking for Netatmo Security and Netatmo Weather.** They need a Node built on Core 2.4.0, and an Orchestrator
and UI with device sign-in, to be connected from the UI. Guide: [netatmo.md](netatmo.md).

- Update the Node, the orchestrator and the UI, then install the plugin. Stored tokens
  (`Data/netatmoAuth-<clientId>.json`) keep working; to replace copied tokens, select **Connect to Netatmo** in the
  device's Account section, after adding the app's redirect URI shown there to the app on dev.netatmo.com.
- Add both devices again from their templates, and update the workflows and dashboards that use them.
  - **Security:** reports are now `<module id>|event` per module (doorbell, door tags, smoke and CO alarms too) and
    module state, presence and webhook reports. `set_home` is replaced by `person|<id>` and `home|away`. A device
    with several homes shows the one with security modules; set `homeId` for another.
  - **Weather:** the `<module id>|<field>` addresses stay, but a module reports only what it measures, plus wind,
    rain, battery, reachability and signal.
- Optional: publish Netatmo's webhook with `compose.netatmo-cloudflare.yml` and set `webhookUrl` and `webhookSecret`.

## Forecasts and command plans (Core 2.3.0, Node 2.1.0, Devices 2.1.0, Elsa 2.1.0, Orchestrator 1.23.0, UI 1.13.0)

Additive ([I58](../increments/phase-3-4.md#i58-forecasts-and-command-plans-m),
[ADR 0019](../adr/0019-forecasts-and-command-plans.md)). Existing workflows, dashboards and devices keep working.

- Update in this order: the Node image (2.1.0), then the RIoT2.Net.Devices 2.1.0 plugin zip (built on Core 2.3.0),
  then the orchestrator, then the UI. A remote `riot2-elsa` container needs Orchestrator 1.23.0 for the new
  activities.
- **Electricity Price:** to get today's and tomorrow's prices as a forecast, add a report template with the address
  `prices` (type entity) to the device, or add the device again from its template. Its cache moves from
  `Data/priceData.xml` to `Data/priceData.json`. The first start downloads the prices again, and the old file can be
  deleted. The current `price` now follows the UTC price slots. Before, it was an hour off in summer time when the
  node ran in Finnish time.
- **Weather Forecast:** a new device. Set `provider` (`openMeteo` or `fmi`) and `latitude` and `longitude` (or
  `fmiPlace` with `fmi`). Its templates report six hourly forecasts.
- The orchestrator keeps forecasts in `StoredObjects/forecasts.db` and command plans in
  `StoredObjects/command-plans.db`. Like `elsa.sqlite.db`, a configuration backup doesn't contain them (a
  whole-install backup does), and a configuration restore leaves them.
- `today` and `tomorrow` in forecast windows are the orchestrator's local days: set `TZ` on the orchestrator (the
  compose install sets it).
- MCP: the `read` group gains `read_forecast` and `list_command_plans`, and the `commands` group gains
  `plan_command`, which plans only the allowed commands and counts as a write.

## Integrated workflows and Run LLM (Elsa 2.0.0, Orchestrator 1.21.0, UI 1.11.0)

Breaking for workflows ([I55](../increments/phase-3-4.md#i55-integrated-workflows-and-run-llm-m),
[ADR 0016](../adr/0016-integrated-workflows-and-llm.md)). Elsa Studio is gone. Workflows are designed
on the UI's **Workflows** page and run **in the orchestrator** by default, with
`RIOT2_WORKFLOW_MODE=embedded`. The workflows you made in Studio stay in the Elsa container's
database until you move them or keep the container. Choose one way, and **never run both**:
schedules would fire twice.

**Embedded (the default).** Move the database into the orchestrator, with the compose install in
`deploy/`:

```bash
docker compose stop elsa orchestrator
docker run --rm -v riot2_elsa-data:/from:ro -v riot2_orchestrator-storedobjects:/to alpine:3.22 \
  sh -c 'cp -p /from/elsa.sqlite.db* /to/ && chown 1654:1654 /to/elsa.sqlite.db*'
docker compose rm -f elsa
git pull && docker compose up -d --wait
```

Elsa 2.0.0's migrations update the database on the orchestrator's first start. The *Workflows*
page then lists every workflow, and the published ones run. Keep the `elsa-data` volume until
you've checked them; then `docker volume rm riot2_elsa-data`. Without the compose install, copy
`/app/Data/elsa.sqlite.db*` from Elsa into the orchestrator's `/app/StoredObjects/`.

**Remote (keep the container).** Set `RIOT2_WORKFLOW_MODE=remote` in `.env` and start with
`--profile remote-workflows` (`docker compose --profile remote-workflows up -d --wait`). The UI's
*Workflows* page reaches Elsa through the orchestrator.

In both modes:

- Remove `ELSA_IDENTITY_SIGNING_KEY` from `.env`; nothing reads it. Elsa's port 8082 serves no UI any
  more, only `/riot/workflows` (for the orchestrator) and `/health`.
- Workflows load as Studio saved them, the RIoT selectors included. Studio's Elsa API
  (`/elsa/api/*`) and login are gone, so scripts that called them must use `/api/workflows` on the
  orchestrator ([http-api.md](../contracts/http-api-automation.md#workflows-workflowscontroller-apiworkflows)).
- In the embedded mode, set `RIOT2_LATITUDE` and `RIOT2_LONGITUDE` for the orchestrator (compose passes
  them on), and Elsa HTTP endpoint activities listen at `/workflows/*` on the orchestrator's port
  instead of `/api/workflows/*` on Elsa's.
- *Run LLM* steps need a connection on the UI's *AI models* page. Configuration backups contain the
  connections but not the key that decrypts their API keys (`StoredObjects/.keys`). After restoring
  one on another installation, enter the API keys again. Full-system backups (`backup.sh`) have both.
- Update in this order: Elsa (only with `remote`), the orchestrator, then the UI. UI 1.11.0's
  *Workflows* and *AI models* pages need Orchestrator 1.21.0.
- The dashboard is rebuilt on card kinds ([I56](../increments/phase-3-4.md#i56-dashboard-card-kit-m),
  [ADR 0017](../adr/0017-dashboard-card-kit.md)). UI 1.11.0 upgrades every card when the dashboard loads
  (a numeric value becomes a *Sensor*, a timeline an *Activity* card) and stores it so at the next save.
  Export the dashboard first (*Edit* > *Import and export*) if you may go back to an older UI, which shows
  upgraded cards by their old type but may not read their new settings. Save it with Orchestrator 1.21.0:
  an older orchestrator drops the card kinds, settings and ids. RIoT2.Mobile's default URL,
  `/dashboard/fullscreen`, now opens the dashboard; `?theme=dark` and `?page=<name>` are optional.

## Elsa activity pack (Elsa 1.11.0)

New activities and templates only ([I48](../increments/phase-3-4.md#i48-elsa-activity-pack-m)); existing workflows are
unchanged, and no port, user or volume changes. For sunrise and sunset schedules, add
`RIOT2_LATITUDE` and `RIOT2_LONGITUDE` from `.env.example` to `.env`. Schedules use `TZ`
([automation.md](automation.md)).

## Home Assistant connector (Core 2.1.0, Home Assistant connector 1.0.0)

Optional and new ([I47](../increments/phase-3-4.md#i47-home-assistant-connector-m)): add
`compose.homeassistant.yml` and the `RIOT2_HA_*` variables from `.env.example`
([deployment.md](deployment.md#home-assistant)). Core 2.1.0 only adds API (`IRiot2CommandClient`,
`IConnectorTemplateObserver`); other connectors need no change.

## System health page (Orchestrator 1.20.0, UI 1.10.0)

No port, user, volume or variable changes ([I46](../increments/phase-3-4.md#i46-system-health-page-m)). Update the orchestrator first: the UI's new
*System* page needs it, while the rest of UI 1.10.0 works with older orchestrators. The page's
presence history starts when the orchestrator starts.

## Core 2.0

Orchestrator 1.19.0, Elsa 1.10.0, InfluxDB connector 1.11.0, Prometheus exporter 1.1.0, and Node,
Devices and RasPi.Devices 2.0.0 ([I45](../increments/phase-3-4.md#i45-core-20-remove-compatibility-layers-m)). No port, user, volume or
variable changes, and the wire format, the stored files and the configuration hashes are the same.

- **Update the node and its plugins together.** Node 2.0.0 refuses a plugin built on Core 1.x and
  keeps the plugins it has, and the 2.0.0 plugins need Node 2.0.0. Point each node configuration's
  plugin package at the 2.0.0 zip of RIoT2.Net.Devices or RIoT2.Net.RasPi.Devices when you update
  the node image. A plugin from elsewhere must be rebuilt on Core 2.0.0.
- Device configurations load unchanged: every parameter keeps its key. Devices that now validate
  their parameters start in the error state, with the missing key in the state message, when a
  required value is missing: credentials (APsystems, ENTSO-E, water meter, Netatmo, Hue), the Hue
  bridge, the eufy service host and the Z-Wave `nodeId`.
- Scripts that send the `json-naming-policy` header now get camelCase like everyone else.
- Plugin authors: see the Core CHANGELOG. `DeviceBase`'s constructor is `[Obsolete]`, Core no longer
  reads Newtonsoft attributes or ships Newtonsoft.Json, and `IDevicePlugin.Devices` is gone.

## Older releases

Upgrading past Orchestrator 1.15.0 to 1.18.0 (Mobile hardening, Matter completion, Wiegand, async-first plugins,
connectors in the UI, the connector spool and SDK, command status, security seams):
[upgrading-1.15-to-1.18.md](upgrading-1.15-to-1.18.md).

Upgrading from Orchestrator 1.9.0 to 1.14.x, Node 1.8.0 to 1.14.x (verified plugin updates, supply chain, nullable reference
types, async device drivers, typed device options, plugin packaging, the Core package split, typed
persistence, System.Text.Json, the UI and orchestrator restructures):
[upgrading-1.9-to-1.14.md](upgrading-1.9-to-1.14.md).

Upgrading from images before Orchestrator 1.9.0, Node 1.8.0 and firmware 0.5.0 (metrics, backup
and restore, consistent logging, firmware command results, desired-state configuration, command
results and API v2, the compose install, firmware OTA rollback, the rule engine's retirement,
durable workflow delivery, the plugin SDK, CI-built releases, .NET 10 and the September 2026
images): [upgrading-older.md](upgrading-older.md).
