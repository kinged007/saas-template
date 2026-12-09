# Plan: Adopter events on NATS (#1964)

Source: `spec.md` (Status: Clarified). Area: api-events (`.agents/areas/api-events.md`).
Conventions touched: CONV-EVT-03 (rewritten), CONV-EVT-04, CONV-EVT-06, CONV-EVT-07 (read for the new tests).

## Approach

1. **Handler identity.** `WorkflowRegistry.register(subject, handler, *, fanout=False, name=None)` stores a list of entries per subject. `name` defaults to `handler.__name__`. A second entry with the same `(subject, name)` raises `ValueError` (FR-005). The template's `_with_webhooks` wrapper uses `functools.wraps` so each wrapped template handler keeps its own name. `wire()` passes `name` to `bus.subscribe`. `EventBus.subscribe` gains an optional keyword `name: str | None = None` (backward compatible; it is on the stable-surface list in `docs/UPGRADING.md` section 4, so the entry there is updated).
2. **In-process bus.** Keep queues and consumer tasks per `(subject, name)` instead of per subject, so a second handler no longer replaces the first and a failing handler only logs. `unsubscribe` removes its own entry.
3. **NATS stream.** Stream `SPROUTKIT` keeps its name only if it is already converted; the stream becomes `limits` retention with `max_age` 7 days and `max_msgs` 10000 (the existing bound). Its subjects are the template wildcards plus every registered durable subject that no template wildcard covers (NATS rejects a subject that overlaps another subject in the same stream, verified on NATS 2.10). Subjects are known at `start()` because the registry wires before the bus starts; a subscription for a new subject after start adds it with `update_stream` using the union of existing and needed subjects, so replicas with different registered sets never remove each other's subjects.
4. **Consumers.** One durable consumer per handler: `st-<subject with dots as dashes>-<name>`, `deliver_policy=new` on first creation (FR-007), same ack settings as today. Replicas share the consumer by name, as today. `_recover_stale_consumers` is removed: it exists only because work-queue streams allow one consumer per filter subject.
5. **Conversion of a deployed stream (FR-008).** NATS refuses to change retention to or from work-queue and refuses a second stream that overlaps the old one (both verified: err 10052, err 10065), so the conversion is a sequence:
   1. Detect an old stream: `SPROUTKIT` exists with `retention=workqueue`.
   2. Set the old stream's subjects to empty with `update_stream` (verified allowed), then create the new stream `SPROUTKIT_EVENTS` with the template and project subjects. From this moment publishes go to the new stream.
   3. Apply the subscriptions (new consumers on the new stream, created before any migrated message is published).
   4. Drain the old stream with one shared pull consumer (`migrate`): republish each stored message to its original subject on the new stream with `Nats-Msg-Id = <old stream>-<sequence>` (server de-duplication makes two replicas draining at once safe), then ack. Delete the old stream when it holds no messages and no pending acks.
   The old stream name is replaced by the new name so the old and the new stream never need the same name at once, and a replica of the previous release that restarts during the roll-out fails loudly: its `update_stream` to the template subjects overlaps the new stream (err 10065) and `start()` raises. `docs/UPGRADING.md` tells the operator to finish the roll-out.
   Everything runs inside `_ensure_stream`/`start()`; a second start finds no old stream and does nothing (AC-5).
6. **Loud failure (FR-009).** A subscription whose subject is not covered by the stream and cannot be added (for example `update_stream` rejected) raises `SubscriptionError` naming the subject.
7. **Project demo.** `project/workflows.py` already registers `demo.ping`; it keeps working unchanged and becomes the AC-1 subject. A project handler on `workspaces.created` is added in the tests only (not in the shipped demo) to avoid changing adopter-visible behaviour.
8. **Docs and convention.** CONV-EVT-03 becomes: every durable subject has at least one workflow; a handler is registered through `registry.register`; `(subject, name)` is unique. Its check is `test_workflow_registry_wiring` extended to assert that every durable subject in `Subjects.ALL` has at least one entry, a fan-out subject can have several, and a duplicate raises. The tracked "CI check candidates" row for CONV-EVT-03 is updated.

Decisions taken here (not in the spec, recorded because they affect the design): new stream name `SPROUTKIT_EVENTS`; 7 days age bound; handler name defaults to the function name; template handlers keep their function names.

## Files to change

