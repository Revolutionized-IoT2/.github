# 0024. Device recovery, health events and restarts

- Status: Accepted
- Date: 2027-01-01
- Applies to: RIoT2.Core, RIoT2.Net.Node, RIoT2.Net.Orchestrator, RIoT2.UI, RIoT2.Ard.Shared

## Context

A device whose API failed once stayed in `Error` until someone restarted the node. Errors were only in the log
files, nobody was told when a device stopped, and nothing could be restarted from the UI.

## Decision

- **The node retries.** It restarts a failed device after configurable delays (default 1, 2, 5, 15 and 30 minutes)
  and then gives up. The orchestrator doesn't drive retries: a node must recover while the orchestrator is down.
- **Device states are retained on MQTT** (`riot2/node/{id}/devices`), so the orchestrator learns of changes without
  polling. It derives events and keeps them in memory, like the node history (I46).
- **Logs are kept in memory** (the last 200 distinct warnings and errors per service) and served over HTTP. Values
  of secret device parameters are redacted.
- **Restarts are plain commands** without a `correlationId`, so the outbox never redelivers them; a redelivered node
  restart would loop. The node restarts by stopping its host; the container's restart policy starts it.
- **The system state is a report** of the orchestrator, so workflows, the dashboard and connectors need no new
  concept.

## Consequences

- A node run without a supervisor stays stopped after a restart.
- Events and logs start over when a service restarts.
- Firmware nodes restart on request but have no device states or logs.
