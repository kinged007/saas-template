# Plan: Project migrations generate repeatedly and run on SQLite

Source: `specs/1909-project-migration-generation/spec.md` (Status: Clarified, no revise findings; no plan-check `revise` verdict on the item). Requirements below track the spec's FR/AC numbering.

## Approach

Two independent defects, one shared verification. Fix each at its root, keep the change tooling-only (no model, schema, or dependency changes).

1. **Duplicate branch label (FR-002, AC-1/AC-2).** The `db-new-project` target in `Makefile` already branches on whether `apps/api/alembic/project_versions/` is empty (root path: `--head=base --depends-on=template@head`; follow-up path: `--head=project@head`). The bug is that `--branch-label project` is passed unconditionally. Fix: pass the label only on the root path. Follow-up revisions then chain onto `project@head` with no label, which is also the shape hand-repaired files already have (`branch_labels = None`), so previously repaired chains keep working and keep a single project head.
2. **Non-portable autogenerate rendering (FR-003/FR-004, AC-3/AC-4).** Add an autogenerate render hook in `apps/api/alembic/env.py` (the `render_item` hook proposed in the issue), wired into both `context.configure()` calls (`run_migrations_offline` and `do_run_migrations`), that renders:
   - `func.now()` server defaults as `sa.func.now()` — the exact form the template's own migrations already use (`apps/api/alembic/versions/0001_initial.py`, `0004_jobs.py`, and the demo-widget precedent `20261122221005_demo_widgets.py`), instead of `sa.text('now()')` which SQLite cannot execute;
   - `StringUUID` columns in a SQLite- and Postgres-safe form with the imports the output references, so the file runs without hand edits. This is the same hook location #1779 needs; the build stage coordinates with (or ports) that fix, but this plan only requires the observable outcome: the generated file runs unedited.
   
   The hook affects rendering only. `compare_type=False` / `compare_server_default=False` stay as-is, and handwritten migrations using database-specific SQL are untouched (spec edge case).

3. **Verification reuses the repo's own gate.** `scripts/db-check.sh` (`make db-check`) already asserts exactly two heads (template + project), migrates a scratch embedded Postgres to both heads, asserts autogenerate is empty, and migrates a scratch SQLite file. AC-1/AC-2/AC-4 ride on it; AC-3 rides on applying a generated StringUUID + `func.now()` migration to an empty SQLite file (the same shape as `conftest.py`'s scratch SQLite test database).

Conventions touched: CONV-DATA-01 (StringUUID stays the model-side type; only its rendered form changes), CONV-DATA-02 (models stay the source of truth; `db-check` stays the gate), CONV-DATA-03 (14-digit rev-id loop in the Makefile is untouched; project files stay in `project_versions/`), CONV-DATA-04 (`TimestampMixin` in `apps/api/src/db/base.py` is untouched; its `func.now()` defaults just render portably). CONV-DATA-07 is not triggered: no high-impact file's interface changes (`env.py` gains a render hook, `Makefile` gains a conditional flag; `base.py`, `session.py`, `settings.py`, models are not edited). Area context was present (`.agents/areas/api-domain.md`, `.agents/areas/infra-ci.md`, index `README.md`).

## Files to change

- `Makefile` (`db-new-project` target) — pass `--branch-label project` only on the root path (empty `project_versions/`); follow-up path passes `--head=project@head` with no label. Smallest form: a label-args variable set in the existing `if/else`.
- `apps/api/alembic/env.py` — add the autogenerate render hook and pass it to both `context.configure()` calls. No other behavior changes.
- `docs/MIGRATIONS.md` (polish) — one-line clarification that only the root project revision carries `branch_labels = "project"` and follow-ups chain label-free. The current text describes the root correctly; it just never states the follow-up shape.
- (Build-stage scratch only, not committed) a temporary model with `StringUUID` + `func.now()` columns used to prove AC-3/AC-4, then removed before the final diff.

## Data and contract changes

None. No public interfaces, schemas, persisted data, config keys, or dependencies change. Tooling-output note (not a contract change): newly generated follow-up project revisions will carry `branch_labels = None` instead of the erroneous `branch_labels = ('project',)`; `down_revision` chaining onto `project@head` is unchanged, and `alembic heads` still reports exactly the template + project heads.

## Test plan

Tests first (build stage writes these before the fix, watches them fail, then fixes):

- T-AC-2 (repro): with the project root present and a model change pending, run `make db-new-project m="..."` — fails before (duplicate-label error), exits 0 after.
- T-AC-3/AC-4 (render assertion): autogenerate a migration for a model with `StringUUID` columns and a `func.now()` server default; assert the output contains no `sa.text('now()')`, renders the default as `sa.func.now()`, and every referenced type is imported. Fails before, passes after.
- T-AC-3: apply that generated migration unedited to an empty SQLite file (`upgrade` + `downgrade`), mirroring the `conftest.py` scratch-SQLite pattern.
- T-AC-1/AC-2/AC-4: `make db-check` passes after the root generation and after each follow-up (covers heads, Postgres scratch upgrade, autogenerate-empty). The repo's `scripts/db-check.test.sh` pattern (stubbed, no network, run in CI job `db-check-test`) is the model if the build stage adds a shell self-test for the Makefile conditional.
- Smoke test (smallest real run of the built artifact the repo documents): `make db-check` from the repo root plus `alembic heads` showing exactly the `template` and `project` heads. Quality gate per `Makefile` + `.github/workflows/ci.yml`: `make db-check`, `make api-lint` (`ruff check` + `ruff format --check`), `make api-test` (`pytest` on the scratch SQLite DB). Web is untouched (`web-build`/`web-test` not needed).

## Risks

- The render hook lives in shared `env.py`, so it also affects template (`db-new`) autogenerate output. Mitigation: render only the portable forms the template migrations already use (`sa.func.now()` precedent); verify with `make db-check`'s autogenerate-empty check that no phantom drift appears.
- Alembic may render `func.now()` differently across versions; if the hook's exact match misses, the `sa.text('now()')` output survives. Mitigation: the render-assertion test fails loudly, and the hook matches on the `Function` element for `now`, not on the rendered string.
- `StringUUID` rendering choice (plain `sa.String(36)` vs. the dialect-branched `PG_UUID`-or-`String` form in `20261122221005_demo_widgets.py`): the dialect-branched form preserves native UUID on Postgres per CONV-DATA-01's intent; either satisfies the ACs as long as imports are emitted and both dialects pass. Build stage picks, both AC-3 and AC-4 prove it.
- Same-second generations colliding on the 14-digit rev id: already handled by the existing retry loop in both `db-new` targets; no new code needed.
- Scope overlap with #1779 (same hook): coordination risk only. This plan requires the observable outcome for project migrations and does not reassign #1779; if #1779 lands first, reuse its hook and add only the `now()` rendering.

## Rollback

Revert the `Makefile` hunk and the `env.py` hook (two files, no data). Delete any scratch revisions generated during verification. Databases that already applied a generated migration roll back with `alembic downgrade -1` on that branch. Nothing in this change alters committed migrations, so `template@head` / `project@head` are unaffected.
