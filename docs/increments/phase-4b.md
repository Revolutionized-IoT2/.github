# Increments I59 and later: phase 4 (features), continued

Applies to: all repositories. Index, definition of done and rules: [README.md](README.md). Earlier phase 4
increments are in [phase-3-4.md](phase-3-4.md).

## Phase 4: features (continued)

### I59. Voice announcements on Google Cast speakers (S)

- **Scope:** workflows speak on Google Home and other Cast speakers ([google-cast.md](../guides/google-cast.md)):
  - Devices: the Google Cast speaker device (`GoogleCast`, SharpCaster) with the commands `speak`, `playUrl`,
    `setVolume` and `stop`; an announcement volume that is set back afterwards; speech from Google Translate (no key)
    or Google Cloud Text-to-Speech, which the speaker downloads from the node's `GET /api/cast/audio/{token}`
    ([http-api-services.md](../contracts/http-api-services.md)).
  - Elsa: the template `sauna-ready-announcement.json` (Trigger, Threshold, Output to Speak).

  Depends on I45 (async devices with typed options) and I48 (RIoT Threshold). No Core, MQTT or configuration
  contract changes.
- **Done when:**
  - `GoogleCastTests` pass: commands, volume set back also after a failure, both speech engines, the audio cache
    and the endpoint's token check.
  - The template imports (`WorkflowTemplateTests`).
  - The maintainer's speaker says "Sauna is ready" from the published template.
- **Release order:** Devices `2.2.0` (with the Netatmo and Eufy changes already in it), then Elsa `2.2.0` (templates only).

### I60. Dashboard and workflow building over MCP (M)

- **Scope:** the amendment to [ADR 0018](../adr/0018-mcp-server-and-remote-ai-access.md):
  - Orchestrator: the `dashboard` tool group (get, card kinds, page and card tools, `save_dashboard`, versions and
    restore), the stored card catalog, dashboard versions with their REST routes, the `riot2/orchestrator/dashboard`
    notice, and `list_workflow_activities` and `get_workflow_activity`
    ([mcp.md](../contracts/mcp.md), [dashboard.md](../contracts/dashboard.md)).
  - UI: uploading the card catalog, the editor's history with restore, reloading on the notice (or asking when
    there are unsaved changes), the `dashboard` group on the AI access page.

  Depends on I56 (card kit) and I57. No Core change: the notice's topic is the orchestrator's own.
- **Done when:**
  - `DashboardMcpTests` pass: the catalog's checks and version rule, versions and restore, the cards' checks
    against the catalog and the templates, and the compact form.
  - `McpEndToEndTests.AnAssistantBuildsADashboardCardAndUndoesIt` passes: an MCP client adds a page and a card,
    a wrong card is refused with a reason, the notices are published, and a restore undoes the card.
  - The UI's catalog, store and access tests pass, and an open dashboard reloads after an assistant's change.
