# Tasks: #1889 host-enforced branch model

Phase 1: setup and tests first. Phase 2: implementation (live-repo operations, then docs).
Phase 3: polish (docs, smoke test, quality gate). `[P]` tasks touch different objects and can
run in parallel. Every AC appears in at least one task.

## Phase 1 — Setup and tests

- [x] T001 [P] [AC-7] live repo reads — capture baseline: branch list, `allow_rebase_merge` /
  `delete_branch_on_merge`, existing rulesets, exact required-check names, `FLEET_TOKEN` identity
- [x] T002 [P] [AC-4] `scripts/test_merge_queue.py`, `scripts/branch-guard.test.sh`,
  `scripts/source-guard.test.sh` — run existing suites; lock in advisory-default gate-5 behavior

## Phase 2 — Implementation

- [x] T003 [P] [AC-1] live repo `main` ruleset — require PR + 1 review + merge-commits-only +
  required `ci`/`e2e`/`source-guard` checks, block force push/deletion; verify or record detective-only
- [x] T004 [P] [AC-3] live repo `staging` ruleset — block force push/deletion, restrict updates to
  the fleet identity; verify or record detective-only
- [x] T005 [P] [AC-2] live repo `dev` ruleset — require PR + squash-only + required `ci`, block force
  push/deletion, fleet-identity bypass for the automated revert; verify or record detective-only
- [x] T006 [P] [AC-5] live repo settings — PATCH `allow_rebase_merge=false`,
  `delete_branch_on_merge=true`; confirm `staging` survives promotion merges
- [x] T007 [P] [AC-4] `docs/FLEET.md` merge-rules — state the exact `--enforce-approval` flip
  condition (once reviewer identity differs from PR author); keep `merge-queue.yml` advisory now
- [x] T008 [P] [AC-6] live repo branches — delete remote branches with no open PR, never
  `dev`/`staging`/`main`; verify before/after lists
- [x] T009 [AC-7,AC-8] `docs/FLEET.md` Enforcement + checks tables — per-rule host vs
  detective-only mode with covering guard; add ruleset/verification commands

## Phase 3 — Polish

- [x] T010 [AC-7] quality gate + smoke — `make label-contract`, guard self-tests, `test_merge_queue.py`,
  trailing-newline on edited files; smoke: `gh api` settings/branches/rulesets reads from the checks table
- [x] T011 [AC-9] repo-wide `grep` audit — queue/guard/promotion automation authenticates as the single
  fleet identity; no machine-user credential present
