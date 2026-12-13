# Setup on macOS (iMac host)

Target: macOS Monterey 12.x, **Python 3.12**, native install (no Docker for MVP).

## Prerequisites

- Homebrew (optional but used here for Python 3.12)
- Git
- Node.js 20+ (for frontend Milestone 2)
- `sqlite3` CLI (ships with macOS)

```bash
brew install python@3.12
python3.12 --version
```

## Backend

```bash
cd backend
python3.12 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp ../.env.example .env
mkdir -p data
alembic upgrade head
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Open from another device on the LAN: `http://<imac-ip>:8000/health`.

## Data directory (production-style)

```bash
sudo mkdir -p /Users/Shared/KitchenHub/{data,media/recipes,media/music,backups,logs}
sudo chown -R "$(whoami):staff" /Users/Shared/KitchenHub
```

Then set in `.env`:

```bash
DATABASE_URL=sqlite:////Users/Shared/KitchenHub/data/kitchenhub.db
```

Run migrations again after pointing to the shared DB.

## Frontend

```bash
cd frontend
npm install
npm start
```

Dev server listens on `0.0.0.0:4200` and proxies `/health` + `/api` to the backend on port 8000.

For a static production build:

```bash
cd frontend
npm run build
```

Serve `frontend/dist/frontend/browser` (or the Angular output folder) behind any static file server on the LAN later; during development `ng serve` is enough.

## Always-on backend (launchd)

See `infrastructure/macos/README.md`.

## Backup / restore

See `docs/backup-restore.md`.

```bash
./infrastructure/backup/backup-db.sh
```

## Kindle Fire

USB to the Mac is **not required**.

1. Install **Firefox** from the Amazon Appstore (preferred over Silk).
2. Join the same Wi‑Fi as the iMac.
3. Open `http://<iMac-IP>:4200/` in Firefox.
