# 0002. Isolated single-user network security model

- Status: Accepted. Amended by [0016](0016-integrated-workflows-and-llm.md): Elsa Studio and its login are gone (Elsa 2.0.0). Amended by [0018](0018-mcp-server-and-remote-ai-access.md): the MCP server's remote listener may be reached from the internet through a tunnel, and always validates a token. Amended by [0025](0025-remote-ui-access.md): the UI may be reached through a tunnel behind a Cloudflare Access login.
- Date: 2026-10-03 (records an existing decision)
- Applies to: Orchestrator, Node, UI, Elsa, connectors, firmware, MQTT broker

## Context

RIoT2 targets a home or lab network with one user. Adding login, roles and TLS everywhere would
make the system much harder to install and run, for little benefit in that setting.

## Decision

- The orchestrator REST API, the node webhook/download endpoints and the UI are anonymous. CORS is
  permissive. MQTT is plain text, and the browser connects to MQTT directly.
- Mandatory authentication must not be added. Optional hardening is planned as one switch,
  `RIOT2_SECURITY_MODE=off|audit|on`, default `off` ([A1](../architecture/target.md#a1-optional-security-mode), [design 7.5](../design/security-mode.md)).
- New code must stay easy to protect later:
  - No state changes in `GET` handlers.
  - No ad-hoc per-endpoint authentication.
  - Validate every input, because requests are not trusted to be well-formed.
- Still required now:
  - Container images must not contain credentials, IDs or IPs.
  - Containers run as non-root where possible.
  - Persisted ids must not be used as raw paths (path traversal).
  - JSON type binding stays restricted.
  - Elsa Studio keeps its own login and requires `ELSA_IDENTITY_SIGNING_KEY` in Production.

## Consequences

- Operators must keep the network isolated: no port forwarding, and a VPN for remote access.
- Device parameters stored by the orchestrator can contain third-party secrets. `StoredObjects`
  content must never be committed.
- Some legacy endpoints change state on `GET`. They are listed in
  [http-api.md](../contracts/http-api.md) and must not be copied.
- An authenticating reverse proxy and per-client Mosquitto accounts are the interim hardening
  options.

## Alternatives considered

Mandatory authentication from the start. Rejected: it adds setup cost for the main use case and
is better delivered as the optional mode above.
