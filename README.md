# KitchenHub

Local-first home hub for recipes, cooking mode, shopping lists, and internet radio.

- **Host:** always-on Mac running a FastAPI backend + SQLite  
- **Client:** touch-first Progressive Web App (tablet / phone / desktop browser)  
- **Principle:** useful without Alexa, AI, or proprietary cloud services

## Status

**v0.1.0** — public MVP. Domestic features + radio + local assistant. Alexa/cloud LLM remain optional and off by default.

## Screenshots

| Home | Recipes |
| --- | --- |
| ![Home](docs/screenshots/home.png) | ![Recipes](docs/screenshots/recipes.png) |

| Cooking | Shopping |
| --- | --- |
| ![Cooking](docs/screenshots/cooking.png) | ![Shopping](docs/screenshots/shopping.png) |

| Music |
| --- |
| ![Music](docs/screenshots/music.png) |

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

See [docs/setup-macos.md](docs/setup-macos.md) for host details and launchd.

## Quick start (frontend)

```bash
cd frontend
npm install
npm start
```

Open `http://<host-ip>:4200/` from a device on the same LAN (Firefox recommended on Fire tablets).

## Documentation

| Doc | Purpose |
| --- | --- |
| [KitchenHub_Project_Spec_for_Cursor.md](KitchenHub_Project_Spec_for_Cursor.md) | Full project brief |
| [docs/architecture.md](docs/architecture.md) | Architecture |
| [docs/api.md](docs/api.md) | API overview |
| [docs/setup-macos.md](docs/setup-macos.md) | Host setup |
| [docs/network-options.md](docs/network-options.md) | LAN networking alternatives |
| [docs/backup-restore.md](docs/backup-restore.md) | Backup / restore |
| [docs/release-notes-v0.1.0.md](docs/release-notes-v0.1.0.md) | v0.1.0 notes |
| [docs/decisions/](docs/decisions/) | Architecture decision records |
| [CONTRIBUTING.md](CONTRIBUTING.md) | Contribution guide |

## Roadmap (summary)

0–5. Discovery → MVP domestico + radio  
6. Assistente locale (Alexa/cloud LLM opzionali)  
7. Release pubblica `v0.1.0`

## License

[MIT](LICENSE)
