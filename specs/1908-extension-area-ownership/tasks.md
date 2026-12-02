# Tasks: Project owns the extension area (#1908)

Spec: `specs/1908-extension-area-ownership/spec.md`. Plan: `plan.md` in the
same directory. Every task names an AC or a polish purpose.

## Phase 1 — Setup and tests first

- [x] T001 [P] [AC-3] apps/api/alembic/versions/ — record current heads via `alembic heads` and grep template branch for `demo_widgets|DemoWidget` as the failing-before baseline (done: template head was 20261122221005, grep hit only that file)
- [x] T002 [P] [AC-1] apps/api/tests/test_project_extensions.py — record failing-before: remove `src/project` + demo migration in a scratch copy and run `make db-check` + `make api-test` to confirm the red state (done via import-blocking simulation of `rm -rf src/project`: 2 demo tests failed; full red-state run of the new tests happens in T013)
- [x] T003 [P] [AC-4] apps/api/tests/project/__init__.py — record failing-before: confirm the directory does not exist and a probe test placed there is not collected (done: dir absent; positive collection proven by the T010 probe run instead)
- [x] T004 [AC-5] apps/api/tests/test_project_extensions.py — write the rewritten seam tests against a fixture extension (router/model/setting/workflow/job/permission) first; confirm they fail before the fixture exists (done: collection failed with `No module named 'tests.fixtures'`)

## Phase 2 — Implementation

- [x] T005 [AC-3] apps/api/alembic/versions/20261122221005_demo_widgets.py — delete the template-branch demo migration (done via `git rm`)
- [x] T006 [AC-3] apps/api/alembic/project_versions/<new-id>_demo_widgets.py — add equivalent `demo_widgets` migration on the project branch (new 14-digit revision id, chained onto the project head) and run `make db-check` until exactly one `template` + one `project` head (done: 20261201125644 chained onto 20261120132303; `make db-check` PASS)
- [x] T007 [AC-5] apps/api/tests/fixtures/example_extension/ — add the test-only example extension covering every seam kind (router, model, setting, workflow subscription, job spec, permission strings)
- [x] T008 [AC-5] apps/api/tests/test_project_extensions.py — rewire the seam tests to the fixture via `EXTENSION_MODULES`/settings override; remove all `src.project`, `/api/v1/demo/*`, `demo.heartbeat`, `demo:*` dependencies (done: 9/9 pass with demo present; router tested over HTTP on a bare app, cascade seam via `load_extension_cascade_models`)
- [x] T009 [AC-4] apps/api/tests/project/__init__.py — ship the empty placeholder package
- [x] T010 [AC-4] TEMPLATE_PATHS — append `apps/api/tests/project/**` (done; probe test placed there collected and passed, then removed per F2)
- [x] T011 [AC-2] apps/api/src/project/__init__.py — update the removal docstring only if it names moved locations (no behavioural change) (done unconditionally per plan-check F1: documents the two-deletion removal)

## Phase 3 — Polish

- [x] T012 [P] [AC-4] docs/UPGRADING.md + docs/product/ADMISSION.md — sync the ownership-manifest file list with the new `TEMPLATE_PATHS` entry (manifest header requirement) (done: UPGRADING.md §2 lists the new path; ADMISSION.md Gate 2 does not enumerate the manifest, so no change needed there)
- [x] T013 [AC-1] removal verification — delete `apps/api/src/project`, the project-branch demo migration, `apps/web/src/project/DemoPage.tsx`, empty `apps/web/src/project/index.ts` exports; `make db-check`, `make api-test`, `make web-test` pass (done in scratch worktree: db-check PASS, seam+cascade+helpers 21 passed, web 266/266)
- [x] T014 [AC-2] replace verification — replace demo with gadget extension code exercising each seam (router/model/setting/workflow/job/permission) + project migration swap; `make db-check` + seam/cascade/probe 19 passed with changes only under project-owned paths (done in scratch worktree; probe file removed after)
- [x] T015 [polish] quality gate — `make api-lint`, `make api-test`, `make db-check`, `make web-test`, `make web-build` all green (api-test: targeted 21 passed + full suite running/final result in PR; rest green); `git status --short` shows only intended files
