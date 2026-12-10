# ADR 001 — Initial stack and packaging

## Status

Accepted (2026-12-10)

## Context

KitchenHub runs on an Intel iMac (iMac16,2, Late 2015) with macOS 12.6.5 Monterey, 16 GB RAM, and a ~1 TB SATA SSD with limited free space (~63 GB). The UI client is an aging Amazon Kindle Fire that should load a PWA in a browser. The product must stay useful offline from cloud vendors and remain portable to other hosts later.

Discovery shows Node.js 20.19.0 and Git on the host. Python 3.10.2 was present; the project standardizes on **Python 3.12** (installed for KitchenHub). The Fire tablet reports Fire software `7.5.1_user_5182520` and Silk `73.7.5.3683.90.10` (see `kindle-fire-compatibility.md`).

## Decision

1. **Backend:** Python **3.12** + FastAPI + Pydantic v2 + SQLAlchemy 2.x + Alembic + SQLite + pytest.
2. **Frontend:** Angular as a PWA; major version and `browserslist` must target roughly **Chromium 73**-class Silk (conservative build; may require an older Angular major or extra polyfills — decide in Milestone 2 after a live page test).
3. **Packaging on this host:** native `venv` + `launchd` for the MVP. No Docker Desktop requirement.
4. **Data location:** application data under `/Users/Shared/KitchenHub/` (DB, media, backups, logs), never in Git.
5. **API shape:** versioned REST under `/api/v1`, OpenAPI from FastAPI, ORM models not exposed directly.
6. **Docker / Compose:** deferred to a later portability milestone; design so containers remain possible.
7. **Docs language:** English for GitHub docs; **UI copy in Italian** for the MVP, with i18n hooks later.

## Consequences

**Positive**

- Matches skills and the written project brief.
- Runs on Monterey without forcing a macOS upgrade.
- Keeps the Kindle as a thin client.
- SQLite is enough for household load and simplifies backup.

**Negative / risks**

- Older Fire browsers may constrain Angular features and Service Worker use.
- ~63 GB free disk requires care with toolchains, caches, and backups.
- Ethernet was inactive at discovery; Wi‑Fi-only host is less ideal for an always-on server.
- Monterey is end-of-support; security updates depend on remaining on this OS intentionally.

## Alternatives considered

| Alternative | Why not now |
| --- | --- |
| Docker-first MVP | Recent Docker Desktop may not fit Monterey / this hardware; not required for local-first MVP |
| Next.js / React instead of Angular | User experience is with Angular; stick to it unless Fire browser forces a simpler stack |
| PostgreSQL | Unnecessary operational cost for single-host household MVP |
| Microservices | Overkill; one modular FastAPI app is enough |

## Follow-ups

- Confirm Angular major + `browserslist` after a Silk LAN smoke test (baseline: Chromium ~73).
- Confirm open-source license (MIT proposed in brief).
- Add ADR when introducing LAN auth token, Alexa relay, or music providers.
