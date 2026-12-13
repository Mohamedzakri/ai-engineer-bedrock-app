---
project: helpdesk
phase: 1 - Foundations (Week 1)
step: 1.5 - Compose
date: 2026-12-13
attempts: 5
status: accepted
---

# Learning log: Phase 1, Step 1.5 (Compose)

## Summary
| Type          | Count |
|---------------|-------|
| Misconception | 1     |
| Pitfall       | 9     |
| Error         | 4     |
| Missing       | 1     |

## Entries

### C2-01 · Error · Critical · OPEN
- **What happened:** Top-level `volumes:` at `compose.yaml:49` is indented by 2 spaces, placing it inside `services:`.
- **Why it matters:** `docker compose config` fails schema validation (`services.volumes.pgdata false schema`) because Compose interprets `volumes` as a service name.
- **Rule to remember:** `services`, `volumes`, and `networks` are top-level keys (column 0).

### C2-02 · Error · Critical · OPEN
- **What happened:** `-"5433:5432"` and `-pgdata:/var/lib/postgresql` omit the space after `-`.
- **Why it matters:** In YAML, `-` without a trailing space is a literal hyphen inside a scalar string, not a sequence item.
- **Rule to remember:** YAML list items always require `- ` (hyphen + space).

### C2-03 · Error · Major · OPEN
- **What happened:** `redis` mounts `redis:/data`, while the bottom section declares `redisdata:`.
- **Why it matters:** Compose rejects undefined named volumes (`service "redis" refers to undefined volume redis`).

### C2-04 · Pitfall · Major · OPEN
- **What happened:** `POSTGRES_USER`, `POSTGRES_PASSWORD`, and `POSTGRES_DB` use `${VAR}` with no defaults, and aren't defined in `.env.example`.
- **Why it matters:** Unset Compose variables expand to empty strings, causing Postgres container startup to fail (or diverge from `DATABASE_URL`).
- **Rule to remember:** Provide safe local-dev defaults (`${VAR:-default}`) or document the variables in `.env.example` / `.env` so `DATABASE_URL` and Postgres env vars stay in sync.

### C2-05 · Error · Major · OPEN
- **What happened:** SeaweedFS healthcheck passes `-0 /dev/null` (digit zero) to `wget` instead of `-O /dev/null` (capital O).
- **Why it matters:** The healthcheck command fails on every probe, leaving the service `unhealthy` (and verify the image actually includes `wget`).

### C2-06 · Pitfall · Major · OPEN
- **What happened:** SeaweedFS uses `chrislusf/seaweedfs:latest` instead of a pinned version tag.
- **Why it matters:** `:latest` drifts across pulls and breaks reproducibility; pin the exact tags tested (`pgvector`, `redis`, `seaweedfs`).

### C2-07 · Missing · Major · OPEN
- **What happened:** `docker compose up -d` (`healthy` status for all 3 services) and the Alembic `upgrade head` → `downgrade base` → `upgrade head` round-trip have not been executed yet.

### C2-08 · Pitfall · Nit · OPEN
- **What happened:** CamelCase service name `seaweedFS`, misaligned list indent under `redis.volumes`, and missing trailing newline.

### C2-09 · Pitfall · Minor · FIXED
- **What happened:** `start_period: 10s` was added to the seaweedfs healthcheck, but the running container still had the old healthcheck (`docker inspect` showed no `StartPeriod`).
- **Why it matters:** Editing `compose.yaml` changes nothing until Compose recreates the container. `docker compose up -d` detects the config change and recreates only the affected services.
- **Rule to remember:** Edit, then `docker compose up -d`, then verify with `docker compose ps` / `docker inspect`. The file is the desired state; the container is the real state.

### C2-10 · Pitfall · Major · FIXED
- **What happened:** All ports were published as `"HOST:CONTAINER"`, which Docker binds to `0.0.0.0` and `[::]`, so Postgres (weak dev password), unauthenticated Redis and SeaweedFS were reachable from the whole LAN. Docker's iptables rules also bypass `ufw`.
- **Fix:** `"127.0.0.1:5433:5432"` (`[HOST_IP:]HOST_PORT:CONTAINER_PORT`) for all five mappings.
- **Rule to remember:** `ports:` controls exposure on the **host**. Leave `-ip.bind=0.0.0.0` inside the container alone: it controls listening **inside** the container, and Docker's forwarding needs it. (Spring: keep `server.address=0.0.0.0` in the container and restrict at the Docker/host level.)

