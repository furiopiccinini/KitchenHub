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

## Recipes API (Milestone 3)

- `GET/POST /api/v1/recipes`
- `GET/PUT/DELETE /api/v1/recipes/{id}`
- `POST /api/v1/recipes/import-url` → preview only (review, then `POST /recipes`)
- `POST /api/v1/recipes/{id}/duplicate`
- `PATCH /api/v1/recipes/{id}/favorite`
- `GET /api/v1/ingredients/search?q=`

### Shopping API (Milestone 4)

- `GET/POST /api/v1/shopping-lists`
- `GET/POST /api/v1/shopping-lists/{id}/items`
- `PATCH/DELETE /api/v1/shopping-items/{id}`
- `POST /api/v1/shopping-lists/{id}/from-recipe/{recipe_id}`

### Music API (Milestone 5)

- `GET /api/v1/music/status`
- `GET /api/v1/music/providers`
- `GET/POST /api/v1/music/stations`
- `POST /api/v1/music/play|pause|next`

Playback audio runs in the browser; the API stores shared station + play state.

### Assistant API (Milestone 6 local)

- `GET /api/v1/assistant/status`
- `POST /api/v1/assistant/ask`
- `POST /api/v1/assistant/confirm` (required for mutations)

After pulling migrations: `alembic upgrade head`.

## Notes

- Domain logic stays in `app/services/`.
- Do not commit SQLite files or `.env`.
- Household data directory for production: `/Users/Shared/KitchenHub/`.
