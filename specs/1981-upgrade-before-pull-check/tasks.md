# Tasks: #1981

## Phase 1: Setup and tests first

- [ ] T001 [AC-5] scripts/release-notes.test.sh — add `TEMPLATE_PATHS` and `CHANGELOG.md` to the fixture at the `base` tag so existing ranges keep an unchanged path list; existing assertions still pass
- [ ] T002 [AC-2] scripts/release-notes.test.sh — failing test: added pattern, no CHANGELOG line, expect non-zero exit and the pattern named
- [ ] T003 [P] [AC-3] scripts/release-notes.test.sh — failing test: removed pattern, no CHANGELOG line, expect non-zero exit
- [ ] T004 [AC-4] scripts/release-notes.test.sh — test: changed patterns all mentioned in added CHANGELOG lines, expect exit 0 and the usual report
- [ ] T005 [AC-6] scripts/release-notes.test.sh — edge cases: comment-only edit passes, mention only at BASE fails, partial mention names only the missing pattern, glob characters match literally, missing `TEMPLATE_PATHS` at one ref; update the final PASS line

## Phase 2: Implementation

- [ ] T006 [AC-2] scripts/release-notes.sh — read `TEMPLATE_PATHS` at BASE and HEAD, compute added and removed patterns (ignore blanks and comments)
- [ ] T007 [AC-2] scripts/release-notes.sh — read lines added to `CHANGELOG.md` in `BASE..HEAD`, fail with exit 1 and a message naming each unmentioned pattern before the report prints
- [ ] T008 [AC-5] scripts/release-notes.sh — skip the check when the path list is unchanged; update the header comment (usage and exit codes)
- [ ] T009 [P] [AC-1] docs/UPGRADING.md — section 7: add step 1 "before you pull" naming `apps/api/tests/project/**`, `apps/web/e2e/project/**`, `docs/project/**` and what to move, placed before the merge step
- [ ] T010 [AC-7] docs/UPGRADING.md — section 7: renumber all steps in execution order, name the section 6 rows and sections 2 to 4 steps where they run, remove the old step 6 duplicate
- [ ] T011 [AC-8] docs/UPGRADING.md — add the per-release section convention (before-you-pull, merge, numbered steps, cross-references by section and step)

## Phase 3: Polish

- [ ] T012 [P] [AC-8] docs/FLEET.md — describe the path-list check in the `scripts/release-notes.sh` row and the release-notes enforcement row
- [ ] T013 [P] [AC-9] CHANGELOG.md — name `apps/api/tests/project/**` in the `[0.3.0]` Added entry; add the `[Unreleased]` maintainer-tooling entry (check plus section 7 reorder; no adopter action)
- [ ] T014 [AC-6] scripts/release-notes.test.sh — run `bash scripts/release-notes.test.sh`
- [ ] T015 [AC-4] Makefile — smoke test `make -n release-notes BASE=main HEAD=dev` and `make release-notes BASE=v0.2.0 HEAD=HEAD`; the first exits 0 only after T013; the second exits 0
- [ ] T016 [AC-8] docs — quality gate: `git diff` review, trailing newline check on changed `.sh` and `.md` files (CI job `trailing-newline`), `bash scripts/check-label-contract.sh`
