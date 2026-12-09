# Tasks: #1964

## Phase 1 - Setup and tests first
- [ ] T001 [AC-4] apps/api/tests/test_events.py — registry tests: several names on one subject, duplicate `(subject, name)` raises, name defaults to function name
- [ ] T002 [P] [AC-3] apps/api/tests/test_events.py — in-process tests: two handlers on one subject each run once; a failing handler does not affect the other
- [ ] T003 [AC-8] apps/api/tests/test_events.py — extend `test_workflow_registry_wiring`: every durable subject in `Subjects.ALL` has at least one handler; a fan-out subject can have several
- [ ] T004 [P] [AC-1] apps/api/tests/test_nats_integration.py — adopter subject delivered to its project handler (`demo.ping` shape)
- [ ] T005 [P] [AC-2] apps/api/tests/test_nats_integration.py — template and project handler on `workspaces.created`, each once
- [ ] T006 [P] [AC-3] apps/api/tests/test_nats_integration.py — failing project handler is redelivered, template handler not re-run
- [ ] T007 [P] [AC-5] apps/api/tests/test_nats_integration.py — conversion from the previous release's stream (work-queue, pending messages, old consumer), idempotent restart, concurrent start
- [ ] T008 [P] [AC-6] apps/api/tests/test_nats_integration.py — event kept with no consumer; later handler gets no replay
- [ ] T009 [P] [AC-7] apps/api/tests/test_nats_integration.py — uncoverable subject raises `SubscriptionError` naming the subject
- [ ] T010 [AC-2] apps/api/tests/test_nats_integration.py — update stream constants and `clean_stream` fixture for the new stream

## Phase 2 - Implementation
- [ ] T011 [AC-4] apps/api/src/events/factory.py — registry entries per subject with `name`; duplicate check; `wire()` passes `name`
- [ ] T012 [AC-4] apps/api/src/events/bus.py — `subscribe(..., name=None)` on the ABC and docstring
- [ ] T013 [P] [AC-3] apps/api/src/events/inprocess.py — queues and tasks per `(subject, name)`
- [ ] T014 [P] [AC-3] apps/api/src/workflows/__init__.py — `functools.wraps` in `_with_webhooks`; docstring and comment updates
- [ ] T015 [P] [AC-3] apps/api/tests/bus_doubles.py, apps/api/tests/test_conversation_message_durable.py, apps/api/tests/test_conversation_renamed.py, apps/api/tests/test_conversation_message_live.py — doubles accept `name`
- [ ] T016 [AC-1] apps/api/src/events/nats.py — new stream name and limits retention; subject set from registered durable subjects; union update for later subjects
- [ ] T017 [AC-2] apps/api/src/events/nats.py — per-handler durable consumers with `deliver_policy=new`; remove `_recover_stale_consumers`
- [ ] T018 [AC-5] apps/api/src/events/nats.py — conversion: detect work-queue stream, empty its subjects, create the new stream, create consumers, drain by republish with `Nats-Msg-Id`, delete the old stream when empty
- [ ] T019 [AC-7] apps/api/src/events/nats.py — `SubscriptionError` naming the subject when the stream cannot cover it
- [ ] T020 [AC-8] apps/api/src/events/subjects.py — update the contract docstring

## Phase 3 - Polish
- [ ] T021 [AC-9] docs/ARCHITECTURE.md — section 6 (stream, retention, consumers, several handlers, subject contract table text)
- [ ] T022 [AC-8] docs/architecture/CONVENTIONS.md — rewrite CONV-EVT-03 and its check; update the CI candidates row
- [ ] T023 [AC-9] docs/UPGRADING.md — stream conversion entry (automatic steps, what the operator sees, finish the roll-out, rollback) and the stable-surface lines for `register` and `EventBus.subscribe`
- [ ] T024 [AC-9] .agents/areas/api-events.md — remove or correct the pitfall about editing `workflows/__init__.py`
- [ ] T025 [AC-9] PR body — `Area: api` and a `Release-note:` line (done when the PR is opened by the build stage)
- [ ] T026 [AC-5] smoke test and quality gate — `make api-test-nats`, then `make api-lint` and `make api-test`
