# Tasks: #1964

## Phase 1 - Setup and tests first
- [ ] T001 [AC-4] apps/api/tests/test_events.py — registry tests: several names on one subject, duplicate `(subject, name)` raises, lambda and partial raise without `name=`, valid explicit name accepted
- [ ] T002 [P] [AC-3] apps/api/tests/test_events.py — in-process: two handlers on one subject each run once; a failing handler does not affect the other
- [ ] T003 [P] [AC-2] apps/api/tests/test_events.py — in-process: template and project handler wired on `workspaces.created`, creating a workspace runs each exactly once
- [ ] T004 [AC-8] apps/api/tests/test_events.py — extend `test_workflow_registry_wiring`: every durable subject in `Subjects.ALL` has at least one handler; a fan-out subject can have several
- [ ] T005 [P] [AC-1] apps/api/tests/test_nats_integration.py — adopter subject delivered to its project handler (`demo.ping` shape)
- [ ] T006 [P] [AC-2] apps/api/tests/test_nats_integration.py — template and project handler on `workspaces.created` over NATS, each once
- [ ] T007 [P] [AC-3] apps/api/tests/test_nats_integration.py — failing project handler is redelivered, template handler not re-run
- [ ] T008 [P] [AC-5] apps/api/tests/test_nats_integration.py — work-queue `SPROUTKIT` makes `start()` raise naming the stream and UPGRADING section 6; fresh stream is limits with `max_age` and no `max_msgs`; second start changes nothing
- [ ] T009 [P] [AC-5] apps/api/tests/test_nats_integration.py — stored `demo.ping` plus needed `demo.>` reconciles to `demo.>`; a rejected update raises naming the subjects
- [ ] T010 [P] [AC-6] apps/api/tests/test_nats_integration.py — publish between stream creation and consumer creation is delivered; a handler added later on an existing stream gets no earlier events
- [ ] T011 [P] [AC-7] apps/api/tests/test_nats_integration.py — uncoverable subject raises `SubscriptionError` naming it
- [ ] T012 [AC-5] apps/api/tests/test_nats_integration.py — update stream constants and the `clean_stream` fixture for limits retention

## Phase 2 - Implementation
- [ ] T013 [AC-4] apps/api/src/events/factory.py — registry entries per subject with validated `name`; duplicate check; `wire()` passes `name`
- [ ] T014 [AC-4] apps/api/src/events/bus.py — `subscribe(..., name="default")` on the ABC and docstring
- [ ] T015 [P] [AC-3] apps/api/src/events/inprocess.py — queues and tasks per `(subject, name)`
- [ ] T016 [P] [AC-3] apps/api/src/workflows/__init__.py — `functools.wraps` in `_with_webhooks`; docstring and comment updates
- [ ] T017 [P] [AC-3] apps/api/tests/bus_doubles.py, apps/api/tests/test_conversation_message_durable.py, apps/api/tests/test_conversation_renamed.py, apps/api/tests/test_conversation_message_live.py — doubles accept `name`
- [ ] T018 [AC-1] apps/api/src/events/nats.py — limits retention with `max_age` only; subject set from registered durable subjects; minimal-set reconcile on every start
- [ ] T019 [AC-2] apps/api/src/events/nats.py — per-handler durable consumers; `deliver_policy=all` on a stream created by this start, `new` otherwise; remove `_recover_stale_consumers`
- [ ] T020 [AC-5] apps/api/src/events/nats.py — raise on a work-queue stream with the stream name and UPGRADING section 6 reference
- [ ] T021 [AC-7] apps/api/src/events/nats.py — `SubscriptionError` naming the subject; reconcile failure names the subjects and the recovery
- [ ] T022 [AC-8] apps/api/src/events/subjects.py — update the contract docstring

## Phase 3 - Polish
- [ ] T023 [AC-9] docs/ARCHITECTURE.md — section 6 (stream, retention and age bound, per-handler consumers, several handlers, subject contract text)
- [ ] T024 [AC-8] docs/architecture/CONVENTIONS.md — rewrite CONV-EVT-03 and its check; update the CI-candidates row
- [ ] T025 [AC-5] docs/UPGRADING.md — section 6 NATS row: drain and delete `SAAS_TEMPLATE` (and a dev work-queue `SPROUTKIT`), new stream and retention, skipped-step error, recovery, rollback
- [ ] T026 [AC-9] docs/UPGRADING.md — section 4 stable-surface lines for `register` and `EventBus.subscribe` (optional `name`)
- [ ] T027 [AC-9] .agents/areas/api-events.md — remove or correct the pitfall about editing `workflows/__init__.py`
- [ ] T028 [AC-9] PR body — `Area: api` and a `Release-note:` line naming the manual stream step
- [ ] T029 [AC-5] smoke test and quality gate — `make api-test-nats`, `make api-lint`, `make api-test`
