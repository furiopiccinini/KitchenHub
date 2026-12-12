# KitchenHub

Local-first home hub for recipes, cooking mode, shopping lists, and (later) music.

- **Host:** always-on Mac running a FastAPI backend + SQLite  
- **Client:** touch-first Progressive Web App (Kindle Fire or any modern browser)  
- **Principle:** useful without Alexa, AI, or proprietary cloud services

## Status

Milestone **4 — Cucina + spesa** ready for daily use. Step-by-step cooking with client timers, shared shopping list with polling, add-from-recipe. UI in Italian; on the Fire use **Firefox**.

## Quick start (backend)

```bash
cd backend
python3.12 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp ../.env.example .env
mkdir -p data && alembic upgrade head
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

See [docs/setup-macos.md](docs/setup-macos.md) for host details.

## Quick start (frontend)

```bash
cd frontend
npm install
npm start
```

Open `http://<iMac-IP>:4200/` in Firefox on the Fire (backend must be running for the status indicator).

## Documentation

| Doc | Purpose |
| --- | --- |
| [KitchenHub_Project_Spec_for_Cursor.md](KitchenHub_Project_Spec_for_Cursor.md) | Full project brief |
| [docs/architecture.md](docs/architecture.md) | Initial architecture proposal |
| [docs/host-inventory.md](docs/host-inventory.md) | iMac / macOS inventory |
| [docs/kindle-fire-compatibility.md](docs/kindle-fire-compatibility.md) | Tablet browser survey |
| [docs/discovery-checklist.md](docs/discovery-checklist.md) | Gate checklist before coding |
| [docs/decisions/001-initial-stack.md](docs/decisions/001-initial-stack.md) | ADR: stack & packaging |

## Roadmap (summary)

0. Discovery (host + tablet)  
1. Backend skeleton (FastAPI, SQLite, tests, CI)  
2. Angular PWA shell  
3. Recipes + URL import review  
4. Cooking mode + shopping list → domestic MVP  
5–7. Music, Alexa/AI (optional), release polish  

## License

To be confirmed (MIT proposed).
