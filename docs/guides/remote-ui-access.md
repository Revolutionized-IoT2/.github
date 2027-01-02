# Using RIoT2 away from home

Applies to: people who want the UI and the Mobile app from the internet. UI 1.19.0, Orchestrator
1.30.0 and Mobile 1.4.0 or later. The decision is [ADR 0025](../adr/0025-remote-ui-access.md).

A Cloudflare Tunnel connects your network outwards to Cloudflare, so nothing is forwarded on your
router. A public hostname leads through the tunnel to the UI only, and **Cloudflare Access** asks
you to sign in first. Anyone who gets past that login has full control of your home, so allow only
your own address.

You need a domain on Cloudflare and a Zero Trust organization (the free plan is enough). The
[remote AI access](remote-ai-access.md) and [Netatmo](netatmo.md) tunnels can be the same tunnel.

## Set up Cloudflare

Do the steps in this order, so the UI is never published without a login.

1. **Login method.** In **Zero Trust > Integrations > Identity providers**, make sure **One-time
   PIN** is on. It works inside the Mobile app; Google's sign-in refuses app web views.
2. **Access application.** In **Zero Trust > Access controls > Applications**, add a
   **self-hosted** application for the hostname, for example `home.<your-domain>`:
   - Policy **Allow**, include **Emails** = your own address only. No other policies, and no
     **Bypass**.
   - Session duration: for example 1 month, so the app doesn't ask again every day.
   - Under the cookie settings: **HttpOnly** on, **SameSite** `Lax`.
3. **Tunnel.** In **Zero Trust > Networks > Tunnels**, use your tunnel or create a Cloudflared one
   and copy its token. Add a public hostname `home.<your-domain>` with the service **HTTP**
   `ui:8080`, or `ui:80` with [static LAN addresses](static-lan-addresses.md)
   (`compose.lan.yml`).
4. In that hostname's **Additional application settings > Access**, turn **Protect with Access** on
   and choose the application. `cloudflared` then refuses any request without a valid token, even
   if the application is later changed.

Never add a public hostname for the orchestrator (port 8080), the broker (1883, 9001) or the node.

## Start it

In `deploy/.env`, set `CLOUDFLARE_TUNNEL_TOKEN`, and either start with the overlay:

```powershell
docker compose -f docker-compose.yml -f compose.ui-cloudflare.yml up -d --wait
```

or add `compose.ui-cloudflare.yml` to `COMPOSE_FILE` (in a
[site folder](site-configuration.md), `hosts/<host>/deploy.env`) and run the installer.

## Check it

- In a private browser window, away from your Wi-Fi, `https://home.<your-domain>` shows the
  Cloudflare login, not the dashboard. After signing in, the dashboard updates live.
- `curl.exe -sI https://home.<your-domain>/api/nodes` answers with a redirect to
  `<team>.cloudflareaccess.com`, never with `200`.
- Stop `cloudflared`: the public address must stop working, and the LAN address keeps working.

## The Mobile app

In **Settings**, keep the LAN address as the **Controller URL** and set **Remote URL** to
`https://home.<your-domain>`. It opens the same page as the controller URL.

- At home the app uses the LAN address; when `/api/security/info` doesn't answer there within two
  seconds, it uses the remote one. It checks again when the network changes and when you return to
  the app.
- The first time away, sign in with the one-time PIN. Switching to your mail app and back keeps the
  page.
- When the Access session expires, tap **Refresh** to sign in again.
- Push notifications already work anywhere. A notification that links to the LAN address opens
  through the remote one when you're away.

## What stays on the LAN

- The menu's Grafana, InfluxDB and Prometheus links.
- Matter commissioning, and "Connect to <provider>" device sign-ins.
- Image cards that show a URL other than a node's own download (for example a camera's address).

## Lose a phone

In **Zero Trust > My Team > Users**, revoke your user's sessions, and change the e-mail account's
password: the one-time PIN goes there.
