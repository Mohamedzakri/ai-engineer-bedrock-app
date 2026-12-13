# Progress tracker

_Living state of the roadmap, shared by every agent (Antigravity, Claude Code). The rules for
reading and updating it are in `AGENTS.md` under "Session protocol"._

## Current position
- **Phase 1, Week 1:** Foundations (`docs/ROADMAP.md` → "Week 1").
- **Task:** 4 of 11, **Config** (accepted, ready to commit on `w1/config` and merge to `main`).
- **Branch:** `w1/config` (ahead of `main` `581f82a` with uncommitted Config work + `learning-log/`).
- **Calendar:** the roadmap was written on 2026-11-23. Buffer week A comes after Week 3.

## Next step
Commit `w1/config` (optionally polish `JWT_SECRET` placeholder / trailing newline in `.env.example`) and merge to `main`. Then start Task 5, **Compose** (`w1/compose`), and remember to add the `[tool.ruff.lint.flake8-tidy-imports.banned-api]` rule still remaining from Task 3 before Week 1 ends.

## Week 1 tasks

| # | Task | Status | Notes |
|---|---|---|---|
| 1 | Repair git | ✅ | Index clean, `.env` untracked, cache dirs ignored. Remote → `github.com/Mohamedzakri/ai-engineer-bedrock-app` |
| 2 | Rename and prune | ✅ | `7556704`. Package `helpdesk`; templates/static removed; `__init__.py` empty |
| 3 | Tooling | 🟡 | `581f82a` committed on `main`/`w1/tooling` (deps, ruff, mypy, pre-commit). Remaining: `banned-api` rule in `pyproject.toml` |
| 4 | Config | ✅ | `src/helpdesk/config.py`, `alembic/env.py`, `db/database.py`, `.env.example`; `python-dotenv` removed |
| 5 | Compose | ⬜ | |
| 6 | Async DB + app factory | ⬜ | |
| 7 | Error model | ⬜ | |
| 8 | Users feature | ⬜ | |
| 9 | Auth | ⬜ | |
| 10 | Tickets CRUD | ⬜ | |
| 11 | Test harness | ⬜ | |

### Tooling: remaining
- [x] Add `testcontainers[postgres]` to the dev group
- [x] Add `[tool.ruff]` with lint rules `E,F,I,UP,B,SIM,ASYNC,FAST,TID,S`
- [ ] Add `[tool.ruff.lint.flake8-tidy-imports.banned-api]` banning `openai`, `anthropic`, `boto3`, `langchain`,
      `langgraph` and `faiss`, plus a per-file ignore (`TID251`) for `src/helpdesk/adapters/**`
- [x] Add `[tool.mypy]` with `strict = true` and `plugins = ["pydantic.mypy"]`
- [x] Write `.pre-commit-config.yaml` with the ruff, ruff-format and mypy hooks
- [x] Run `uv lock --upgrade`, then commit (`581f82a`)

### Week 1 acceptance criteria
- [ ] `uv run ruff check . && uv run ruff format --check . && uv run mypy src` exit 0; `pre-commit run -a` passes
- [ ] `docker compose up -d` reports all services healthy; `alembic upgrade head` on an empty DB works; `downgrade base` round-trips
- [ ] `git grep -nE "os\.environ|load_dotenv" -- src alembic` returns nothing
- [ ] The Week 1 tests listed in the roadmap pass offline (register/argon2, 409 duplicate, 422 email, login/401, tickets auth, 404 not 403, agent lists all, missing ticket 404)
- [ ] ADRs 0001–0004 written

## Open questions / hints in flight
- Decide whether `learning-log/` should be tracked in git or added to `.gitignore`.

## Decisions & deviations
- 2026-12-13: Adopted a 6-stage teaching loop (`State → Explain → Ask → Review → Record → Guide`) with per-step comprehension logs in `learning-log/<date>/`.
- 2026-12-13: Removed `python-dotenv` from direct dependencies (`pyproject.toml`) since `pydantic-settings` reads `.env` via `SettingsConfigDict(env_file=...)`.
- 2026-12: Week 1 task 1 asked whether to keep the old remote or create a dedicated repo.
  Decision: dedicated repo `Mohamedzakri/ai-engineer-bedrock-app`.
- 2026-12-08: Agent rules moved from `CLAUDE.md` into the tool-agnostic `AGENTS.md`
  (`CLAUDE.md` now imports it), and this file was added so work can switch between Antigravity and
  Claude Code. Antigravity uses the same mentor mode.

## Session log (newest first)
<!-- Template:
### YYYY-MM-DD · <agent>
- Done: …
- Next: …
- Blockers/notes: …
-->

### 2026-12-13 · Antigravity
- Done: adopted the 6-stage teaching loop + `learning-log/`; completed Week 1 Task 4 (**Config**) across 4 attempts (`src/helpdesk/config.py`, `alembic/env.py`, `db/database.py`, `.env.example`, removed `python-dotenv`); synced `PROGRESS.md` with `581f82a`.
- Next: commit `w1/config`, merge to `main`, and start Week 1 Task 5 (**Compose**). Also finish the remaining `banned-api` ruff config from Task 3 before Week 1 acceptance.
- Blockers/notes: none (`ruff check`, `ruff format --check`, `Settings` checks pass; `mypy src` has only the 6 pre-existing baseline errors in untouched course files).

### 2026-12-08 · Claude Code
- Done: reviewed status against the roadmap; created `AGENTS.md` and `docs/PROGRESS.md`; ticked Week 1 tasks 1–2 in the ROADMAP.
- Next: finish the Tooling task (see the list above). Handing off to Antigravity.
- Blockers/notes: the Tooling changes in `pyproject.toml` and `uv.lock` are still uncommitted on `w1/tooling`.
