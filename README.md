# KitchenHub

Local-first home hub for recipes, cooking mode, shopping lists, and internet radio.

- **Host:** always-on Mac running a FastAPI backend + SQLite  
- **Client:** touch-first Progressive Web App (Kindle Fire or any modern browser)  
- **Principle:** useful without Alexa, AI, or proprietary cloud services

## Status

Domestic MVP + radio are usable on the LAN. Release polish (MIT, backup, launchd) is in place. Milestone 6 starts with a **local assistant** (confirm-before-write); Alexa/cloud LLM stay optional and off by default.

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
| [docs/architecture.md](docs/architecture.md) | Architecture |
| [docs/api.md](docs/api.md) | API overview |
| [docs/setup-macos.md](docs/setup-macos.md) | Host setup |
| [docs/backup-restore.md](docs/backup-restore.md) | Backup / restore |
| [docs/host-inventory.md](docs/host-inventory.md) | iMac inventory |
| [docs/kindle-fire-compatibility.md](docs/kindle-fire-compatibility.md) | Tablet browser notes |
| [docs/decisions/](docs/decisions/) | Architecture decision records |
| [CONTRIBUTING.md](CONTRIBUTING.md) | Contribution guide |

## Roadmap (summary)

0. Discovery  
1. Backend skeleton  
2. Angular PWA shell  
3. Recipes + URL import  
4. Cooking mode + shopping list  
5. Music (radio/stream)  
6. Alexa / AI (optional)  
7. Release 1.0 polish & GitHub release  

## License

[MIT](LICENSE)
