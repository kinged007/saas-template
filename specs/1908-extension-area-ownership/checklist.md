# Checklist: Project owns the extension area (#1908)

- [x] CHK001 Is AC-1 measurable? Yes — exact removal command plus three named checks (`make db-check`, `make api-test`, `make web-test`) must pass.
- [x] CHK002 Is AC-2 measurable? Yes — `git status` after replacement shows changes only under project-owned paths and the two checks pass; T014 performs it.
- [x] CHK003 Is AC-3 measurable? Yes — grep of `apps/api/alembic/versions/` for `demo_widgets|DemoWidget` is empty and heads are one `template` + one `project`; T001/T006 perform it.
- [x] CHK004 Is AC-4 measurable? Yes — manifest contains the path and a probe test there is collected by the suite; T003/T009/T010 perform it.
- [x] CHK005 Is AC-5 (spec-only) measurable? Yes — the same seam-test file passes with demo present, removed, and replaced; T004/T008 plus the T013/T014 runs perform it.
- [x] CHK006 Does every FR have a task? FR-001→T005/T006, FR-002→T006, FR-003→T007/T008, FR-004→T008/T011, FR-005→T009, FR-006→T009/T010, FR-007→T013.
- [x] CHK007 Does every AC appear in at least one task? AC-1→T002/T013, AC-2→T011/T014, AC-3→T001/T005/T006, AC-4→T003/T009/T010/T012, AC-5→T004/T007/T008.
- [x] CHK008 Does every task name an AC or a polish purpose? Yes — audited per line; T015 is the polish quality-gate task, T012 is AC-4 doc sync.
- [x] CHK009 Are all named files/functions confirmed? Yes — `src/project/*`, both alembic dirs, `test_project_extensions.py`, `pyproject.toml` testpaths, `TEMPLATE_PATHS`, `DemoPage.tsx`/`index.ts`, `scripts/db-check.sh`, `Makefile` targets via `ls`/`grep`/`sed` in this run; only the two new paths (fixture package, `tests/project/`) are marked proposed/new.
- [x] CHK010 Is scope respected (no web behaviour, no seam-source changes, no unneeded tasks)? Yes — web tasks are removal-verification only (T013), `src/extensions.py` and event/job/workflow sources are read-only references, and no task lacks an AC/polish purpose.
- [x] CHK011 Is the smoke test the smallest real run the repo documents? Yes — `make db-check` (Makefile target + CI job) migrates a scratch DB to both heads; it arbitrates the riskiest part (migration re-chain).
