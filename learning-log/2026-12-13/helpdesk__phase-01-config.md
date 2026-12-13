---
project: helpdesk
phase: 1 - Foundations (Week 1)
step: 1.4 - Config
date: 2026-12-13
attempts: 4
status: completed
---

# Learning log: Phase 1, Step 1.4 (Config)

## Summary
| Type          | Count |
|---------------|-------|
| Misconception | 0     |
| Pitfall       | 2     |
| Error         | 1     |
| Missing       | 1     |

## Entries

### C1-01 · Missing · Major · OPEN
- **What happened:** `.env.example` has not been created at the repo root yet.
- **Why it matters:** `.env` is gitignored, so `.env.example` is the committed contract showing every required/optional setting without leaking secrets.
- **Rule to remember:** Every `Settings` field belongs in `.env.example` (required ones empty or clearly placeholdered).

### C1-02 · Pitfall · Medium · OPEN
- **What happened:** `python-dotenv` remains a direct dependency in `pyproject.toml` after removing all `load_dotenv()` calls.
- **Why it matters:** Unused direct dependencies misrepresent what the codebase actually imports; `pydantic-settings` handles `env_file` natively (or declares `python-dotenv` transitively if needed).
- **Rule to remember:** Declare only what your code imports directly (12-factor II: explicitly declare and isolate dependencies).

### C1-03 · Pitfall · Minor · OPEN
- **What happened:** `alembic/env.py` kept a leftover `if database_url:` guard from `os.environ.get(...)` and called `get_settings().database_url` a second time inside the `if` body.
- **Why it matters:** `Settings.database_url` is a required `PostgresDsn`—if absent, `get_settings()` already fails loudly with `ValidationError`. Dead guards suggest a nullable invariant that doesn't exist.
- **Rule to remember:** Trust validated config invariants; don't re-check for `None` on required `Settings` fields.

### C1-04 · Error · Minor · OPEN
- **What happened:** `uv run mypy src` passes on `src/helpdesk/config.py` (0 errors) but reports `no-untyped-def` on `def get_db():` in `src/helpdesk/db/database.py:18` (pre-existing course code, alongside 6 other baseline errors in untouched files).
- **Note:** `database.py` is scheduled to be replaced by `core/db.py` in Task 6.

## Resolution / Status (attempt 4, 2026-12-13)
| ID | Status | Notes |
|---|---|---|
| C1-01…C1-05 | FIXED | Verified on Attempt 2–3 |
| C1-06 | FIXED | `ENVIRONMENT=dev` in `.env.example`; `Settings(_env_file='.env.example')` validates cleanly |
| C1-07 | DEFERRED (Nit) | `JWT_SECRET=JWT_SECRET` and missing trailing newline in `.env.example` (optional polish before commit: use `change-me-...` or blank `JWT_SECRET=`) |

## Takeaways carried forward
1. `pydantic-settings` matches variable *names* case-insensitively, not `Literal` *values*—test `.env.example` with `Settings(_env_file='.env.example')`.
2. Anchor `env_file` to `Path(__file__).resolve().parents[...]` so `alembic`, `pytest`, and `uvicorn` work from any working directory.
3. Let `Settings` fail fast on missing required fields; drop legacy `if value:` guards and unused `python-dotenv` direct deps.

## Resolution / Status (attempt 3, 2026-12-13)
| ID | Status | Notes |
|---|---|---|
| C1-01 | FIXED | All 6 `Settings` keys are now listed in `.env.example`. |
| C1-02 | FIXED | `python-dotenv` removed from `pyproject.toml` and `uv.lock`. |
| C1-03 | FIXED | `alembic/env.py` sets `sqlalchemy.url` directly from `get_settings().database_url`. |
| C1-04 | FIXED | `database.py:get_db` typed as `Iterator[Session]`. |
| C1-05 | FIXED | `get_settings()` succeeds locally with `.env`. |
| C1-06 | OPEN | **Error · Major:** `ENVIRONMENT="DEV"` in `.env.example` fails `Literal["dev", "test", "prod"]` (`Settings(_env_file='.env.example')` raises `ValidationError`). |
| C1-07 | OPEN | **Pitfall · Minor:** `JWT_SECRET=JWT_SECRET` looks like a working secret if someone copies `.env.example` without editing; prefer `JWT_SECRET=` (or `change-me-...`), lowercase `DB_ECHO=false`, unquoted values, and a trailing newline. |

## Resolution / Status (attempt 2, 2026-12-13)
| ID | Status | Notes |
|---|---|---|
| C1-01 | OPEN (partial) | `.env.example` created with `DATABASE_URL`, but missing the other 5 `Settings` fields (`DB_ECHO`, `JWT_SECRET`, `JWT_TTL_MINUTES`, `ENVIRONMENT`, `APP_NAME`). |
| C1-02 | FIXED | `python-dotenv` removed from `pyproject.toml` and `uv.lock`. |
| C1-03 | FIXED | `alembic/env.py` now sets `sqlalchemy.url` directly from `get_settings().database_url`. |
| C1-04 | FIXED | `database.py:get_db` typed as `Iterator[Session]`; `config.py` and `database.py` have 0 mypy errors. |
| C1-05 | OPEN | **Error · Major:** `get_settings()` fails at runtime (`ValidationError: jwt_secret Field required`) because `.env` does not set `JWT_SECRET` yet. |

## Recurring patterns to watch
- Carrying over defensive `os.environ.get` idioms (`if value:`) after migrating to a fail-fast typed `Settings` contract.
