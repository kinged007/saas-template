# Plan: Project owns the extension area (#1908)

Source: `specs/1908-extension-area-ownership/spec.md` (Status: Draft). No
plan-check revise verdict exists on the item, so this plan is written fresh
from the spec (FR-001..FR-007, AC-1..AC-5).

## Approach

The demo is currently load-bearing in three template-owned places: the
`demo_widgets` migration sits on the template alembic branch
(`apps/api/alembic/versions/20261122221005_demo_widgets.py`), the seam tests
in `apps/api/tests/test_project_extensions.py` assert against the shipped
demo (`/api/v1/demo/widgets`, `demo.heartbeat`, `demo:*`), and there is no
project-owned test location. The fix decouples each:

1. **Move the demo migration to the project branch.** Delete the
   template-branch file and add an equivalent `create_table demo_widgets`
   migration under `apps/api/alembic/project_versions/` with a new 14-digit
   UTC revision id (D-04, generated at implementation time via
   `make db-new-project` mechanics), chained onto the project head. Template
   branch then contains no `demo_*` table; deleting the project area
   (sources plus its branch migrations) removes the demo schema with it.
   `make db-check` (exactly one `template` head + one `project` head, models
   match migrations) is the arbiter of the re-chain.
2. **Test seams with a fixture, not the demo.** Add a test-only example
   extension module (proposed: `apps/api/tests/fixtures/example_extension/`,
   package path `tests.fixtures.example_extension`) that exercises every seam
   kind the demo covers today (router, model, setting, workflow subscription,
   job spec, permission strings), and rewrite `test_project_extensions.py` to
   point `EXTENSION_MODULES`/settings at the fixture instead of importing
   from `src.project`. Seam tests then pass with the demo present, removed,
   or replaced. `src/extensions.py` fail-fast semantics (absent default
   module = plain template behaviour) are unchanged.
3. **Add a project-owned API test path.** Ship an empty
   `apps/api/tests/project/__init__.py` and list
   `apps/api/tests/project/**` in `TEMPLATE_PATHS` (plus the doc sync in
   `docs/UPGRADING.md` §2 and `docs/product/ADMISSION.md` Gate 2, which the
   manifest header requires). The location sits under `tests/`, so the
   existing `testpaths = ["tests"]` in `apps/api/pyproject.toml` collects it
   with no runner-config change (to be verified, not assumed).

Why this way: the alternative (conditional skips when `src/project` is
absent) leaves template tests coupled to the demo and still fails the
"replaced with other code" case; a fixture decouples all three states at
once. Moving rather than deleting the migration keeps a working demo for
adopters who keep it, while making its schema project-owned.

## Files to change

- `apps/api/alembic/versions/20261122221005_demo_widgets.py` — delete
  (removes `demo_widgets` from the template branch).
- `apps/api/alembic/project_versions/<new-id>_demo_widgets.py` — new file,
  same `demo_widgets` table/index definition, `down_revision` chained onto
  the project head; exact revision id generated at build time (D-04).
- `apps/api/alembic/project_versions/20261120132303_project_branch_root.py`
  — read-only reference for the re-chain; change only if `db-check` requires
  it (prefer no change).
- `apps/api/tests/test_project_extensions.py` — rewrite to drive the
  fixture extension via `EXTENSION_MODULES`/settings override; drop all
  imports from `src.project`, all `/api/v1/demo/*` calls, `demo.heartbeat`
  and `demo:*` assertions (replaced by fixture equivalents).
- `apps/api/tests/fixtures/example_extension/` (new, proposed path) —
  test-only extension covering router, model, setting, workflow, job,
  permission seams; exact module layout chosen at build time after reading
  `src/extensions.py` hook signatures and `tests/conftest.py` fixtures.
- `apps/api/tests/project/__init__.py` — new empty placeholder so the
  project test location exists from the start.
- `TEMPLATE_PATHS` — append `apps/api/tests/project/**`.
- `docs/UPGRADING.md` (§2) and `docs/product/ADMISSION.md` (Gate 2) — sync
  the ownership-manifest file list if they enumerate it (manifest header
  requirement).
- `apps/api/src/project/__init__.py` — update the removal docstring only if
  it names locations that moved (migration branch); no behavioural change.
- Web: no source change (removal-verification only per spec Out of Scope);
  `apps/web/src/project/DemoPage.tsx` and `apps/web/src/project/index.ts`
  are the files the AC-1 removal step touches.

## Data and contract changes

- Database: `demo_widgets` table creation moves from the template branch to
  the project branch; table shape unchanged. Downgrade drops the table as
  before. Derived projects that already migrated past the template-branch
  demo revision need a release note describing the re-chain (handled at
  build/PR time; renames/removals listed per repo rules).
- API/permission/job contracts: none — the shipped demo's routes,
  `demo:*` permissions and `demo.heartbeat` job are untouched; only the
  tests' dependency on them is removed.
- Config: none — `EXTENSION_MODULES` handling and `testpaths` unchanged
  (verified at build time).
- Dependencies: none.

## Test plan

Tests first (before implementation), one per AC:

- AC-1 (removal): delete `apps/api/src/project/`, the project-branch demo
  migration, `apps/web/src/project/DemoPage.tsx`, and empty the exports in
  `apps/web/src/project/index.ts`; then `make db-check`, `make api-test`
  (`cd apps/api && uv run --extra dev pytest`), `make web-test`
  (`cd apps/web && npm test`) all pass. This is the spec's independent test
  for Story 1 and doubles as the regression test.
- AC-2/AC-5 (replace): put fixture-equivalent-but-different extension code
  in `src/project/`, run `make db-check` + full API suite; pass with
  `git status` showing changes only under project-owned paths.
- AC-3: grep the template branch for demo schema creation
  (`grep -rn "demo_widgets\|DemoWidget" apps/api/alembic/versions/`) —
  empty; plus `alembic heads` shows one `template` + one `project` head.
- AC-4: place a passing test in `apps/api/tests/project/`, run the API
  suite, confirm it is collected and executed; confirm the manifest lists
  the path.
- AC-5: run the rewritten `test_project_extensions.py` in all three
  states (demo present / removed / replaced) — green in each.

Smoke test (smallest real run of the built artifact, from repo docs):
`make db-check` from the repo root (Makefile target, CI job `db-check`) —
migrates a scratch DB to both heads and checks models match migrations. If
it passes, the riskiest part of this change (the migration re-chain) holds.

Quality gate (from Makefile + `.github/workflows/ci.yml` + area files):
`make db-check`, `make api-lint`
(`cd apps/api && uv run ruff check . && uv run ruff format --check .`),
`make api-test`, `make web-test`, `make web-build`
(`cd apps/web && npm run build`, runs `tsc --noEmit` first). E2E only if
docs require it for this change (they do not; spec scopes web to
removal-verification).

## Risks

- Migration re-chain producing two heads or a dangling `down_revision`
  (high) — mitigated by generating the id at build time and letting
  `make db-check` arbitrate; rollback by restoring the deleted file.
- Fixture extension drifting from the real seams (medium) — mitigated by
  covering each seam kind the current demo covers (router/model/setting/
  workflow/job/permission) and running the suite in all three states.
- Adopters already past the template-branch demo revision face a history
  rewrite on update (medium) — flag in the PR release note; the template
  repo itself has a single history so no production data is at stake here.
- `testpaths`/collection assumption wrong (low) — verified by the AC-4
  collection test before claiming it.

## Rollback

Revert the build PR (single merge). The migration move is the only
stateful part: downgrade the project-branch demo revision before reverting
if a scratch/dev DB was migrated past it. No production data is touched in
the template repo; derived projects follow the release note.
