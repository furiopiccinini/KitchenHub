# Contributing to KitchenHub

Thanks for helping. KitchenHub is a local-first home kitchen hub: keep changes small, tested, and free of household secrets.

## Ground rules

- Do not commit `.env`, API keys, database files, personal recipes, or private media.
- Prefer incremental PRs aligned with the milestones in the project brief.
- Keep domain logic out of HTTP handlers and Angular components when practical.
- Docs for GitHub are in English; MVP UI copy may stay Italian.

## Development setup

1. Python **3.12** + Node **20**
2. Backend: see `backend/README.md`
3. Frontend: see `frontend/README.md`
4. Host notes: `docs/setup-macos.md`

```bash
cd backend && python3.12 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
alembic upgrade head
pytest

cd ../frontend
npm ci
npm test
npm run build
```

## Pull requests

- Describe the why, not only the what.
- Include or update tests for backend behavior changes.
- Update docs when you change setup, API shape, or architecture decisions.
- For lasting choices, add a short ADR under `docs/decisions/`.

## Security

- Never expose FastAPI directly to the public Internet without a deliberate design.
- Recipe URL import must keep SSRF protections.
- Optional Alexa/AI integrations must remain disabled unless explicitly configured.
