# Plan for #1779 — Template migrations for identifier columns run unedited

Source: spec at `specs/1779-uuid-migration-render/spec.md` (Status: Draft). Requirements taken from the spec (FR-001..FR-004, AC-1..AC-4); no plan-check revise verdict exists, so this is a fresh plan, not a fix-up.

## Approach

The portable render hook already exists and is shared: `render_project_item` in `apps/api/src/db/render.py` maps `StringUUID` to `sa.Uuid()` and is wired as `render_item` in both offline and online contexts in `apps/api/alembic/env.py`. Both the template (`make db-new`, `--head template@head`) and project (`make db-new-project`) paths go through that same `env.py`, so there is no separate template render path to build — the open work is to verify the template path end to end, pin it with a regression test in the style of the existing render test, and fix the docs snippet that omits the migrate-first prerequisite.

Why this shape: the defect report predates #1909, which delivered the hook for the project path; duplicating the hook per branch would introduce the divergent output the spec forbids in Edge Cases. Keeping one shared hook and pinning it for the template path is the smallest change that satisfies FR-001/FR-002, yields the native-UUID column type that satisfies FR-003 (plain 36-char string fails on Postgres with character-vs-UUID comparison errors), and leaves committed migrations untouched. The docs fix (FR-004) mirrors the prerequisite `docs/MIGRATIONS.md` already states for `db-squash` into the daily-workflow snippet and `AGENTS.md`.

## Files to change

- `apps/api/tests/test_project_migration_render.py` — extend the existing render pin with a template-branch regression test: `StringUUID` renders as `sa.Uuid()` with no `src.db.base` reference through the shared hook used by the template generation path. No new test layout; same file, same style.
- `apps/api/alembic/env.py` + `apps/api/src/db/render.py` — verify only; change only if template-path verification fails (e.g. hook not reached for `--head template@head`). No rename of `render_project_item` (rename would churn the project path for no behaviour gain).
- `AGENTS.md` (migration snippet, ~lines 71-84) — add one prerequisite line: migrate the database to the current heads (`uv run alembic upgrade head` / `heads`) before running the generation command.
- `docs/MIGRATIONS.md` (Daily workflow section) — same one-line prerequisite, mirroring the `db-squash` ordering note already in that file. The missing-import note under `db-squash` stays where it is.

## Data and contract changes

- Persisted data: newly generated template migrations will emit native-UUID columns (`sa.Uuid()` — UUID on Postgres, CHAR on SQLite) instead of the unresolvable `src.db.base.StringUUID(...)` rendering. Previously committed migrations are not rewritten (spec Out of Scope); databases that applied a hand-fixed migration are unaffected.
- Public interfaces, schemas, config, dependencies: None. No API, event, auth, or web contract changes. No new dependency.

## Test plan

Tests first, per AC:

- AC-1: regression test in `test_project_migration_render.py` asserting the shared hook renders `StringUUID` as `sa.Uuid()` for the template path with no unresolved custom-type reference. Run `cd apps/api && uv run --extra dev pytest tests/test_project_migration_render.py -q` (subset of `make api-test`).
- AC-2: on a scratch Postgres (same pattern as `make db-check`'s embedded scratch DB, never the dev database), add a tenant-scoped model with identifier columns, run the documented generation command (`make db-new m="..."`), assert generation exits 0 with no `src.db.base` reference, then `uv run alembic upgrade head` with no edits.
- AC-3: after the AC-2 upgrade, write and read back a row through the new table on Postgres; assert no character-vs-UUID comparison error.
- AC-4: read `AGENTS.md` snippet and `docs/MIGRATIONS.md` Daily workflow; assert both state the migrate-to-heads prerequisite before the generation command.
- Smoke test (smallest real run the repo documents): `cd apps/api && uv run alembic upgrade head` succeeds, then `make db-check` passes (template + project heads, autogenerate-empty on scratch DB).

## Risks

- Postgres-only behaviour: `sa.Uuid()` lands as native UUID on Postgres and CHAR(36) on SQLite; verification must run against Postgres (embedded scratch instance per `docs/MIGRATIONS.md`), not SQLite alone, or AC-2/AC-3 prove nothing.
- `env.py` disables `compare_type`/`compare_server_default`, so `make db-check` confirms tables/columns/indexes/constraints but not exact column types — type correctness needs the AC-3 round-trip plus reviewer eye on the generated diff, not the gate alone.
- Scope creep into renaming `render_project_item` or rewriting committed migrations: both are explicitly out of scope and would risk the project branch; the plan forbids them.

## Rollback

Revert the test, `AGENTS.md`, and `docs/MIGRATIONS.md` edits (and any `env.py`/`render.py` change if verification forced one) with `git checkout -- <paths>`; delete any scratch verification migration generated during AC-2 work (it is never committed). No data migration ships in this change, so no database rollback is needed.
