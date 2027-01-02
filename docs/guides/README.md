# Guides

Applies to: people installing, running, operating and extending RIoT2. Contract references (variables,
ports, APIs) are in [../contracts/](../contracts/). The design is described in
[../architecture/](../architecture/overview.md).

| Guide | Use it to |
|---|---|
| [getting-started.md](getting-started.md) | Install broker, orchestrator, Elsa, UI and a node on one Docker host with Docker Compose |
| [site-configuration.md](site-configuration.md) | Keep each host's settings, secret files, configuration and workflows in a site folder on your PC, and install or upgrade a host with one command, also on a NAS over SSH (`install.ps1`, `install.sh`) |
| [static-lan-addresses.md](static-lan-addresses.md) | Give the services their own LAN addresses (QNAP Container Station, macvlan) instead of the host's ports |
| [first-configuration.md](first-configuration.md) | Configure your first node in the UI, test a webhook, create a variable |
| [deployment.md](deployment.md) | Raspberry Pi and ESP32 nodes, InfluxDB/Grafana, metrics, mobile app, Matter, several hosts, operations |
| [automation.md](automation.md) | Build automations on the UI's Workflows page: the RIoT activities, schedules and sunrise/sunset, Run LLM, the workflow templates |
| [remote-ui-access.md](remote-ui-access.md) | Use the UI and the Mobile app away from home through a Cloudflare Tunnel behind a Cloudflare Access login |
| [remote-ai-access.md](remote-ai-access.md) | Let AI assistants (Claude, ChatGPT, VS Code) use RIoT2 through MCP, on the LAN or from the internet with Cloudflare |
| [netatmo.md](netatmo.md) | Connect Netatmo cameras, alarms and weather stations from the UI, and receive their events through a Cloudflare Tunnel |
| [google-cast.md](google-cast.md) | Make voice announcements on Google Home and other Cast speakers from workflows ("Sauna is ready") |
| [voice-satellite.md](voice-satellite.md) | Talk to RIoT2 through an Amazon Echo running echo-dot-assist: speech to text, a workflow's answer, speech back |
| [security.md](security.md) | Understand the security model, and what to do on an isolated network |
| [backup-and-restore.md](backup-and-restore.md) | Back up and restore the configuration (UI, API, schedule) or the whole install (host scripts) |
| [plugin-authoring.md](plugin-authoring.md) | Write, test, pack and install a device plugin (`dotnet new riot2-plugin`) |
| [upgrading.md](upgrading.md) | Update images safely; breaking changes per release ([upgrading-1.9-to-1.14.md](upgrading-1.9-to-1.14.md) and [upgrading-older.md](upgrading-older.md) for older releases) |

Every guide uses placeholders such as `<host>`, `<mqtt-user>` and `<node-guid>`. Never paste
real credentials into documentation.
