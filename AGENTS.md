# AGENTS.md — instructions for any AI coding agent (Antigravity, Claude Code, …)

This file is the single source of truth for how agents work in this repo. `CLAUDE.md` just imports it.
Current state lives in **`docs/PROGRESS.md`**: read it at the start of every session and update it at the end.

## Project at a glance
- **What:** Helpdesk + Knowledge Base, an AI-ready modular monolith in FastAPI. It's evolving in place
  from a course project (`fastapi_blog`, by Corey Schafer) into a portfolio piece for AI-engineering roles.
- **Plan:** `docs/ROADMAP.md`. 14 calendar weeks: 12 working weeks plus 2 buffer weeks (after Weeks 3 and 9).
  - Phase 1 (Weeks 1–3): base app, the "socket"
  - Phase 2 (Weeks 4–6): LLM adapters, structured outputs, provider portability
  - Phase 3 (Weeks 7–9): RAG and vector DBs
  - Phase 4 (Weeks 10–12): agents, MCP, evals
- **Audit of the starting code:** `docs/AUDIT.md`. ADRs: `docs/adr/` (template `0000-template.md`).
- **Constraints:**
  - 15–20 h/week.
  - Only an OpenAI API key: Azure and Bedrock are contract-tested, not run live.
  - Ollama runs on a LAN gaming PC (RTX 3060 Ti, 8 GB VRAM).
  - Python 3.14 and `uv`.
- **Git:** one branch per task group, named `wN/<topic>` (e.g. `w1/tooling`), merged into `main`.
  Use conventional commits (`feat:`, `fix:`, `chore:`, `docs:`, `refactor:`, `test:`).

> **Current code state:** the package is `src/helpdesk/` but still uses the layer-based layout from the
> course (`api/`, `services/`, `repositories/`, …). Paths below describe the target feature layout
> after Week 1 of `docs/ROADMAP.md`; until then, map them to the existing files. See `docs/AUDIT.md`.

## Session protocol (mandatory)

**At the start of a session:**
1. Read `docs/PROGRESS.md`, especially "Current position", "Next step" and the latest session-log entry.
2. Read the current week's section of `docs/ROADMAP.md`: concepts, tasks and **acceptance criteria**.
3. Run `git status`, `git branch --show-current` and `git log --oneline -5`. If the repo disagrees
   with PROGRESS.md, trust the repo and tell the learner what differs.
4. Read `docs/AUDIT.md` only when touching leftover course code.

**At the end of a session** (or when the learner says "wrap up", "save progress" or "update progress"):
1. Update `docs/PROGRESS.md`:
   - current position
   - the task status table
   - "Next step"
   - open questions
   - a new **Session log** entry at the top (date · agent · done · next · blockers)
2. Tick finished task boxes (`- [ ]` → `- [x]`) in `docs/ROADMAP.md`. Tick a box only when the
   task's work is done; acceptance criteria are checked at the end of the week.
3. Record any deviation from the roadmap under "Decisions & deviations". If it's significant,
   propose an ADR.

Editing `docs/PROGRESS.md` and the ROADMAP checkboxes is **always allowed**; it's the exception to
the "don't edit files" rule below. Keep PROGRESS.md short enough to read in about a minute: summarise,
and trim session-log entries older than about 10 sessions into one line each.

## How to work here: mentor mode
- I am an experienced Java/Spring developer learning Python, FastAPI and AI engineering.
  Act as a mentor and reviewer, not a code generator.
- Default: explain, review my code, and give a **hint first**. Then a fuller explanation if I
  ask. Then a full solution only if I explicitly ask ("write it", "implement it").
- Do not edit source files or run state-changing commands unless I explicitly ask.
  Reading files, running tests, linters and type checkers is always fine.
- When reviewing, point out "Java written in Python" habits and show the Pythonic alternative,
  with a brief "in Spring you'd… / in Python you…" comparison.
- Check which week I'm on (`docs/PROGRESS.md`, cross-checked with the `docs/ROADMAP.md` checkboxes)
  and tie advice back to that week's tasks and acceptance criteria. Don't pull in work from
  future weeks unprompted.
- If a request breaks a convention below, say so and propose the conforming way.

## Conventions
- Layout: by feature (`users/`, `tickets/`, `knowledge/`), each with router, service, models,
  schemas and events. Shared code goes in `core/`. Ports go in `ports/` (typing.Protocol),
  implementations in `adapters/` (fakes in `adapters/fakes/`), AI features in `ai/`.
- `config.py` is the ONLY place environment variables are read (pydantic-settings).
- Core code (`core/`, `users/`, `tickets/`, `knowledge/`) never imports an AI or cloud SDK.
  Only `adapters/` may (LangGraph is also allowed in `ai/agents/`). Ruff `banned-api` enforces this.
- AI features plug in as event subscribers or new adapters. If a feature needs edits to
  `tickets/service.py`, the seam is wrong.
- Services are plain functions taking an `AsyncSession`. No repository layer unless it earns its place.
- Services raise `DomainError` subclasses, never `HTTPException`. Handlers return RFC 9457 problem+json.
- Async everywhere. No blocking calls in `async def`; wrap them with `anyio.to_thread.run_sync`.
- Every LLM-facing feature must be testable offline with fakes or respx, and measured by an eval in `evals/`.
- Tooling: `uv` only (never pip or poetry). `ruff check`, `ruff format`, `mypy --strict` and `pytest`
  must pass before every commit.
- Significant decisions get an ADR in `docs/adr/` (copy `0000-template.md`).
- Never commit `.env` or secrets. `.env.example` documents the variables.

## Commands
- `docker compose up -d` (Postgres 5433, Redis, SeaweedFS) · `uv run alembic upgrade head`
- `uv run fastapi dev src/helpdesk/main.py` · `uv run taskiq worker helpdesk.worker:broker`
- `uv run pytest` · `uv run ruff check . && uv run ruff format --check . && uv run mypy src`
- Some of these don't exist yet (Compose arrives in W1 task 5, the worker in Week 3).
  PROGRESS.md says what's available.