### C2-11 · Pitfall · Major · FIXED
- **What happened:** `pgvector/pgvector:pg18` and `redis:8-alpine` were rolling tags; only seaweedfs was pinned (C2-06). Follow-up question: "why not just use `latest`?"
- **Why it matters:** A tag like `latest` is a moving pointer, not a version. Different machines (a fresh clone, CI) get different images, and a Postgres major jump (18 → 19) refuses to start on an existing data volume. Exact tags are to images what `uv.lock` is to Python dependencies (Maven deprecated `LATEST`/`RELEASE` for the same reason).
- **How to find the exact tag:** read the version from the running container (`PG_VERSION`, `redis-server --version`, the `vector` extension's `default_version`), then confirm on Docker Hub that the candidate tag has the same digest as `docker image inspect --format '{{index .RepoDigests 0}}'`.
- **Fix:** `pgvector/pgvector:1.0.0-pg18`, `redis:8.12.2-alpine` (same digests as the tested images, so nothing was re-downloaded).

### C2-12 · Misconception · Major · FIXED
- **What happened:** The first pinning attempt used `pgvector/pgvector:18.7-1.pgdg13+5` and `redis:8.12.2`.
- **Why it matters:** `18.7-1.pgdg13+5` is the Debian *package* version from `PG_VERSION`, not an image tag. Tags can't contain `+`, so `docker compose up` fails with "invalid reference format" (`docker compose config` doesn't check this). `redis:8.12.2` without `-alpine` is the Debian variant: same Redis, different image from the one tested.
- **Rule to remember:** A tag follows the image publisher's naming scheme (pgvector: `<pgvector-version>-pg<major>`; official images: `<version>-<variant>`). Pin the exact variant you tested, and verify it by digest.

### C2-13 · Pitfall · Major · DEFERRED (Task 9, Auth)
- **What happened:** `.env.example` ships `JWT_SECRET=` blank, and `jwt_secret: SecretStr` accepts an empty string.
- **Why it matters:** A fresh clone runs `cp .env.example .env`, starts without errors, and signs JWTs with an empty key.
- **Rule to remember:** Validate secrets in `Settings` (a `Field` length constraint), so a missing secret fails at startup, not in production.

### C2-14 · Pitfall · Nit · OPEN (final newline)
- **What happened:** Trailing whitespace on the blank line between `redis` and `seaweedfs` (fixed); `compose.yaml` still has no final newline.

### C2-15 · Pitfall · Major · FIXED (out-of-band incident)
- **What happened:** `cp .env.example .env` while `.env.example` was still empty overwrote the real `.env` with an empty file. `.env` was never committed. `DATABASE_URL` was recovered from an unreachable git blob (`git fsck --unreachable`); `JWT_SECRET` was lost and had to be regenerated.
- **Rule to remember:** Use `cp -n` (no-clobber) for a file that may already exist, and keep a backup of local secrets outside the repo (e.g. a password manager).

## Resolution / Status (attempt 2, 2026-12-13)
| ID | Status | Notes |
|---|---|---|
| C2-01 | FIXED | Top-level `volumes:` moved to column 0; `docker compose config --quiet` passes. |
| C2-02 | FIXED | YAML list markers (`- "5433:5432"`, `- pgdata:/var/lib/postgresql`) fixed. |
| C2-03 | FIXED | `redis` now mounts `redisdata:/data`, matching top-level `redisdata:`. |
| C2-04 | FIXED | `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB` documented in `.env.example` (matching `DATABASE_URL`, and `JWT_SECRET=` blank). |
| C2-05 | OPEN | **Error · Major:** `compose.yaml:44` still has `-0` (zero) instead of `-O` (capital O); container `seaweedfs` is `Up (unhealthy)` with `wget: unrecognized option: 0`. |
| C2-06 | FIXED | SeaweedFS pinned to `chrislusf/seaweedfs:4.57`. |
| C2-07 | OPEN (partial) | `postgres` and `redis` are `(healthy)` and `alembic current` is `b64864979f3a (head)`; `seaweedfs` is still `(unhealthy)` and `alembic downgrade base` → `upgrade head` round-trip needs confirmation. |
| C2-08 | FIXED | `seaweedfs` lowercased and `redis.volumes` indent fixed (missing trailing newline at EOF only). |

