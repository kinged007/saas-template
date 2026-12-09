# Checklist: #1964

- [x] CHK001 Is every FR covered by at least one AC? (FR-001 AC-1; FR-002 AC-2, AC-4; FR-003 AC-2, AC-3; FR-004 AC-3; FR-005 AC-4; FR-006 AC-5, AC-6; FR-007 AC-6; FR-008 AC-5; FR-009 AC-7; FR-010 AC-8; FR-011 AC-9)
- [x] CHK002 Does every AC appear in at least one task? (AC-1 T004/T016; AC-2 T005/T010/T017; AC-3 T002/T006; AC-4 T001/T011; AC-5 T007/T018/T026; AC-6 T008; AC-7 T009/T019; AC-8 T003/T020/T022; AC-9 T021 to T025)
- [x] CHK003 Are the NATS behaviours the plan relies on verified? (retention change refused, overlapping streams refused, overlapping subjects in one stream refused, empty-subject update allowed, drain and delete of the old stream: run on NATS 2.10)
- [x] CHK004 Does the plan state how a deployed stream is converted without a manual step and without losing pending events? (plan Approach 5)
- [x] CHK005 Is the concurrent-start case defined? (shared `migrate` consumer plus `Nats-Msg-Id` de-duplication; AC-5 test)
- [x] CHK006 Is a previous-release replica restarting mid roll-out defined? (fails loudly on subject overlap; UPGRADING entry T023)
- [x] CHK007 Is rollback written down with data-loss consequence? (plan Rollback)
- [x] CHK008 Are public interface changes backward compatible and listed on the stable surface? (optional `name`; T023)
- [x] CHK009 Is AC-6 measurable without ambiguity? (bus start orders subscriptions before buffered publishes; a consumer created later gets no replay)
- [ ] CHK010 Confirm during build that `deliver_policy=new` does not skip migrated messages when the draining replica creates its consumers first (T007 asserts it)
- [x] CHK011 Are all named files confirmed to exist? (checked with ls/grep for factory.py, bus.py, inprocess.py, nats.py, subjects.py, workflows/__init__.py, the four test doubles, docs files)
- [x] CHK012 Is the quality gate sourced from the repo? (Makefile `api-lint`, `api-test`, `api-test-nats`; AGENTS.md quality table)
