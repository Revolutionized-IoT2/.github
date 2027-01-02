# deploy

Applies to: installing and running RIoT2 with Docker Compose. Step-by-step guide:
[getting-started.md](../docs/guides/getting-started.md). Variables:
[env-vars.md](../docs/contracts/env-vars.md#compose-install-deploy).

```bash
cp .env.example .env    # set RIOT2_HOST and RIOT2_MQTT_PASSWORD
docker compose up -d --wait
```

| File | Use |
|---|---|
| `docker-compose.yml` | Mosquitto, orchestrator (which runs the workflows) and UI; the node with `--profile node`, and the separate Elsa workflow host with `--profile remote-workflows` and `RIOT2_WORKFLOW_MODE=remote` ([ADR 0016](../docs/adr/0016-integrated-workflows-and-llm.md)) |
| `compose.influx.yml` | Adds InfluxDB, Grafana and the InfluxDB connector ([deployment.md](../docs/guides/deployment.md#time-series-storage-influxdb-and-grafana)) |
| `compose.observability.yml` | Adds the OpenTelemetry Collector, Prometheus and Grafana with the RIoT2 system dashboard ([deployment.md](../docs/guides/deployment.md#metrics-prometheus-and-grafana)) |
| `compose.homeassistant.yml` | Adds the Home Assistant connector ([deployment.md](../docs/guides/deployment.md#home-assistant)) |
| `compose.voice.yml` | Adds local speech to text (wyoming-faster-whisper) and text to speech (wyoming-piper) for voice satellites; also runs alone on another host ([voice-satellite.md](../docs/guides/voice-satellite.md)) |
| `compose.matter.yml` | Puts the orchestrator on the host network for the Matter bridge ([deployment.md](../docs/guides/deployment.md#matter-apple-home-google-home-amazon-alexa)) |
| `compose.mcp-cloudflare.yml` | Lets ChatGPT and Claude reach the orchestrator's MCP server from the internet through a Cloudflare Tunnel and Cloudflare Access ([remote-ai-access.md](../docs/guides/remote-ai-access.md)) |
| `compose.ui-cloudflare.yml` | The UI and Mobile app away from home, through a Cloudflare Tunnel behind a Cloudflare Access login ([remote-ui-access.md](../docs/guides/remote-ui-access.md)) |
| `compose.node-raspi.yml` | A node on a Raspberry Pi, run on the Pi itself ([deployment.md](../docs/guides/deployment.md#raspberry-pi-node)) |
| `compose.lan.yml`, `compose.lan.influx.yml`, `compose.lan.observability.yml` | Give the services static addresses of their own on the LAN (QNAP qnet or macvlan) instead of the host's ports ([static-lan-addresses.md](../docs/guides/static-lan-addresses.md)) |
| `install.sh` (`install.ps1` for PowerShell), `installer/` | Install, upgrade or reconfigure a host from a site folder of settings and secret files; it checks the installed versions first. `install.ps1 -RemoteHost` does it on a NAS from the site folder on a PC ([site-configuration.md](../docs/guides/site-configuration.md)) |
| `site-template/` | The starting point of a site folder |
| `.env.example` | Every variable the compose files read; copy it to `.env` |
| `backup.sh`, `restore.sh` (`.ps1` for PowerShell) | Back up and restore every volume, InfluxDB, `.env` and `plugins/` ([backup-and-restore.md](../docs/guides/backup-and-restore.md)) |
| `mosquitto/` | Broker configuration, and `start.sh`, which creates the broker account from `.env` |
| `grafana/datasources/` | Grafana's InfluxDB and Prometheus data sources |
| `grafana/dashboards/` | The RIoT2 system dashboard; its metrics are in [metrics.md](../docs/contracts/metrics.md) |
| `grafana/site-dashboards/`, `grafana/site-dashboards.yml` | The installation's own dashboards, in Grafana's "Site" folder (`RIOT2_GRAFANA_SITE_DASHBOARDS`) |
| `otel-collector/`, `prometheus/` | Collector and Prometheus configuration for `compose.observability.yml` |

- Images are pinned to release tags. An upgrade is a new tag here, so read
  [upgrading.md](../docs/guides/upgrading.md) before `git pull`. Each release opens a pull request
  that moves its tag; the deploy check starts the stack with it before it is merged.
- `.env`, `plugins/`, `backups/`, `docker-compose.override.yml`, `grafana/site-dashboards/`, the
  installer's `.riot2-install.json` and `.env.bak` are local to an installation and ignored by git.
- [deploy-check.yml](../.github/workflows/deploy-check.yml) validates the files and starts the
  stack on every change here; [nightly-smoke.yml](../.github/workflows/nightly-smoke.yml) starts the
  released stack every night and opens a `nightly-smoke` issue when a health check fails. docs-check fails if `.env.example` and the compose files disagree.
