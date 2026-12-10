# KitchenHub backend

FastAPI application for KitchenHub (Python **3.12**).

## Setup

```bash
cd backend
python3.12 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp ../.env.example .env
mkdir -p data
alembic upgrade head
```

## Run

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

- Health: `GET /health` and `GET /api/v1/health`
- OpenAPI docs (development): `GET /docs`

## Tests

```bash
pytest
```

## Notes

- Domain logic stays in `app/services/` (added as features land).
- Do not commit SQLite files or `.env`.
- Household data directory for production: `/Users/Shared/KitchenHub/`.
