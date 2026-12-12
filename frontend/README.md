# KitchenHub frontend

Angular 19 PWA (Italian UI). Primary tablet client: **Firefox** on the Kindle Fire.

## Setup

```bash
cd frontend
npm install
```

## Develop on the LAN

Start the backend on port 8000, then:

```bash
npm start
```

- Local: http://127.0.0.1:4200/
- From Fire / phone: `http://<iMac-LAN-IP>:4200/`
- `/health` and `/api/*` are proxied to the FastAPI backend

## Build

```bash
npm run build
```

Output: `dist/frontend/`

## Tests

```bash
npm test
```

Requires Chrome/Chromium for Karma headless.
