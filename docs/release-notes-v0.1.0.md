# KitchenHub v0.1.0

First public MVP release of the local-first kitchen hub.

## Highlights

- FastAPI + SQLite backend on macOS (Python 3.12), no Docker required
- Angular PWA (Italian UI): Home, Recipes, Cooking mode, Shopping, Music, local Assistant
- Recipe CRUD, Schema.org URL import with review, favorites
- Cooking step-by-step with client timers and Wake Lock when available
- Shared shopping list with polling and add-from-recipe
- Internet radio / custom stream controller (HTML5 audio on the client)
- Local assistant tools with confirm-before-write; Alexa/cloud LLM off by default
- MIT license, backup/restore scripts, macOS launchd helpers, CI

## Verified for this release

- Backup/restore scripts smoke-tested (`sqlite3 .backup` + restore to a throwaway DB)
- Client smoke test reported OK on iPad over the LAN
- Automated tests: backend pytest + frontend Karma + production build (CI)

## Not in v0.1.0

- Alexa Custom Skill (see `docs/alexa-feasibility.md`)
- Cloud LLM providers
- Navidrome / Spotify deep integration
- Public Internet exposure (LAN-only by design)

## Upgrade notes

```bash
cd backend && source .venv/bin/activate
alembic upgrade head
```