- `apps/api/src/events/factory.py`: registry entries per subject, `name`, duplicate check, `wire()` passes `name`.
- `apps/api/src/events/bus.py`: `subscribe(..., name=None)` on the ABC; `subscribe` docstring; the contract text.
- `apps/api/src/events/inprocess.py`: per `(subject, name)` queues and tasks; `wait_idle` and `unsubscribe` follow.
- `apps/api/src/events/nats.py`: stream name and retention, subject set from registered subjects, per-handler consumers, conversion, removal of stale-consumer recovery, loud failure.
- `apps/api/src/events/subjects.py`: contract docstring (one workflow per subject statement).
- `apps/api/src/workflows/__init__.py`: `functools.wraps` in `_with_webhooks`; module docstring and the comment about one handler per subject.
- `apps/api/tests/bus_doubles.py`, `test_conversation_message_durable.py`, `test_conversation_renamed.py`, `test_conversation_message_live.py`: test doubles accept `name`.
- `apps/api/tests/test_events.py`: registry and in-process tests; wiring test.
- `apps/api/tests/test_nats_integration.py`: stream constants, `clean_stream` fixture, new tests (adopter subject, two handlers, redelivery, conversion, concurrent start, loud failure).
- `docs/ARCHITECTURE.md` section 6, `docs/architecture/CONVENTIONS.md` (EVT-03, CI candidates table), `docs/UPGRADING.md` (new entry and stable-surface lines), `.agents/areas/api-events.md` (pitfall line "Registering a workflow requires an edit in `workflows/__init__.py`" is removed or corrected).

## Data and contract changes

- NATS: stream `SPROUTKIT` (work-queue) is replaced by `SPROUTKIT_EVENTS` (limits, 7 days, 10000 messages). Consumer names change to `st-<subject>-<handler>`. Old consumers are deleted with the old stream.
- `WorkflowRegistry.register` gains `name` (optional); `EventBus.subscribe` gains `name` (optional). Both are on the stable-surface list; the change is backward compatible, and the list entry says so.
- Behaviour change: several handlers per subject are allowed; the duplicate error now applies per `(subject, name)`.
- No database, API route, settings or dependency changes. No new environment variable.

## Test plan

Write first, per AC:
- AC-1: NATS test: registry with a handler on a project subject; publish; handler receives it (stream subjects include the subject).
- AC-2: in-process test (container wiring with both handlers; create a workspace through the service or publish `workspaces.created`; assert each ran once) and the same on NATS.
- AC-3: NATS test: project handler raises once; project handler runs twice, template handler once. In-process test: failing handler does not affect the other.
- AC-4: registry unit tests.
- AC-5: NATS test builds the old stream (work-queue, template subjects, old-style consumer, pending messages), starts the new bus, asserts the new stream exists with limits retention and project subjects, pending messages delivered once, old stream gone, second start a no-op; a variant with two buses started concurrently.
- AC-6: NATS test: publish with no consumer then subscribe in the same start; add a second handler later and assert no replay.
- AC-7: NATS test: subscription on an uncoverable subject raises `SubscriptionError` naming it.
- AC-8: wiring test.
- AC-9: grep checks listed in `checklist.md`.

Smoke test: `make api-test-nats` (starts the documented NATS container and runs `tests/test_nats_integration.py`).

## Risks

- `risk:high`: conversion of deployed streams. Mitigations: verified server behaviours, idempotent steps, de-duplication by message id, old stream deleted only when empty with no pending acks.
- A replica of the previous release restarting during the roll-out fails loudly (documented, recovery: finish the roll-out).
- A consumer created after another replica already migrated messages (deliver new) would miss them; consumers are created before the drain so the replica that drains has them. Risk is limited to a rare ordering across replicas; covered by documenting at-least-once handlers (CONV-EVT-07).
- The subject union can grow stale after a handler is removed; harmless (bounded by age and count).
- Webhook fan-out is chained inside template handlers and is unchanged.

## Rollback

Revert the PR. A converted deployment then has `SPROUTKIT_EVENTS` and no `SPROUTKIT`: the reverted build creates `SPROUTKIT` with the template subjects, which overlaps `SPROUTKIT_EVENTS` and fails loudly. Recovery (written in `docs/UPGRADING.md`): drain or delete `SPROUTKIT_EVENTS` (events older than the revert are lost unless drained first), then start the reverted build.