## Resolution / Status (attempts 3–5, 2026-12-13, reviewed by Claude Code)
| ID | Status | Notes |
|---|---|---|
| C2-05 | FIXED | Healthcheck uses `wget -q -O /dev/null`; `seaweedfs` is `(healthy)`. |
| C2-07 | FIXED | All 3 services `(healthy)`; `alembic downgrade base && upgrade head` both exit 0, `current` = `b64864979f3a (head)`. |
| C2-08 | FIXED | Trailing newline added to `.env.example` (`compose.yaml` tracked in C2-14). |
| C2-09 | FIXED | seaweedfs recreated; `StartPeriod` present in the running healthcheck. |
| C2-10 | FIXED | `docker compose ps` shows only `127.0.0.1:…` mappings. |
| C2-11 | FIXED | `pgvector/pgvector:1.0.0-pg18`, `redis:8.12.2-alpine`, `chrislusf/seaweedfs:4.57` running. |
| C2-12 | FIXED | Invalid `+` tag and missing `-alpine` variant corrected. |
| C2-13 | DEFERRED | Tracked in `docs/PROGRESS.md` open questions; fix by Task 9. |
| C2-14 | OPEN | Final newline in `compose.yaml`. |
| C2-15 | FIXED | `.env` rebuilt (`DATABASE_URL` recovered, new `JWT_SECRET`). |

**Verdict:** Task 5 accepted. Data survived container recreation (named volumes).

## Deep dive: why pin image versions (to reflect on later)

### The core idea
An image tag is a **name that points to an image digest** (`sha256:…`). Some names never move once published (`redis:8.12.2-alpine`, roughly). Others are moved on purpose by the publisher every release (`latest`, `8-alpine`, `pg18`). Pinning means choosing a name that doesn't move, so `compose.yaml` describes **one exact** environment instead of "whatever is newest today".

