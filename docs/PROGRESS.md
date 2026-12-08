# Progress tracker

_Living state of the roadmap, shared by every agent (Antigravity, Claude Code). The rules for
reading and updating it are in `AGENTS.md` under "Session protocol"._

## Current position
- **Phase 1, Week 1:** Foundations (`docs/ROADMAP.md` → "Week 1").
- **Task:** 3 of 11, **Tooling** (in progress).
- **Branch:** `w1/tooling`, with no commits yet beyond `main`. `pyproject.toml` and `uv.lock` are modified but uncommitted.
- **Calendar:** the roadmap was written on 2026-11-23. Buffer week A comes after Week 3.

## Next step
Finish the Tooling task (list below). Then run `uv run ruff check . && uv run mypy src`, commit on
`w1/tooling`, and merge to `main`. Expect `mypy --strict` to report many errors in the old course code.
That's the baseline: tasks 6–8 rewrite those files, so don't fix them one by one now.
After that comes task 4, **Config**.

## Week 1 tasks

| # | Task | Status | Notes |
|---|---|---|---|
| 1 | Repair git | ✅ | Index clean, `.env` untracked, cache dirs ignored. Remote → `github.com/Mohamedzakri/ai-engineer-bedrock-app` |
| 2 | Rename and prune | ✅ | `7556704`. Package `helpdesk`; templates/static removed; `__init__.py` empty |
| 3 | Tooling | 🟡 | ruff, mypy, pytest and pre-commit added as dev deps. See "Tooling: remaining" |
| 4 | Config | ⬜ | `pydantic-settings` already added (early, fine) |
| 5 | Compose | ⬜ | |
| 6 | Async DB + app factory | ⬜ | |
| 7 | Error model | ⬜ | |
| 8 | Users feature | ⬜ | |
| 9 | Auth | ⬜ | |
| 10 | Tickets CRUD | ⬜ | |
| 11 | Test harness | ⬜ | |

### Tooling: remaining
- [ ] Add `testcontainers[postgres]` to the dev group: `uv add --dev "testcontainers[postgres]"`
- [ ] Add `[tool.ruff]` with lint rules `E,F,I,UP,B,SIM,ASYNC,FAST,TID,S`
- [ ] Add `[tool.ruff.lint.flake8-tidy-imports.banned-api]` banning `openai`, `anthropic`, `boto3`, `langchain`,
      `langgraph` and `faiss`, plus a per-file ignore (`TID251`) for `src/helpdesk/adapters/**`
- [ ] Add `[tool.mypy]` with `strict = true` and `plugins = ["pydantic.mypy"]`
- [ ] Write `.pre-commit-config.yaml` with the ruff, ruff-format and mypy hooks
- [ ] Run `uv lock --upgrade`, then commit

### Week 1 acceptance criteria
- [ ] `uv run ruff check . && uv run ruff format --check . && uv run mypy src` exit 0; `pre-commit run -a` passes
- [ ] `docker compose up -d` reports all services healthy; `alembic upgrade head` on an empty DB works; `downgrade base` round-trips
- [ ] `git grep -nE "os\.environ|load_dotenv" -- src alembic` returns nothing
- [ ] The Week 1 tests listed in the roadmap pass offline (register/argon2, 409 duplicate, 422 email, login/401, tickets auth, 404 not 403, agent lists all, missing ticket 404)
- [ ] ADRs 0001–0004 written

## Open questions / hints in flight
- `python-dotenv` is declared as a **direct** dependency, but task 4 removes every `load_dotenv` call.
  Hint given (not answered yet): what does pydantic-settings' `SettingsConfigDict(env_file=…)` already
  do? Is dotenv a direct dependency or only a transitive one? Let the learner decide; don't just remove it.

## Decisions & deviations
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

### 2026-12-08 · Claude Code
- Done: reviewed status against the roadmap; created `AGENTS.md` and `docs/PROGRESS.md`; ticked Week 1 tasks 1–2 in the ROADMAP.
- Next: finish the Tooling task (see the list above). Handing off to Antigravity.
- Blockers/notes: the Tooling changes in `pyproject.toml` and `uv.lock` are still uncommitted on `w1/tooling`.
