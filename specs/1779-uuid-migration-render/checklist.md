# Checklist for #1779 — requirement quality

- [x] CHK001 Is AC-1 measurable? Yes — generated file contains sa.Uuid() and no src.db.base reference; pinned by T001 and verified in T006.
- [x] CHK002 Is AC-2 measurable? Yes — scratch Postgres upgrade head exits 0 with no edits; T006 performs it.
- [x] CHK003 Is AC-3 measurable? Yes — write/read round trip on Postgres with no character-vs-UUID error; T006 performs it.
- [x] CHK004 Is AC-4 measurable? Yes — both AGENTS.md snippet and docs/MIGRATIONS.md Daily workflow state the migrate-to-heads prerequisite; T004/T005 change them, T002 records the before-state.
- [x] CHK005 Does every FR have a task? FR-001/FR-002 → T001+T003+T006; FR-003 → T006; FR-004 → T002+T004+T005.
- [x] CHK006 Does every task name an AC or a polish purpose? Yes — T001..T006 name ACs, T007 is the quality-gate polish task.
- [x] CHK007 Is the no-divergence edge case covered? Yes — plan keeps one shared hook (T003 forbids per-branch hooks/renames); project path keeps its existing test.
- [x] CHK008 Is SQLite kept working? Yes — sa.Uuid() renders CHAR(36) on SQLite per the hook docstring; db-check (T007) migrates the scratch SQLite file too.
- [x] CHK009 Are previously committed migrations untouched? Yes — plan states no rewrite; rollback deletes only uncommitted scratch verification files.
- [x] CHK010 Are named files/functions confirmed? Yes — env.py, src/db/render.py::render_project_item, src/db/base.py::StringUUID, tests/test_project_migration_render.py, Makefile db-new/db-new-project, AGENTS.md snippet, docs/MIGRATIONS.md all confirmed via cat/grep/ls.
- [x] CHK011 Does the plan avoid spec changes and unneeded work? Yes — no requirement changed; no rename, no committed-migration rewrite, no new hook or dependency.
