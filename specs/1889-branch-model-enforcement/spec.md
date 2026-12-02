# Feature Specification: Host-enforced branch model with single fleet identity

**Issue**: #1889  **Status**: Clarified  **Areas**: area:infra-ci

## User Scenarios and Testing

### User Story 1 - Protected branch accepts only reviewed promotion merges (Priority: P1)

The maintainer promotes the release-candidate branch into the protected branch through a promotion PR. The hosting platform itself requires a pull request, one approving review, merge commits only, green continuous-integration, green end-to-end, and a passing source-guard check, and it refuses force pushes, branch deletion, and any other merge path.

**Independent test**: attempt a direct push to the protected branch and open a promotion PR from a wrong head; both are refused by the platform. Open a proper promotion PR with approvals and green checks; it merges.

**Acceptance scenarios**:
1. Given a direct push to the protected branch, When the push reaches the host, Then the host refuses it.
2. Given a promotion PR from the release-candidate branch with one approving review and green required checks, When it is merged, Then the merge succeeds as a merge commit.
3. Given a PR into the protected branch from any head other than the release-candidate branch, When evaluated, Then it cannot merge (the source guard fails it and reroutes it).

### User Story 2 - Integration branch accepts only queue squash merges (Priority: P1)

Contributors land changes on the integration branch only through the merge queue as squash merges from approved PRs. The platform requires a pull request, squash merges only, and green continuous-integration, and refuses force pushes and deletion. The fleet identity may bypass the pull-request requirement solely so the queue's automated revert of a red integration head can land directly.

**Independent test**: attempt a direct push and a force push to the integration branch; both are refused. Run the queue's red-head recovery; its revert commit lands.

**Acceptance scenarios**:
1. Given a direct push to the integration branch from any identity other than the fleet identity, When the push reaches the host, Then the host refuses it.
2. Given a merge into the integration branch attempted with a non-squash method, When requested, Then the host refuses it.
3. Given the integration head is red because of the newest queue commit, When the queue pushes its automated revert, Then the revert lands on the integration branch.

### User Story 3 - Release-candidate branch accepts only promotion updates (Priority: P1)

The release-candidate branch moves only by promotion from the integration branch. The platform refuses force pushes and deletion on it and refuses updates from any identity other than the fleet identity.

**Independent test**: attempt a force push and a delete of the release-candidate branch, and a push from a non-fleet identity; all are refused. A promotion update from the fleet identity succeeds.

**Acceptance scenarios**:
1. Given a force push or delete targeting the release-candidate branch, When it reaches the host, Then the host refuses it.
2. Given an update to the release-candidate branch from an identity other than the fleet identity, When it reaches the host, Then the host refuses it.

### User Story 4 - Approval gate blocks while identities are shared, enforces once they differ (Priority: P1)

While the fleet acts under one shared identity, the merge queue treats a missing approval as advisory and merges anyway. Once the reviewer identity differs from the PR author identity, the queue treats a missing approval as blocking and routes the PR back for review.

**Independent test**: with a single shared identity, queue a PR with no approval at its head; it merges with the advisory note. With distinct reviewer and author identities and enforcement active, queue an unapproved PR; it is blocked and routed for review.

**Acceptance scenarios**:
1. Given one shared identity for author and reviewer and an unapproved PR at its head, When the queue evaluates it, Then the approval gate is advisory and the merge proceeds.
2. Given distinct reviewer and author identities with enforcement active and an unapproved PR at its head, When the queue evaluates it, Then the merge is blocked and the PR is routed for review.
3. Given distinct reviewer and author identities with enforcement active and an approval at the current head, When the queue evaluates it, Then the merge proceeds.

### User Story 5 - Repository merge settings match the branch model (Priority: P2)

Rebase merging is disabled repository-wide, merged PR head branches are deleted automatically, and the release-candidate branch is never deleted as a side effect of merging a promotion.

**Independent test**: inspect the repository settings; rebase merging is off and automatic branch deletion is on. Merge a promotion; the release-candidate branch still exists afterwards.

**Acceptance scenarios**:
1. Given the repository settings, When inspected, Then rebase merging is disabled and automatic deletion of merged head branches is enabled.
2. Given a merged promotion PR, When the merge completes, Then the release-candidate branch still exists (either excluded from automatic deletion or never used as the promotion head).

### User Story 6 - Stale remote branches are removed (Priority: P2)

Remote branches that have no open pull request are deleted, so the branch list holds only live work plus the long-lived branches. The three long-lived branches are never deleted by the cleanup.

**Independent test**: list remote branches with no open PR, run the cleanup, and list again; they are gone while the long-lived branches remain.

**Acceptance scenarios**:
1. Given a remote branch with no open pull request, When the cleanup runs, Then the branch is deleted.
2. Given the three long-lived branches, When the cleanup runs, Then all three still exist.

### User Story 7 - Every rule is verified, gaps stay guarded (Priority: P1)

