# Alexa integration — feasibility notes

Status: **not implemented**. Core KitchenHub works without Alexa.

## Desired voice commands

- “Aggiungi il latte alla lista KitchenHub”
- “Aggiungi due limoni alla spesa”
- “Leggi la lista della spesa”
- “Segna il latte come acquistato” (if interaction model allows)

## What must be true before coding a skill

| Gate | Notes |
| --- | --- |
| Amazon developer account | Required for Alexa Skills Kit |
| Italian locale | Verify Custom Skill support for it-IT intents used |
| HTTPS endpoint | Alexa cannot call plain `http://192.168.x.x` |
| Auth | Shared secret / account linking; never trust open LAN URLs from the Internet |
| Relay model | Prefer a small cloud relay or authenticated tunnel; do **not** port-forward FastAPI |
| Data model | Skill must mutate KitchenHub shopping lists only |

## Threat model (short)

- Exposing the iMac API to the Internet increases attack surface (SQLite wipe, SSRF import abuse, LAN pivoting).
- Logs and utterances may contain household data — keep retention minimal.
- Disable the skill path entirely when unset in config.

## Owner checklist

- [ ] Developer account ready
- [ ] Decide relay (Cloudflare Tunnel / small VPS / other) and monthly cost tolerance
- [ ] Confirm Echo devices + language
- [ ] Revisit this doc, then implement skill + signed webhook

Until then, use the PWA shopping list or the local assistant confirm flow.
