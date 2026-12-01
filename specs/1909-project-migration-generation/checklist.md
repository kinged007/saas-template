# Checklist: #1909 plan quality

- [x] CHK001 Is AC-1 measurable? Yes: first-revision generation exits 0 and `make db-check` passes afterwards.
- [x] CHK002 Is AC-2 measurable? Yes: follow-up generation exits 0 with no duplicate branch-label error and `make db-check` passes afterwards.
- [x] CHK003 Is AC-3 measurable? Yes: the generated migration upgrades/downgrades an empty SQLite file unedited.
- [x] CHK004 Is AC-4 measurable? Yes: the same file upgrades unedited on Postgres (via `db-check`'s scratch embedded Postgres).
- [x] CHK005 Does every FR have a task? FR-001→T004/T006, FR-002→T001/T004/T006, FR-003→T002/T005/T006, FR-004→T002/T005/T006, FR-005→T006/T007/T009.
- [x] CHK006 Does every task name an AC or a polish purpose? Yes: T001–T007 name ACs, T008–T009 are polish (docs, gate).
- [x] CHK007 Is out-of-scope respected? Yes: no task touches the template generation flow, repairs old files, or covers intentional database-specific SQL.
- [x] CHK008 Does the plan avoid over-prescribing the #1779 overlap? Yes: T005 requires only the observable outcome (unedited run on both dialects) and names coordination, not reassignment.
- [x] CHK009 Are all named files/functions confirmed? Yes via `ls`/`grep`: `Makefile`, `apps/api/alembic/env.py`, `apps/api/src/db/base.py`, `apps/api/alembic/project_versions/20261120132303_project_branch_root.py`, `apps/api/alembic/versions/20261122221005_demo_widgets.py`, `scripts/db-check.sh`, `docs/MIGRATIONS.md`, `apps/api/tests/conftest.py`; the render hook name comes from the issue's own proposed fix.
- [x] CHK010 Does the plan state the quality gate and its source? Yes: `make db-check`, `make api-lint`, `make api-test` from `Makefile` and `.github/workflows/ci.yml`; web jobs excluded with reason (untouched).
- [x] CHK011 Is rollback safe? Yes: two-file revert plus scratch-file cleanup; committed migrations untouched; per-branch downgrade path stated.