- **Release order:** Orchestrator `1.27.0` (it carries 1.25.0 and 1.26.0), then UI `1.14.0` (the UI uploads its catalog to an orchestrator that
  has the route; an older orchestrator just doesn't get it).

### I61. Site configuration and installer (M)

- **Scope:** [ADR 0020](../adr/0020-site-configuration-and-installer.md):
  - `deploy/install.sh` and `install.ps1`:
    - install a host from a site folder of plain settings and secret files;
    - compare the installed versions first;
    - back up, export and ask per category before an upgrade;
    - put secret files into volumes with `once` and `managed` rules;
    - restore the configuration while keeping the running Matter pairing;
    - import workflows and Grafana dashboards.

    Their shared logic is `deploy/installer/riot2site.py`. The template is `deploy/site-template/`.
    `install.ps1 -RemoteHost` (`deploy/installer/remote.ps1`) installs on a NAS from the site folder on a PC:
    it copies the host's folder there and runs `install.sh --plain` over SSH.
  - `compose.lan.yml`, `compose.lan.influx.yml` and `compose.lan.observability.yml`: static LAN addresses on an
    external qnet or macvlan network. Grafana's "Site" dashboard folder (`RIOT2_GRAFANA_SITE_DASHBOARDS`).
  - UI: `RIOT2_UI_PORT` ([env-vars.md](../contracts/env-vars.md#ui)).
  - The [site configuration](../guides/site-configuration.md) and
    [static LAN addresses](../guides/static-lan-addresses.md) guides.

  No service code or contract changes besides the UI's variable.
- **Done when:**
  - `installer/test_riot2site.py` passes.
  - `tools/installer-check` passes in `deploy-check.yml`: a fresh install, an up-to-date re-run, the export, a
    reconfiguration, a restore that keeps the Matter pairing, an upgrade, a refused downgrade, `install.ps1`,
    and `install.ps1 -RemoteHost` from a site folder on the "PC".
  - The UI's entrypoint tests pass with `RIOT2_UI_PORT`.
  - The maintainer's QNAP (qnet, static addresses), Raspberry Pi node and M5Dial run from the site folder.
- **Release order:** UI `1.15.0`, then the UI tag in `deploy/`. The installer and the compose files need no
  release; `compose.lan.yml` works with an older UI on port 8080.

### I62. Voice satellites over Wyoming (M)

- **Scope:** [ADR 0022](../adr/0022-voice-satellites.md): an Amazon Echo running echo-dot-assist's hassmic
  (`PROTO=wyoming`) becomes a voice assistant for RIoT2 ([voice-satellite.md](../guides/voice-satellite.md)):
  - Devices: the Voice satellite device (`VoiceSatellite`): a Wyoming client with reconnect and ping, the end of
    speech by level (`EndpointDetector`), speech to text (Wyoming, OpenAI-compatible) and text to speech (Wyoming,
    OpenAI-compatible, Google Cloud); report `state` and `transcript`, commands `speak` and `cancel`; a request
    without an answer ends quietly.
  - Elsa: the template `voice-assistant.json` (Trigger on the transcript, Run LLM with `ReadValues` and
    `SendCommands`, Output to Speak; an apology when the model fails).
  - `deploy/compose.voice.yml`: wyoming-faster-whisper and wyoming-piper, with their variables.

  Depends on I45 (async devices with typed options) and I55 (Run LLM). No Core, MQTT or configuration contract
  changes.
- **Done when:**
  - `VoiceEngineTests` and `VoiceSatelliteTests` pass: the Wyoming framing (UTF-8 text as hassmic reads it), the end
    of speech, WAV, each engine against a stand-in, and the device against a stand-in for hassmic (a request
    reported and answered, nothing said, no answer, cancel, a failing engine, reconnects, invalid parameters).
  - The template imports (`WorkflowTemplateTests`); `deploy-check.yml` validates `compose.voice.yml`.
  - The maintainer's Echo Dot 2 (RS03QR) answers a question about a value and switches a device, in Finnish and in
    English. Check on it whether `speak` plays while the Echo is idle (an announcement).
- **Release order:** Devices `2.3.0` (after `2.2.0` of I59), then Elsa `2.3.0` (templates only). `compose.voice.yml` needs
  no release.

### I63. Voice satellites over the ESPHome API (L)

- **Scope:** [ADR 0022](../adr/0022-voice-satellites.md): the Voice satellite device also speaks the ESPHome native
  API (`protocol` `esphome`; hassmic's default, TCP 26053):
  - Devices: the client (`Services/EspHome/`): protobuf, `Noise_NNpsk0_25519_ChaChaPoly_SHA256` (BouncyCastle), the
    framing. The device gives a satellite without a key its `encryptionKey`. The voice assistant messages: the
    microphone over the connection, the satellite's own end of a request, its abort. The reply and announcements are
    WAV files the satellite fetches from the node (`GET /api/voice/audio/{token}`, `nodeBaseUrl`). The Echo's
    entities as reports and commands: `volume`, `mute`, `doNotDisturb`, `light` (the light ring), `wakeWord`,
    `button`, `timerRinging`, `timer` and `stopRinging`. The time for the Echo's clock. The `state`, `transcript`,
    `speak` and `cancel` ids stay.
  - Several Echos arbitrate among themselves (hassmic, ESPHome mode); RIoT2 relays nothing. One Echo per node.

  Depends on I62. The new route is in [http-api-services.md](../contracts/http-api-services.md); no Core, MQTT or
  configuration contract changes.
- **Done when:**
  - `EspHomeTests` pass (protobuf, the Noise handshake against a reference vector, the framing) and
    `VoiceSatelliteEspHomeTests` pass against a stand-in for hassmic's ESPHome API: a request reported and its reply
    fetched, the satellite's own end, nothing said, an abort, announcements, entity states and commands, the wake
    word, timers across a reconnect, the time, a key given and another key refused, invalid parameters.
  - The maintainer's Echo works in ESPHome mode with the I62 workflow unchanged, and two Echos on two nodes answer
    once.
- **Release order:** with I62 in Devices `2.3.0`.

### I64. EV charging cost ledger and report (M)

- **Scope:** [ADR 0023](../adr/0023-node-documents.md) and the
  [EV charging report guide](../guides/ev-charging-report.md): the cost of home charging sessions for an employer,
  per quarter-hour, with market-priced electricity:
  - Core `2.5.0`: `NodeDocument`, `NodeDocuments` (the `Data/documents` folder and its name rule) and the node URLs
    `ApiNodeDocumentsUrl` and `ApiNodeDocumentUrl`.
  - Node: `GET /api/node/documents` and `GET /api/node/documents/{name}`
    ([http-api-services.md](../contracts/http-api-services.md)).
  - Devices: DEFA Power's tariff (margin, flat or day/night transfer, electricity tax), the session ledger (each
    session's quarter-hours with frozen prices, monthly files, business or private), the commands `sessionUse`,
    `createReport` and `recalculate`, the reports `sessions`, `monthlyReport` and `sessionUse`, and the CSV and PDF
    reports. ElectricityPrice's `negativePriceVat`. Messaging's `mail` `attachments`.
  - Elsa: the templates `defa-power-prices.json` and `monthly-charging-report.json`.

  Depends on I58 (ElectricityPrice's `prices` series). Additive: with the tariff at its defaults (0) DEFA Power's costs
  are unchanged.
- **Done when:**
  - RIoT2.Tests' `NodeDocumentsTests` and the `node-documents.json` golden file, the Node's `DocumentEndpointTests`,
    and Devices' `DefaPowerTests` (the tariff, the ledger, long sessions, late prices, marking, the files, recalculation,
    bad input) pass.
  - `ActivityPackTests` runs the template's mail path and `WorkflowTemplateTests` imports it.
  - The maintainer's DEFA Power charger produces a month's report, and the mail with its CSV and PDF arrives.
- **Release order:** Core `2.5.0`; then Node `2.5.0` and Devices `2.3.0` together (the plugin needs a node on Core
  2.5.0); then Elsa `2.3.0` (template only).

### I65. Charging sessions card (S)

- **Scope:** the UI side of I64:
  - Orchestrator: `GET /api/nodes/{id}/documents` and `GET /api/nodes/{id}/documents/{name}`, which pass a node's
    documents on ([http-api.md](../contracts/http-api.md)).
  - UI: the dashboard card kind `charging`: the sessions of this and last month with a business/private toggle, the
    month's business totals, the report files and a create button.

  Depends on I64.
- **Done when:**
  - RIoT2.Tests' `NodeDocumentServiceTests` and the UI's card tests pass.
  - On the maintainer's dashboard a session is marked from the card and the month's PDF downloads.
- **Release order:** Orchestrator `1.28.0`, then UI `1.16.0` (an older orchestrator answers `404` for the files; the card still lists
  the sessions).

### I66. Device recovery (M)

- **Scope:**
  - Core `2.6.0`: `DeviceRecoveryService` restarts failed devices after configurable delays and gives up after the
    last one ([configuration.md](../contracts/configuration.md#automatic-retries-node-260));
    `DeviceStatus.recovery` and `DeviceConfiguration.retryDelaysSeconds`.
  - Node: `RIOT2_DEVICE_RETRY_DELAYS`.
  - Devices: Electricity Price, Water Consumption and DEFA Power report failures clearly and once.
  - Orchestrator and UI: the retries on the System page and in the device status, and the delays in the device editor.

  Depends on I45. Additive.
- **Done when:**
  - RIoT2.Tests' `DeviceRecoveryTests` and the `device-status-recovery.json` golden file pass.
  - On the maintainer's node a device whose API fails recovers by itself once the API is back.
- **Release order:** Core `2.6.0`; then Elsa `2.5.0` (its package is what the orchestrator's engine is built from) and
  Node `2.6.0` and Devices `2.4.0` together; then Orchestrator `1.29.0` and UI `1.17.0`. Released together with I67.

### I67. Health events, restart and system state (M)

- **Scope:** [ADR 0024](../adr/0024-device-recovery-health-and-restart.md):
  - Core `2.6.0`: `riot2/node/{id}/devices`, `ServiceLogEntry`, `LogBuffer`, the restart commands and capabilities.
  - Node: publishes the device states, `GET /api/node/logs`, handles the restart commands.
  - Orchestrator: events, logs and restart routes on the System page's API, and the `riot2-system-state` report.
  - UI: failures and recoveries, warnings and errors, and restart buttons on the System page.
  - Elsa: the template `system-health.json`.

  Depends on I66. Additive.
- **Done when:**
  - RIoT2.Tests' `DeviceEventLogTests` and `NodeHealthTests`, the Node's restart test and the end-to-end tests pass.
  - A failing device shows its events on the System page, a node restart from the page comes back, and the template
    sets a "System healthy" variable.
- **Release order:** with I66; Elsa `2.5.0` (also the Elsa 3.12.0 update) before Orchestrator `1.29.0`.

### I68. Firmware restart (S)

- **Scope:** RIoT2.Ard.Shared handles `system.restart`; M5Core2 and M5Dial `0.7.0` advertise `node-restart/1`.

  Depends on I67.
- **Done when:** both boards build, the host tests pass, and a board restarts from the System page.
- **Release order:** M5Core2 and M5Dial `0.7.0`, after I67's Orchestrator.

### I69. Remote UI and Mobile access (M)

- **Scope:** [ADR 0025](../adr/0025-remote-ui-access.md):
  - Core `2.7.0`: `ApiNodeDownloadUrl`.
  - Orchestrator: `GET /api/nodes/{id}/downloads/{name}` for a node's images.
  - UI: `/mqtt` proxy (`MQTT_WS_UPSTREAM`), `wss://` on https pages, legacy state-changing `GET`s refused from the
    internet, image cards through the orchestrator.
  - Mobile: the remote URL setting and choosing the address by probing the LAN.
  - `deploy/compose.ui-cloudflare.yml` and the [guide](../guides/remote-ui-access.md).

  Depends on I57. Additive.
- **Done when:**
  - RIoT2.Tests' `NodeDocumentServiceTests`, the UI's `entrypoint` tests and the Mobile's `RemoteAccessTests` pass.
  - On the maintainer's phone, away from home, the app signs in to Cloudflare Access, shows live values and a camera
    image, and runs a command; back home it uses the LAN address.
- **Release order:** Core `2.7.0`, Orchestrator `1.30.0`, UI `1.19.0`, then Mobile `1.4.0`.
