# Plan: Host-enforced branch model with single fleet identity

Spec: `spec.md` in this directory (Status Clarified; requirements taken from the spec, not redefined here).
Branch reality this plan relies on (all confirmed with `ls`/`grep` before writing):
`--enforce-approval` already exists in `scripts/merge_queue.py` (argparse line 663,
`evaluate_gates`/`failure_action`) and is unit-tested in `scripts/test_merge_queue.py`
(run: `python3 scripts/test_merge_queue.py`); `.github/workflows/merge-queue.yml` only
mentions it in a comment and runs bare `python3 scripts/merge_queue.py`. There is no
ruleset infrastructure in the repo (`infra/terraform/` holds only `aws/`), so rulesets and
repo settings are live-repo API operations, not repo files. `docs/FLEET.md` already documents
the fleet-token credential, the advisory approval gate, and the repo-settings commands.

## Approach

Do the enforcement where the host can express it and write down where it cannot. The
design is deliberately thin:

1. Create (or confirm) the three branch rulesets and the repository merge settings with
   `gh api` against the live repository, then verify each rule by reading it back and, where
   safe, by attempting the refused operation. Anything the host plan refuses (expected on a
   private personal-account repository: push restrictions, bypass grants) is recorded as
   detective-only with `branch-guard.yml`/`source-guard.yml` explicitly named as the cover.
   `branch-guard.yml` stays active regardless.
2. Change no merge-queue behavior. Under the current single shared identity the approval gate
   must stay advisory (spec edge case: enforcement now would deadlock self-approval), so
   `merge-queue.yml` keeps running without `--enforce-approval`; the plan only tightens the
   documented flip condition (pass the flag once the reviewer identity differs from the
   PR author). The flag, the gate logic, and its tests already exist.
3. Record everything in `docs/FLEET.md`: extend the Enforcement table with a per-rule
   host-vs-detective mode and extend the setup-checks table with the ruleset/verification
   commands. That table is the setup-time verification record (AC-7) and the per-rule
   enforcement-mode list (AC-8) in one place, so no new file is needed.
4. Run stale-branch cleanup as a live-repo `gh` operation (delete remote branches with no
   open PR, never `dev`/`staging`/`main`) and document the command as a manual fallback.

## Files to change

- `docs/FLEET.md` — Enforcement table: add enforcement mode per rule (host-enforced vs
  detective-only + covering guard); checks table: add ruleset and repo-setting verification
  commands; merge-rules section: state the exact `--enforce-approval` flip condition; manual
  fallbacks: add the stale-branch cleanup command.
- `.github/workflows/merge-queue.yml` — verify-only: confirm the gate-5 comment still names
  the flip condition correctly. No behavior change expected; touch only if the comment is stale.
- Live-repo objects (operations, not files): three rulesets (`main`, `staging`, `dev`),
  repository settings (`allow_rebase_merge=false`, `delete_branch_on_merge=true`), deleted
  stale remote branches.

## Data and contract changes

None. No public interfaces, schemas, persisted data, or dependency changes. The only contract
surface is operational: required-check names referenced by the `main`/`dev` rulesets must match
the check names the workflows actually publish (`ci` jobs, `e2e` job `web-e2e`, `source-guard`
job `source-guard`); exact names are confirmed at setup with `gh api` before the rulesets are
written. No label, workflow-trigger, or `.agents/` contract changes.

## Test plan

No new unit tests: gate-5 advisory/enforcing behavior is already covered by
`scripts/test_merge_queue.py`, and both guards have self-tests. The build runs the existing
suites plus live-repo verification, per AC:

- AC-1: read back the `main` ruleset (`gh api repos/{owner}/{repo}/rulesets`); attempt a direct
  push to `main` and confirm refusal, or record detective-only with `branch-guard` cover.
- AC-2: read back the `dev` ruleset (PR + squash-only + required `ci`, no force push/deletion,
  fleet bypass); confirm a non-squash merge is refused and the queue revert path is permitted
  for the fleet identity, or record detective-only.
- AC-3: read back the `staging` ruleset (fleet-identity-only updates, no force push/deletion);
  attempt a non-fleet update and confirm refusal, or record detective-only.
- AC-4: run `python3 scripts/test_merge_queue.py` (covers advisory default and enforcing mode);
  confirm `merge-queue.yml` runs without `--enforce-approval` under the single identity.
- AC-5: `gh api repos/{owner}/{repo} --jq '[.allow_rebase_merge,.delete_branch_on_merge]'`
  reads `[false,true]`; confirm `staging` survives a promotion merge (throwaway promotion head
  or exclusion).
- AC-6: list remote branches and open PRs before/after cleanup; confirm no PR-less branch
  remains and `dev`/`staging`/`main` exist.
- AC-7: the updated `docs/FLEET.md` Enforcement + checks tables name every rule as
  host-enforced or detective-only with its guard; `branch-guard.yml` still triggers on
  `dev, staging, main`.
- AC-8: same tables reviewed for completeness (every Enforcement-table rule has a mode).
- AC-9: `grep` audit that queue/guard/promotion automation uses `FLEET_TOKEN`/`GITHUB_TOKEN`
  only and no machine-user credential exists.
- Smoke test (smallest real run the repo documents): the FLEET.md checks-table reads —
  `gh api repos/{owner}/{repo} --jq '[.allow_rebase_merge,.delete_branch_on_merge]'`,
  `gh api repos/{owner}/{repo}/branches/dev --jq .name` (and `staging`), `gh secret list |
  grep -w FLEET_TOKEN` — plus `make label-contract` to prove the docs edit keeps the label
  contract green.

## Risks

- R-1 Private-plan limits: the host may refuse push restrictions or bypass grants, leaving
  rules partially detective-only. Mitigation: verify each rule at setup; never weaken
  `branch-guard.yml`.
- R-2 Required-check name drift: a ruleset referencing a renamed check blocks all merges.
  Mitigation: read live check names first; prefer a verify-before-write order.
- R-3 `delete_branch_on_merge` deleting `staging` after a promotion merge. Mitigation:
  throwaway promotion head (or explicit exclusion) verified in AC-5 before enabling.
- R-4 Cleanup racing a newly opened PR. Mitigation: keep branches with an open PR at check
  time; re-list immediately before deleting.
- R-5 Flipping `--enforce-approval` too early deadlocks the queue on self-approval under one
  identity. Mitigation: this plan does not flip it; the flip is documented as conditional on
  distinct reviewer/author identities.

## Rollback

Rulesets and repo settings are API objects: disable or delete each ruleset by ID and re-PATCH
the repo settings to prior values; no migration involved. A wrongly deleted branch is
re-created from the last known SHA (CI run, promotion log, or local fetch). A bad `FLEET.md`
edit is reverted with `git revert`. `branch-guard.yml`/`source-guard.yml` are untouched, so
detection keeps working through any rollback.
