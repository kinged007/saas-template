# Tasks: Project owns the extension area (#1908)

Spec: `specs/1908-extension-area-ownership/spec.md`. Plan: `plan.md` in the
same directory. Every task names an AC or a polish purpose.

## Phase 1 — Setup and tests first

- [ ] T001 [P] [AC-3] apps/api/alembic/versions/ — record current heads via `alembic heads` and grep template branch for `demo_widgets|DemoWidget` as the failing-before baseline
- [ ] T002 [P] [AC-1] apps/api/tests/test_project_extensions.py — record failing-before: remove `src/project` + demo migration in a scratch copy and run `make db-check` + `make api-test` to confirm the red state
- [ ] T003 [P] [AC-4] apps/api/tests/project/__init__.py — record failing-before: confirm the directory does not exist and a probe test placed there is not collected
- [ ] T004 [AC-5] apps/api/tests/test_project_extensions.py — write the rewritten seam tests against a fixture extension (router/model/setting/workflow/job/permission) first; confirm they fail before the fixture exists

## Phase 2 — Implementation

- [ ] T005 [AC-3] apps/api/alembic/versions/20261122221005_demo_widgets.py — delete the template-branch demo migration
- [ ] T006 [AC-3] apps/api/alembic/project_versions/<new-id>_demo_widgets.py — add equivalent `demo_widgets` migration on the project branch (new 14-digit revision id, chained onto the project head) and run `make db-check` until exactly one `template` + one `project` head
- [ ] T007 [AC-5] apps/api/tests/fixtures/example_extension/ — add the test-only example extension covering every seam kind (router, model, setting, workflow subscription, job spec, permission strings)
- [ ] T008 [AC-5] apps/api/tests/test_project_extensions.py — rewire the seam tests to the fixture via `EXTENSION_MODULES`/settings override; remove all `src.project`, `/api/v1/demo/*`, `demo.heartbeat`, `demo:*` dependencies
- [ ] T009 [AC-4] apps/api/tests/project/__init__.py — ship the empty placeholder package
- [ ] T010 [AC-4] TEMPLATE_PATHS — append `apps/api/tests/project/**`
- [ ] T011 [AC-2] apps/api/src/project/__init__.py — update the removal docstring only if it names moved locations (no behavioural change)

## Phase 3 — Polish

- [ ] T012 [P] [AC-4] docs/UPGRADING.md + docs/product/ADMISSION.md — sync the ownership-manifest file list with the new `TEMPLATE_PATHS` entry (manifest header requirement)
- [ ] T013 [AC-1] removal verification — delete `apps/api/src/project`, the project-branch demo migration, `apps/web/src/project/DemoPage.tsx`, empty `apps/web/src/project/index.ts` exports; `make db-check`, `make api-test`, `make web-test` pass
- [ ] T014 [AC-2] replace verification — replace demo with different extension code exercising each seam; `make db-check` + `make api-test` pass with changes only under project-owned paths
- [ ] T015 [polish] quality gate — `make api-lint`, `make api-test`, `make db-check`, `make web-test`, `make web-build` all green; `git status --short` shows only intended files
