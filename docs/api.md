# KitchenHub API overview

Base URL (LAN): `http://<host>:8000`  
Versioned prefix: `/api/v1`  
Interactive docs (development): `/docs`

## Health

| Method | Path | Notes |
| --- | --- | --- |
| GET | `/health` | Ops health + DB ping |
| GET | `/api/v1/health` | Same payload under versioned API |

## Recipes

| Method | Path |
| --- | --- |
| GET | `/api/v1/recipes` |
| POST | `/api/v1/recipes` |
| GET | `/api/v1/recipes/{id}` |
| PUT | `/api/v1/recipes/{id}` |
| DELETE | `/api/v1/recipes/{id}` |
| POST | `/api/v1/recipes/import-url` |
| POST | `/api/v1/recipes/{id}/duplicate` |
| PATCH | `/api/v1/recipes/{id}/favorite` |
| GET | `/api/v1/ingredients/search?q=` |

`import-url` returns a **preview only**. Persist with `POST /recipes` after review.

## Shopping

| Method | Path |
| --- | --- |
| GET/POST | `/api/v1/shopping-lists` |
| GET/POST | `/api/v1/shopping-lists/{id}/items` |
| PATCH/DELETE | `/api/v1/shopping-items/{id}` |
| POST | `/api/v1/shopping-lists/{id}/from-recipe/{recipe_id}` |

## Music

| Method | Path |
| --- | --- |
| GET | `/api/v1/music/status` |
| GET | `/api/v1/music/providers` |
| GET/POST | `/api/v1/music/stations` |
| POST | `/api/v1/music/play` |
| POST | `/api/v1/music/pause` |
| POST | `/api/v1/music/next` |

Audio playback happens in the browser. The API stores shared station/play state.

## Assistant (optional / local-first)

| Method | Path | Notes |
| --- | --- | --- |
| GET | `/api/v1/assistant/status` | Local tools / cloud / Alexa flags |
| POST | `/api/v1/assistant/ask` | Deterministic local suggestions |
| POST | `/api/v1/assistant/confirm` | Required before write actions |

Cloud LLM and Alexa remain off unless explicitly configured. See `docs/alexa-feasibility.md`.

