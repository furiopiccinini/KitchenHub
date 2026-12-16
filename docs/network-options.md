# LAN networking options for KitchenHub

KitchenHub is designed for the home LAN. Do **not** expose FastAPI to the public Internet.

## Options (pick one)

### A. Reserved DHCP IP (recommended baseline)

1. In the router, reserve a fixed IP for the iMac (and optionally the Fire tablet MAC).
2. Open the PWA as `http://192.168.x.y:4200/` (dev) or the port you use for the static build.
3. Pros: simple, works with any client. Cons: IP can still change if the reservation is removed.

### B. mDNS / Bonjour (`kitchenhub.local`)

1. Confirm Bonjour works on your LAN (many consumer routers do).
2. From a client: `ping kitchenhub.local` or open `http://kitchenhub.local:8000/health`.
3. Pros: memorable name. Cons: some Android/Fire stacks resolve `.local` poorly; fall back to the IP.

### C. Ethernet for the always-on host

1. Plug the iMac into Ethernet; keep Wi‑Fi for the tablet only.
2. Pros: more stable for a 24/7 server. Cons: requires a free LAN port / cable run.

### D. Local reverse proxy + friendly hostname (later)

1. Optional Caddy/nginx on the Mac serving the built PWA and proxying `/api` + `/health`.
2. Single origin (e.g. `http://kitchenhub.local/`) avoids CORS and port juggling.
3. Pros: cleaner clients. Cons: extra host config; still LAN-only.

### E. Remote access (only if you truly need it)

Prefer a private VPN into the LAN (WireGuard/Tailscale) over port-forwarding.
Never open port 8000/4200 on the router without authentication and a threat review.

## Current discovery snapshot

- iMac was on Wi‑Fi at discovery (`192.168.1.117`); Ethernet present but inactive.
- Fire tablet MAC is known for DHCP reservation (see `kindle-fire-compatibility.md`).
