# Tasks — #1893 second release tag (v0.2.0)

Phases: Setup and facts first, Implementation, Polish. `[P]` = parallelisable
with neighbours (different files/refs, no dependency).

## Setup and facts first

- [x] T001 [AC-1, AC-3] Workspace facts — `git fetch --tags`, record `git rev-parse dev` (=`d6bd2c8`), `git tag --list "v*"` (`v0.1.0` only), `gh release list` (empty), `git merge-base --is-ancestor v0.1.0 dev; echo $?` (exit 1, diverged as described); #1880 merged with base `dev`, no `origin/main` — adopter branch still `dev`.
- [x] T002 [P] [AC-2] Published-baseline guard — save `sha256sum` of the current `## [0.1.0] - 2026-11-20` section of `CHANGELOG.md` so the edit can be proven byte-identical afterwards. Baseline: `73b6b35b…` (`/tmp/opencode/c1893/baseline-010.txt`).
- [x] T003 [P] [AC-4] QA readiness — confirm the four verify commands resolve to Makefile targets (`make db-check`, `make api-test`, `make web-build`, `make web-test`) and note their CI job counterparts in `.github/workflows/ci.yml` (`db-check`, `api-test`, `web-<matrix.command>`); prepare an empty scratch dir outside the worktree for the seeded copy (`/tmp/opencode/qa-1893`).

## Implementation

- [x] T004 [AC-2] `CHANGELOG.md` — add dated `## [0.2.0]` entry covering the seven update-path slices grouped by touched area, plus per-tag seed-commit note (`v0.1.0 → 779577e`; `v0.2.0 → d6bd2c8`) and adopter-branch note (`dev` until first promotion lands); leave `[0.1.0]` section untouched; fold the `[Unreleased]` `TEMPLATE_PATHS` bullet into the new entry and leave `[Unreleased]` empty (review F1). Build the content from dev history of the seven slices, NOT from `git log v0.1.0..dev` (diverged base).
- [x] T005 [AC-2] `CHANGELOG.md` guard — re-hash the `[0.1.0]` section and prove byte-identical to the T002 baseline (`73b6b35b…` both sides).
- [x] T006 [AC-1] Cut tag `v0.2.0` — annotated tag on `dev`'s head SHA recorded in T001 (`d6bd2c8`); verify with `git merge-base --is-ancestor v0.2.0 dev` (or against `main` if #1880 landed mid-work per T001). Verified exit 0, tag pushed.
- [x] T007 [AC-3] GitHub release for `v0.2.0` — exactly one published (non-draft) release; notes state `v0.1.0` left exactly as published, name the seed commit of each tag, and state adopters pull `dev` until the first promotion lands. `gh release view` shows `isDraft:false, isPrerelease:false`.
- [x] T008 [AC-4, AC-6] Seeded-copy QA — in the scratch dir, seed from `v0.1.0` following `docs/UPGRADING.md` §1 verbatim, then take `v0.2.0` per §2 (one-time `--allow-unrelated-histories` first sync), observing extension seams, project Alembic branch, and `TEMPLATE_PATHS` manifest present after the merge. 113 add/add conflicts (diverged histories, fresh seed with no customizations) resolved to the tag side, no markers left, merge committed.
- [x] T009 [AC-4] Four verify commands in the seeded copy — run `make db-check`, `make api-test`, `make web-build`, `make web-test`, record each exit code, and paste commands + exit codes in an issue comment. All exit 0: db-check (migration chain clean), api-test (982 passed, 10 skipped), web-build (built in 19.91s), web-test (266 pass, 0 fail). `make web-install` run once first (fresh seed has no `node_modules`; env setup, not a guide step).

## Polish

- [x] T010 [AC-5] Commit trailers — squash commit carries exactly one `Area: infra` line and one `Release-note:` line per `docs/product/ADMISSION.md` Gate 2 (no `apps/` renames, so no `old → new` list needed). In commit `e7ad58c` and the PR body.
- [x] T011 [AC-1, AC-3] Smoke test — `git merge-base --is-ancestor v0.2.0 dev && gh release view v0.2.0 --json tagName,isDraft` passes (ancestry true, published release). Re-verified 2026-12-01: ancestor of `origin/dev` (`d6bd2c8`, unchanged), one release, `isDraft:false`.
- [x] T012 [Polish] Quality gate for a docs/release change — `git status --short` shows only `CHANGELOG.md` staged intent (tag/release are refs, not files); run the repo's cheapest relevant check (`./scripts/check-label-contract.sh`, from CI) and confirm no code gate regressed. Exit 0, status clean.
