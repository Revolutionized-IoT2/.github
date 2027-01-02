# 0025. Remote UI and Mobile access through a Cloudflare Tunnel and Cloudflare Access

- Status: Accepted. Amends [0002](0002-isolated-network-security-model.md).
- Date: 2027-01-02
- Applies to: RIoT2.UI, RIoT2.Net.Orchestrator, RIoT2.Mobile, deploy/

## Context

The UI and the Mobile app worked only on the LAN. ADR 0002 keeps the APIs anonymous and names a VPN
for remote access. The user wants to use them away from home, without a VPN app, and must not let
anyone else in. The installation already runs a Cloudflare Tunnel (Netatmo's webhook and remote AI
access, [0018](0018-mcp-server-and-remote-ai-access.md)), and the optional security mode
([0004](0004-optional-security-mode.md)) is not implemented.

## Decision

- **Cloudflare Access is the login.** The UI is published on its own hostname behind an Access
  application that allows only named users. The tunnel route has **Protect with Access** on, so
  `cloudflared` also validates the token and refuses the request if the application is missing or
  wrong. The services stay anonymous: they add no login of their own.
- **Only the UI is published.** `deploy/compose.ui-cloudflare.yml` runs `cloudflared`, which reaches
  the UI's nginx. nginx already proxies `/api`, and now proxies `/mqtt` to the broker's WebSocket
  listener (`MQTT_WS_UPSTREAM`). The orchestrator, broker, node and other ports are not published.
- **LAN behaviour is unchanged.** On an `https:` page the UI connects to `wss://<host>/mqtt`;
  otherwise it connects to the broker's port 9001 as before.
- **State-changing `GET`s are refused from the internet.** nginx answers `405` to the deprecated
  aliases (backlog item 7) for requests with Cloudflare's `Cf-Connecting-Ip`, because a link could
  trigger them with the user's session.
- **Node images pass through the orchestrator** (`GET /api/nodes/{id}/downloads/{name}`, images
  only), because a browser on the internet can't load `http://<node>` URLs.
- **The Mobile app chooses the address.** It uses the LAN URL when the LAN answers
  `/api/security/info`, and the https remote URL otherwise.
- The tunnel connects outwards. ADR 0002's "no port forwarding" stays.

## Consequences

- Remote access needs a domain on Cloudflare and a Zero Trust organization (the free plan is
  enough). Cloudflare terminates TLS, so it can see the traffic, including the MQTT credentials the
  UI bundle contains.
- A user who passes Access has the same full rights as on the LAN: Access, its policy and its
  session length are the security boundary. The optional security mode (I49–I54) would add roles.
- A LAN address probe over http can be spoofed on a foreign network. The app sends no credentials
  to the LAN address, so such a page could at worst imitate the dashboard.
- Grafana, InfluxDB and Prometheus links, Matter commissioning and device account sign-ins stay
  LAN-only.

## Alternatives considered

- **Cloudflare WARP with a private network route:** nothing is published and nothing changes in the
  apps, but every device needs the WARP client running when away. Still a good choice for people
  who prefer a VPN.
- **A login in the orchestrator** (security mode, I49): more work, and needed only for several users
  or roles.