Each platform rule is verified at setup time. Where the hosting plan cannot express a rule (limits on private personal-account repositories), the existing detective guards keep covering it and the gap is recorded.

**Independent test**: walk the enforcement table rule by rule against the live repository; each rule is either observed enforced or explicitly listed as detective-only with the guard that covers it.

**Acceptance scenarios**:
1. Given each rule in the enforcement table, When checked against the live repository at setup, Then it is either observed enforced or recorded as detective-only.
2. Given a rule the host cannot express, When any violating push occurs, Then the detective branch guard still reports it.

## Requirements

- **FR-001**: The system MUST use the existing maintainer credential as the single fleet identity for all queue checkouts, pushes, and merges; no separate machine user is created.
- **FR-002**: The protected branch MUST require a pull request, one approving review, merge commits only, green continuous-integration, green end-to-end, and a passing source-guard check, and MUST refuse force pushes and deletion.
- **FR-003**: The release-candidate branch MUST refuse force pushes and deletion and MUST refuse updates from any identity other than the fleet identity.
- **FR-004**: The integration branch MUST require a pull request, squash merges only, and green continuous-integration, MUST refuse force pushes and deletion, and MUST permit the fleet identity to bypass the pull-request requirement for the automated revert path.
- **FR-005**: The repository MUST disable rebase merging and MUST enable automatic deletion of merged head branches while keeping the release-candidate branch exempt (either excluded from deletion or never used as a promotion head).
- **FR-006**: The merge queue MUST treat a missing approval at the PR head as blocking and route the PR for review when the reviewer identity differs from the PR author identity, and as advisory otherwise.
- **FR-007**: Remote branches with no open pull request MUST be deleted by the cleanup, and the cleanup MUST never delete the three long-lived branches.
- **FR-008**: Every rule MUST be verified against the live repository at setup; each rule the host cannot express MUST remain covered by the detective branch guard, which stays in place.
- **FR-009**: The fleet documentation MUST state for every branch-model rule whether it is host-enforced or detective-only and which guard covers the detective ones.

## Acceptance Criteria

- **AC-1**: Direct pushes to the protected branch are refused by the host; proper promotion PRs with review and green checks merge as merge commits (covers FR-002).
- **AC-2**: Direct and force pushes to the integration branch from non-fleet identities are refused; non-squash merges are refused; the queue's automated revert lands (covers FR-004).
- **AC-3**: Force push, deletion, and non-fleet-identity updates targeting the release-candidate branch are refused; fleet-identity promotion updates succeed (covers FR-003).
- **AC-4**: Under one shared identity an unapproved PR still merges with an advisory note; with distinct reviewer/author identities and enforcement active an unapproved PR is blocked and routed for review, and an approved-at-head PR merges (covers FR-006).
- **AC-5**: Rebase merging is disabled, automatic head-branch deletion is enabled, and the release-candidate branch survives promotion merges (covers FR-005).
- **AC-6**: After cleanup, no remote branch without an open PR remains, and all three long-lived branches exist (covers FR-007).
- **AC-7**: A setup-time verification record shows each rule as host-enforced or detective-only; every detective-only rule names its guard and the detective branch guard remains active (covers FR-008).
- **AC-8**: The fleet documentation lists each branch-model rule with its enforcement mode and covering guard (covers FR-009).
- **AC-9**: All queue, guard, and promotion automation authenticates as the single fleet identity with no machine-user credential present (covers FR-001).

## Edge Cases

- The host plan refuses push restrictions or bypass grants on a private personal-account repository: the rule is recorded as detective-only and the detective guard keeps reporting violations.
- The release-candidate branch would be deleted by automatic head-branch deletion on promotion merge: promotions are opened from a throwaway branch or the branch is excluded from deletion.
- A single shared identity makes author and approver indistinguishable: enforcement stays advisory until the reviewer identity differs, so the queue never deadlocks on self-approval.
- The bypass grant on the integration branch is scoped to the fleet identity only; contributor identities gain no direct-push path.
- A branch gains a newly opened PR while cleanup runs: branches with an open PR at check time are kept.
- A promotion PR edits the guards themselves: evaluation still uses the trusted base-branch logic and executes no PR-supplied code.

## Out of Scope

- Creating a separate machine user or fleet credential; the single existing credential is used.
- The promotion workflow itself and its schedule (tracked separately).
- Changes to merge-queue gates other than the approval gate, and changes to product behavior.
- Switching the default branch; the default-branch move follows the first promotion landing.
- Granting the fleet identity any scope beyond what the queue, promotion, and guards need.

## Clarifications

- Q: Should a separate machine user with a fine-grained credential be created for the fleet, or should the existing credential serve as the fleet identity? -> A: Use the existing credential as the single fleet identity; no machine user is created (chosen by person, the repository owner, in the maintainer decision comment).
- Q: Should approval enforcement be activated now or only once the reviewer identity differs from the PR author? -> A: Enforcement activates once the reviewer identity differs; while one shared identity is used the gate stays advisory (chosen by person, the repository owner, in the maintainer decision comment).
