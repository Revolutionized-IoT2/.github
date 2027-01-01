# Upgrading from Orchestrator 1.14 to 1.18

Applies to: operators upgrading past Orchestrator 1.15.0 to 1.18.0, Node 1.13.0 to 1.15.0 or connector 1.7.0 to
1.10.0. Newer releases: [upgrading.md](upgrading.md); older: [upgrading-1.9-to-1.14.md](upgrading-1.9-to-1.14.md).

## Mobile quick hardening (RIoT2.Mobile 1.1.0)

Install the new APK over the old one; no server changes
([I44](../increments/phase-3-4.md#i44-mobile-quick-hardening-s)). On first use the app moves the
beacon key from plain settings to encrypted storage. If the beacon stops after the update, enter
the key again in Settings. A restored phone backup never carries the key.

## Matter completion (Orchestrator 1.18.0)

No port, user, volume, variable or JSON changes ([I43](../increments/phase-3-4.md#i43-matter-completion-m)); only Matter users notice it.

- A bridged endpoint now always keeps its endpoint id. If the bridge earlier gave a device another
  device's id (a device added while another was out of the configuration, then a restart), the
  controller app may still show the wrong name or room for it: remove and re-add that device in the app.
- Bindings written by a Matter controller now open connections to their targets (through mDNS), so the
  orchestrator may contact devices it only listed before.

## Wiegand peripheral (M5Core2 and M5Dial 0.6.0)

Flash over OTA as before; no setting changes
([I42](../increments/phase-3-4.md#i42-wiegand-peripheral-s)). The boards offer a new *Wiegand Reader* peripheral template; nothing changes until a
configuration adds it.

## Async-first plugins (Node 1.15.0, Devices 1.7.0, RasPi.Devices 1.6.0)

No port, user, volume, variable, JSON or behaviour changes
([I41](../increments/phase-3-4.md#i41-async-first-plugins-and-the-plugin-template-m)). **Update the node to 1.15.0 before installing
Devices 1.7.0 or RasPi.Devices 1.6.0**, which are built on Core 1.23.0; an older node refuses them
and keeps its plugins. Older plugins keep working on Node 1.15.0.

Plugin authors: on Core 1.23.0 the synchronous members of `AsyncDeviceBase` throw instead of
blocking. Remove `public void ExecuteCommand` shims (CS0114), or mark them `override`, and call
devices in tests through their async members or `DeviceCalls`. New plugins start with
`dotnet new riot2-plugin` ([plugin-authoring.md](plugin-authoring.md)).

## Connectors in the UI and the Prometheus exporter (Orchestrator 1.17.0, UI 1.9.0, connector 1.10.0, exporter 1.0.0)

No port, user or volume changes for the existing services ([I39](../increments/phase-3-4.md#i39-connectors-in-the-ui-and-a-prometheus-exporter-m)).

- Update the orchestrator and the UI together: the UI's connector list reads
  `GET /api/v2/connectors`; against an older orchestrator it stays empty.
- The InfluxDB connector announces itself as a connector (`nodeType` 4) named `InfluxDB`
  (`RIOT2_CONNECTOR_NAME` changes it). Compose sets `RIOT2_CONNECTOR_URL`; without compose, set it
  to a URL the orchestrator reaches, or the UI shows the connector without its health.
- `compose.observability.yml` adds the `prometheus-exporter` service (image
  `riot2-prometheus-exporter`), a Prometheus job `riot2-values` and the **RIoT2 values** dashboard.
  `git pull` in `deploy/` brings them; new optional `.env` settings:
  `RIOT2_PROMETHEUS_MAX_AGE_MINUTES` and `RIOT2_PROMETHEUS_EXPORTER_API_KEY`.
- `riot2_nodes_online` gains `type="connector"`.

## Connector spool (connector 1.9.0)

The connector keeps messages on disk while InfluxDB is down ([I38](../increments/phase-3-4.md#i38-connector-spool-m)).
No port or user changes; the line protocol is unchanged.

- New volume: the spool is in `/app/Data/spool`. `git pull` in `deploy/` brings the
  `influxdb-connector-data` volume; without the compose install, mount `/app/Data` (writable by
  UID 1654), or the spool is lost when the container is recreated.
- New variables, all optional: `RIOT2_CONNECTOR_SPOOL` (default `true`),
  `RIOT2_CONNECTOR_SPOOL_MAX_MB` (100) and `RIOT2_CONNECTOR_SPOOL_MAX_AGE_DAYS` (7). Add them to
  `deploy/.env` only to change the defaults.
- Batches InfluxDB refuses (400, 413, 422) are kept in `/app/Data/spool/dead-letter.jsonl`
  instead of dropped.
- `/health` now answers 503 while MQTT is disconnected, and reports InfluxDB and the spool;
  `/healthz` is unchanged. New metrics: `riot2_connector_spool_depth`,
  `riot2_connector_spool_bytes` and `riot2_connector_spool_dropped_total`.

## Connector SDK (connector 1.8.0)

No port, user, volume or variable changes ([I37](../increments/phase-3-4.md#i37-connector-sdk-m)); the
line protocol in InfluxDB is unchanged.

- Writes are batched (up to 100 messages, or after 1 s). A failed write is retried with backoff
  instead of dropped; reports received before the orchestrator's templates are written once
  they arrive.
- Commands (`RIOT2_HANDLE_COMMANDS=true`) are stamped with the time the connector received them.
- `riot2_connector_writes_total` counts messages with `outcome` `written`, `retried`, `rejected`
  or `discarded` (no longer points with `failed`), and `ignored` messages are counted when they
  are written. Update alerts that used `outcome="failed"`.

## Sync and command status (Orchestrator 1.16.0, Elsa 1.9.0, UI 1.8.0)

No port, user, volume, variable or JSON changes
([I36](../increments/phase-3-4.md#i36-sync-and-command-status-in-the-ui-m)). Update the
orchestrator first: UI 1.8.0 needs its `GET /api/v2/nodes/sync` (with an older orchestrator the
Configuration column shows "unknown" and re-apply fails).

- The Configure page shows each node's configuration sync and re-applies it; "delivery queue"
  shows the outbox. Dashboard buttons and switches show whether their command ran.
- The UI sends commands with `POST /api/v2/commands`; `POST /api/command/execute` still works for
  other callers.
- Elsa has "RIoT Command with confirmation"; existing workflows are unchanged.
- Elsa's image carries the patched ASP.NET Core 10.0.14 WebAssembly and SignalR packages.

## Security seams (Orchestrator 1.15.0, Node 1.13.0, Elsa 1.8.0, connector 1.7.0, UI 1.7.0)

No port, user, volume or JSON changes, and nothing is enforced
([I34](../increments/phase-2.md#i34-security-seams-with-the-mode-fixed-at-off-m)); update in any order.

- New optional variables ([env-vars.md](../contracts/env-vars.md#shared-variables)):
  `RIOT2_SECURITY_MODE` accepts only `off` yet (`audit` or `on` stops the start), `RIOT2_API_KEY`
  is sent to the other services, and `RIOT2_MQTT_TLS`/`RIOT2_MQTT_CA_FILE` connect to a TLS broker.
- The compose UI gets `ORCHESTRATOR_UPSTREAM=http://orchestrator:8080`: the browser calls the API
  through the UI's origin. Without it (`docker run`) the UI calls the orchestrator directly, as before.
- The plugin URL check reports the HTTP error instead of `Error in Web.GetHeaders`.
