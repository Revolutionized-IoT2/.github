# 0023. Node documents: files that devices write, served by the node

- Status: Accepted
- Date: 2026-12-01
- Applies to: RIoT2.Core, RIoT2.Net.Node, RIoT2.Net.Devices, RIoT2.Net.Orchestrator, RIoT2.UI

## Context

The EV charging cost report ([I64](../increments/phase-4b.md#i64-ev-charging-cost-ledger-and-report-m)) is a CSV and
a PDF that a device writes once a month. The user downloads them from the dashboard, and a workflow mails them.
Until now a device had two ways to hand data out, and neither fits:

- **A report value.** Reports carry values, not files of tens of kilobytes. The orchestrator keeps the latest value
  in memory, and the InfluxDB and Prometheus connectors would store it.
- **A plugin's own controller.** The Devices plugin's `GET /api/download/{filename}` serves camera images from
  memory, with no listing and its own name rules. Each plugin would grow its own route, and the UI couldn't find them.

The UI reaches only the orchestrator (the UI image's `/api` proxy), so a node's files must also pass through it.

## Decision

- **One folder per node.** A node's documents are the files in `Data/documents`, on its data volume. Devices write
  there; nothing else is in it. Core 2.5.0 has the folder, the name rule and the content types in
  `RIoT2.Core.Utils.NodeDocuments`, so the node, plugins and the orchestrator check names the same way.
- **Plain names only.** A document's name is 1-128 ASCII letters, digits, `.`, `_` and `-`, starts with a letter or
  digit and has no `..`. `/`, `\` and `:` are refused on every OS (services run on Linux, tests also run on Windows).
  A raw id is never a file name: a device builds its names from validated parts.
- **The node serves them, read-only.** `GET /api/node/documents` lists them (`NodeDocument`: `name`, `size`,
  `modified`, `contentType`), and `GET /api/node/documents/{name}` downloads one. `GET` has no side effects. Writing
  and deleting stay with the devices.
- **The orchestrator passes them on.** `GET /api/nodes/{id}/documents[/{name}]` asks the online node and checks the
  name first; a file is at most 20 MB.
- **Mail attaches them by name.** The Messaging device's `mail` command takes `attachments`: document names, read
  from the folder, at most 10 MB together.
- **Anonymous, like the rest of the API** ([ADR 0002](0002-isolated-network-security-model.md)). The routes have the
  `Viewer` policy, so the optional security mode covers them when it is switched on
  ([ADR 0004](0004-optional-security-mode.md)).

## Consequences

- A device that writes files needs a node on Core 2.5.0. Node and plugin releases go together as before.
- Documents are kept until a device replaces them. The charging report writes one CSV and one PDF per month,
  about 100 KB a year. A device that writes more must remove its old files itself.
- The system backup (`deploy/backup.sh`) includes the documents with the node's data volume; the orchestrator's own
  backup doesn't.
- Personal data in documents (charging times) is readable by anyone on the network while the security mode is off,
  as report values already are.
