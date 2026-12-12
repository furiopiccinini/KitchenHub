# Architecture — initial proposal

> Milestone 0 proposal. Confirmed stack details live in ADRs under `docs/decisions/`.

## Goals

KitchenHub is a **local-first** home kitchen + music hub:

- **Client:** Kindle Fire (or any modern browser) running a touch-first PWA.
- **Host:** always-on iMac running FastAPI + SQLite.
- **Scope for MVP:** recipes, cooking mode, shopping list — no Alexa/AI/music required.

## Logical layout

```text
Browser / Kindle Fire PWA
        |
   HTTP (LAN)
        |
FastAPI (`/api/v1`, `/health`)
        |
Domain services (recipes, shopping, …)
        |
Repository / SQLAlchemy
        |
SQLite + media files under /Users/Shared/KitchenHub/
```

## Proposed repository layout (incremental)

Create folders only when they gain real content:

```text
kitchen-hub/   (this repo)
├── backend/           # Milestone 1
│   ├── app/
│   ├── tests/
│   ├── alembic/
│   └── pyproject.toml
├── frontend/          # Milestone 2
│   └── … Angular PWA
├── infrastructure/    # later: launchd, backup scripts, optional Docker
├── docs/              # Milestone 0 (now)
├── .github/workflows/ # with Milestone 1 CI
├── .env.example
├── .gitignore
└── README.md
```

## Module boundaries

| Layer | Responsibility |
| --- | --- |
| API (`app/api/v1`) | HTTP, status codes, dependency injection |
| Schemas (`app/schemas`) | Pydantic request/response models |
| Services (`app/services`) | Domain logic, import pipeline, business rules |
| Models / DB (`app/models`, `app/db`) | SQLAlchemy models, sessions, migrations |
| Frontend | UI only; talks to versioned API; no secrets |

## Product defaults (confirmed)

- Backend runtime: **Python 3.12**
- MVP UI language: **Italian**
- Kindle client browser: **Firefox** (Amazon Appstore); Silk is best-effort only
- Frontend: **Angular 19** PWA (see ADR 002)

## MVP delivery order

1. **Milestone 0** — host + tablet discovery (done / ongoing network checks).
2. **Milestone 1** — FastAPI skeleton, health, SQLite, Alembic, pytest, CI.
3. **Milestone 2** — Angular PWA shell on LAN.
4. **Milestone 3** — Recipe CRUD + Schema.org import review.
5. **Milestone 4** — Cooking mode + shopping list → domestic MVP.

Alexa, AI, Navidrome, and Docker remain optional later stages.

## Non-goals for early milestones

- Microservices / Kubernetes
- Exposing the Mac or FastAPI to the public Internet
- Docker as a hard dependency on this iMac
- Multi-user auth complexity on trusted LAN (token later if needed)