### The exact reasons
1. **Reproducibility (12-factor #10, dev/prod parity).** The same `compose.yaml` must give the same stack on your laptop, on a fresh clone (a recruiter in Week 12), and on the CI runner (Week 3). With a moving tag, each `docker pull` can return a different image, so "works on my machine" comes back.
2. **Stateful services can't silently change major versions.** Postgres stores data in a format tied to its major version. If `latest` moves from 18 to 19, the new container finds an 18 data directory in `pgdata` and **refuses to start**. A major upgrade needs `pg_upgrade` or a dump and restore. You want to plan that, not discover it on a Monday morning.
3. **Upgrades happen on purpose, as a reviewable change.** A pinned bump is a one-line diff: bump the tag, `docker compose up -d`, run the Alembic round-trip and the tests, commit. If something breaks, `git revert` gives back the exact previous environment. With `latest` there's nothing to revert to: yesterday's image isn't named anywhere.
4. **Debugging needs a fixed point.** When a test starts failing, you want to know whether *your code* changed or *the environment* did. A pinned tag removes the environment from the list of suspects (like bisecting with a fixed JDK version).
5. **Supply chain and security.** A pinned tag means you run what you've already tested. A digest pin (`image@sha256:…`) goes further: even if the publisher re-pushes the tag, you still get the same bytes.
6. **Extensions follow the image.** `pgvector` comes from the image. Week 7+ (RAG) depends on its index types and operators, so an unplanned pgvector upgrade can change query plans or behaviour.

### Analogy: Spring/Maven vs. Python
| Layer | Java world | This project |
|---|---|---|
| App dependencies | Maven versions (`LATEST`/`RELEASE` deprecated in Maven 3) | `pyproject.toml` ranges + `uv.lock` exact pins |
| Runtime | Pinned JDK (`eclipse-temurin:21.0.5_11-jre`) | Python 3.14 via `uv` |
| Infrastructure | Testcontainers image versions in tests | Exact tags in `compose.yaml` (and the testcontainers image in Task 11, which should use **the same tag**) |

### How strict should you be? (the levels)
| Level | Example | Moves when | Use for |
|---|---|---|---|
| Rolling | `latest` | every release, including majors | never for stateful services |
| Major | `pg18`, `8-alpine` | minor and patch releases | acceptable start, but not reproducible |
| Exact | `1.0.0-pg18`, `8.12.2-alpine` | (almost) never | **this project** |
| Digest | `redis@sha256:7c00…` | never | strict production / supply-chain setups |

### The trade-off (and its fix)
Pinning means you **don't** get security patches automatically. The answer isn't to unpin. It's to automate the bumps: in Week 3, Renovate or Dependabot can watch `compose.yaml` and open a PR per new version, and CI tests it. You get both the safety of pins and fresh patches.

### How to find the exact tag (recipe)
1. Read the version inside the running container: `env | grep PG_VERSION`, `redis-server --version`, `select default_version from pg_available_extensions where name='vector'`.
2. Get the digest you tested: `docker image inspect --format '{{index .RepoDigests 0}}' <image>`.
3. Find a tag that follows the publisher's naming scheme and shows the **same digest** on Docker Hub. Matching digests prove it's the identical image.
4. Change the tag, `docker compose up -d`: nothing is downloaded when the digest matches.

## Other nits and details to reflect on later
- **Final newline at end of file.** POSIX defines a line as text *ending* with `\n`. Without it, `git diff` prints `\ No newline at end of file`, `cat a b` glues lines together, and the next edit to the last line shows up as a 2-line diff. Fix once in the editor ("insert final newline") and let a pre-commit `end-of-file-fixer` hook enforce it.
- **Trailing whitespace.** Invisible, but it creates noisy diffs and fails `trailing-whitespace` hooks. Turn on "trim trailing whitespace" in the editor.
- **Blank lines between services.** Removing the whitespace-only line 32 also removed the visual separation between `redis` and `seaweedfs`. Keep one *truly empty* line between top-level blocks: readability matters in config files too.
- **`start_period`.** During this window failed healthchecks don't count against `retries`, so slow-starting services (SeaweedFS starts master, volume, filer and S3) aren't marked unhealthy while booting. A healthcheck succeeding during the window still marks the container healthy.
- **The healthcheck tool must exist in the image.** `wget` works in the seaweedfs (Alpine/BusyBox) image, but many slim images have neither `wget` nor `curl`. Always run the healthcheck command once by hand: `docker compose exec <svc> sh -c '<test>'`.
- **`docker compose config` validates YAML and schema, not reality.** It accepted the invalid tag `18.7-1.pgdg13+5`. Only `docker compose pull` / `up` checks that the image exists.
- **Fail fast on missing variables.** `${POSTGRES_USER}` silently becomes an empty string when unset. `${POSTGRES_USER:?set POSTGRES_USER in .env}` makes Compose stop with a clear error. This is the same "validate config at startup" principle as pydantic-settings. (`${VAR:-default}` is the other option: a safe default instead of an error.)
- **Credentials appear twice** (`DATABASE_URL` and `POSTGRES_*` in `.env`). They can drift apart. Options to think about: a comment that says "keep in sync", or building the URL in `Settings` from parts (`postgres_user`, `postgres_password`, …) with a computed field.
- **Postgres 18 volume path.** Since 18 the official image keeps data in `/var/lib/postgresql/18/docker` and expects the volume at `/var/lib/postgresql` (what we use). Older tutorials mount `/var/lib/postgresql/data`, which is wrong for 18+.
- **Redis has no password and no explicit persistence config.** Fine for local dev behind `127.0.0.1`. Revisit in Week 3 (Taskiq broker): is losing queued jobs on restart acceptable?
- **Docker bypasses `ufw`.** Published ports are added straight to iptables, so a host firewall doesn't protect them. Restrict at the `ports:` level (as done) instead.
- **`restart: unless-stopped`.** Containers come back after a reboot unless you stopped them yourself. Convenient, but it's why old stacks (like the course's tutorial container) keep holding ports. `docker ps` is the first thing to check when a port is "already in use".

## Questions to answer later (self-check)
1. Your test harness (Week 1, Task 11) uses testcontainers. Where should its Postgres image tag come from so that tests and Compose can't drift apart?
2. Renovate opens a PR bumping `pgvector/pgvector:1.0.0-pg18` → `1.0.0-pg19`. What must happen before you merge it, and why is that different from a `1.0.0` → `1.0.1` bump?
3. Why does a digest pin protect you against something an exact tag doesn't?
4. When would `${VAR:-default}` be the right choice instead of `${VAR:?error}`?

## Recurring patterns to watch
- Validate config files immediately with the tool (`docker compose config`, `Settings(_env_file=...)`) before assuming syntax and env wiring work.
- Changing a file isn't the same as applying it: recreate containers (`docker compose up -d`) and check the real state (`docker compose ps`, `docker inspect`).
- Don't confuse similar-looking identifiers: package version vs. image tag, and host bind (`ports:`) vs. in-container bind (`-ip.bind`).
- Reproducibility means pinning what you **tested**, exactly (tag + variant), and checking by digest.
