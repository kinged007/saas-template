# Checklist: #1889 spec and plan review

- [x] CHK001 Is each AC measurable on the live repository? Yes — every AC verifies with a `gh api`
  read-back or a refused-operation attempt, per the plan test table.
- [x] CHK002 Does every FR have at least one task? Yes — FR-001→T011, FR-002→T003, FR-003→T004,
  FR-004→T005, FR-005→T006, FR-006→T002+T007, FR-007→T008, FR-008→T001+T009+T010, FR-009→T009.
- [x] CHK003 Does every AC have at least one task? Yes — AC-1→T003, AC-2→T005, AC-3→T004,
  AC-4→T002+T007, AC-5→T006, AC-6→T008, AC-7→T001+T009+T010, AC-8→T009, AC-9→T011.
- [x] CHK004 Is keeping `--enforce-approval` off consistent with FR-006/AC-4? Yes — the spec edge
  case keeps the gate advisory under one shared identity to avoid self-approval deadlock; the flag,
  gate logic, and tests already exist, so no code change is needed until identities differ.
- [x] CHK005 Does the plan avoid creating a machine user (FR-001, out of scope)? Yes — T011 audits
  that only the existing credential is used; no creation task exists.
- [x] CHK006 Are all named files/functions confirmed? Yes — every path was confirmed with `ls`/`grep`
  (`scripts/merge_queue.py:663` flag, `scripts/test_merge_queue.py` runner line, `merge-queue.yml:46-49`
  comment, `docs/FLEET.md` tables); rulesets/settings/branches are live-repo API objects, not files.
- [x] CHK007 Does the verification record (AC-7) have a home? Yes — the extended `docs/FLEET.md`
  Enforcement + checks tables; no new file needed.
- [x] CHK008 Are private-plan host limits handled? Yes — T003–T005 verify-or-record-detective-only,
  and `branch-guard.yml` stays active as the fallback (FR-008).
- [x] CHK009 Is rollback safe? Yes — rulesets/settings are reversible API objects, deleted branches
  recoverable from CI/promotion SHAs, docs revertable; guards stay untouched throughout.
- [x] CHK010 Is the smoke test the smallest real run the repo documents? Yes — the FLEET.md
  checks-table `gh api` reads plus `make label-contract`; no new harness.
