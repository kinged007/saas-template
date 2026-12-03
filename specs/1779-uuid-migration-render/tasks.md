# Tasks for #1779 — Template migrations for identifier columns run unedited

## Phase 1 — Setup and tests first

- [x] T001 [P] [AC-1] apps/api/tests/test_project_migration_render.py — add failing-first regression test pinning template-path rendering (StringUUID renders as sa.Uuid, no src.db.base reference, via the shared hook)
- [x] T002 [P] [AC-4] AGENTS.md + docs/MIGRATIONS.md — read current generation snippets and record the missing migrate-to-heads prerequisite (read-only verification before edit)

## Phase 2 — Implementation

- [x] T003 [AC-1, AC-2] apps/api/alembic/env.py + apps/api/src/db/render.py — verify shared render_item covers the template@head generation path; change code only if verification fails (no rename, no per-branch hook)
- [x] T004 [P] [AC-4] AGENTS.md — add migrate-to-heads prerequisite line to the migration snippet before the generation command
- [x] T005 [P] [AC-4] docs/MIGRATIONS.md — add migrate-to-heads prerequisite to the Daily workflow generation section, mirroring the existing db-squash ordering note

## Phase 3 — Polish (verification, docs, quality gate)

- [x] T006 [AC-2, AC-3] scratch Postgres verification — generate a template migration for a StringUUID model on a scratch DB, upgrade head unedited, write/read round trip with no type-mismatch error (never touch the dev database)
- [x] T007 [polish] quality gate — run make api-lint, make api-test (cd apps/api && uv run --extra dev pytest), and make db-check; confirm clean
