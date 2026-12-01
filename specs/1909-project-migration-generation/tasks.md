# Tasks: #1909 project migrations generate repeatedly and run on SQLite

Spec: `specs/1909-project-migration-generation/spec.md`. Conventions: CONV-DATA-01/02/03/04 (see plan.md).

## Phase 1 — Setup and tests first

- [x] T001 [AC-2] Makefile — reproduce the duplicate-label failure: with the project root present and a model change pending, run `make db-new-project m="..."`, record the non-zero exit and error, then delete the stray file.
- [x] T002 [AC-3, AC-4] apps/api/alembic/env.py — write the failing render assertion: autogenerate a migration for a temp model with `StringUUID` + `func.now()` columns and assert no `sa.text('now()')`, default renders as `sa.func.now()`, all referenced names imported.
- [x] T003 [P] [AC-3] apps/api/tests/conftest.py pattern — script the empty-SQLite upgrade/downgrade check for the generated file (scratch file, removed afterwards).

## Phase 2 — Implementation

- [x] T004 [AC-1, AC-2] Makefile — pass `--branch-label project` only on the root path of `db-new-project` (empty `project_versions/`); follow-ups use `--head=project@head` with no label.
- [x] T005 [AC-3, AC-4] apps/api/alembic/env.py — add the autogenerate render hook (`func.now()` renders as `sa.func.now()`; `StringUUID` renders in SQLite/Postgres-safe form with its imports) and wire it into both `context.configure()` calls.
- [x] T006 [AC-1, AC-2, AC-3, AC-4] scratch verification — generate a root + follow-up project revision for the temp model, run T002/T003 against the output, run `make db-check`, then remove all scratch revisions and the temp model.
- [x] T007 [AC-4] scripts/db-check.sh (no edit; run only) — confirm `make db-check` passes after each generated revision, covering the Postgres scratch upgrade and autogenerate-empty checks.

## Phase 3 — Polish

- [x] T008 [P] [polish] docs/MIGRATIONS.md — one-line clarification that only the root project revision carries `branch_labels = "project"`; follow-ups chain label-free.
- [x] T009 [polish] smoke test + quality gate — `alembic heads` shows exactly template + project heads; run `make db-check`, `make api-lint`, `make api-test` (from `Makefile` / `.github/workflows/ci.yml`); confirm `git status --short` holds only intended files.
