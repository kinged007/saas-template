# Feature Specification: Adopter events on NATS: own durable subjects and more than one handler per subject

**Issue**: #1964  **Status**: Clarified  **Areas**: area:api-events

## User Scenarios and Testing

### User Story 1 - Publish and consume an adopter subject on NATS (Priority: P1)
An adopter adds a project workflow on a subject that is not in a template namespace (for example `demo.ping`). With `EVENT_BUS_DRIVER=nats` the event is stored durably and delivered to the project handler, the same as with the in-process driver. Today the publish or subscription has no stream, so the failure first appears in production.
**Independent test**: Start the NATS bus with a project handler on `demo.ping`, publish `demo.ping`, and assert the handler receives the payload (`make api-test-nats`).
**Acceptance scenarios**:
1. Given the NATS driver and a durable handler registered on a subject outside the template namespaces, When an event is published on that subject, Then the handler receives it once.
2. Given the NATS driver and a durable subject with no stream, When the app starts or a publish is attempted, Then the failure is reported loudly and names the subject. It is never silent.

### User Story 2 - React to a template event from project code (Priority: P1)
An adopter registers a project handler on a template subject (for example `workspaces.created`) next to the template handler, without editing template-owned workflow code. Both run once per event on both drivers.
**Independent test**: Register a template handler and a project handler on `workspaces.created`, create a workspace, and assert each handler ran exactly once on the in-process driver and on NATS.
**Acceptance scenarios**:
1. Given two handlers on one subject, When one event is published, Then each handler runs once.
2. Given two handlers on one subject, When the second handler raises, Then the first handler is not run again.
3. Given two handlers on one subject, When both register under the same identity, Then registration fails loudly.

### User Story 3 - Upgrade a deployed NATS stream safely (Priority: P1)
An operator upgrades a deployment whose NATS stream was created by an earlier template release. The upgrade needs no manual NATS step, events pending at upgrade time are not lost, and the changed behaviour is described in the upgrading guide and the release note.
**Independent test**: Create the stream the way the previous release did, leave pending events and consumers in it, start the new build, and assert the stream is usable, the pending events are delivered, and no manual step was needed.
**Acceptance scenarios**:
1. Given a stream created by the previous release with pending events, When the new build starts, Then the stream is converted automatically and the pending events are delivered to their handlers.
2. Given an already converted stream, When the build starts again, Then nothing changes.
3. Given two replicas start at the same time against an old stream, When both try to convert it, Then exactly one conversion takes effect and both start successfully.

## Requirements
- **FR-001**: The NATS driver MUST provide durable storage and delivery for a durable subject outside the template namespaces whenever a durable handler is registered on it, without any extra declaration by the adopter.
- **FR-002**: The system MUST allow several durable handlers on the same subject, on both drivers. Each handler MUST have a distinct, stable identity.
- **FR-003**: On the NATS driver each handler MUST have its own durable consumer: it acks independently and is redelivered independently. Replicas MUST share the consumer of a given handler, so one event is processed by one replica per handler.
- **FR-004**: On the in-process driver a failing handler MUST NOT stop or re-run another handler on the same subject.
- **FR-005**: The system MUST reject loudly a second registration with the same subject and the same handler identity.
- **FR-006**: The stream retention MUST allow independent consumers per subject. Events MUST be kept until a bounded age or count limit, so an event published while no consumer exists is not dropped.
- **FR-007**: A newly created consumer for a handler added after the stream exists MUST start from new events only. It MUST NOT replay stored history.
- **FR-008**: Starting the new build against a stream created by the previous release MUST convert it automatically, MUST NOT lose events pending in it, and MUST be safe when several replicas start together and when started again after conversion.
- **FR-009**: A durable subscription on a subject that has no stream and cannot get one MUST fail with an error naming the subject.
- **FR-010**: The rule that every durable subject has exactly one workflow (CONV-EVT-03) MUST be replaced by a rule that every durable subject has at least one workflow and each handler has a distinct identity, with its check updated.
- **FR-011**: The architecture document section on events, the event conventions, the event subject contract text and the upgrading guide (including its stable-surface list and the release note) MUST describe the new behaviour and the upgrade.

## Acceptance Criteria
- **AC-1**: With the NATS driver, a durable event on a project subject (`demo.ping`) is delivered to its project handler; the test runs against real NATS through `make api-test-nats`. (covers FR-001)
- **AC-2**: With a template handler and a project handler both registered on `workspaces.created`, creating a workspace runs each exactly once on the in-process driver and on NATS. (covers FR-002, FR-003)
- **AC-3**: On NATS, when the project handler fails, it is redelivered and the template handler is not run again; on the in-process driver the failure does not affect the other handler. (covers FR-003, FR-004)
- **AC-4**: Registering the same handler identity twice on one subject raises at registration; registering two different identities on one subject succeeds. (covers FR-002, FR-005)
- **AC-5**: A stream created with the previous release's configuration (work-queue retention, template subjects only, with consumers and pending events) is converted when the new build starts: no manual NATS command, pending events are delivered once to their handlers, project subjects are stored, and a second start is a no-op. A test against real NATS covers it, including two concurrent starts. (covers FR-006, FR-008)
- **AC-6**: An event published while no consumer exists for its subject is still stored and is delivered to a consumer created in the same start; a consumer created later for another handler does not receive events published before its creation. (covers FR-006, FR-007)
- **AC-7**: A durable subscription on a subject the stream cannot cover raises an error that names the subject. (covers FR-009)
- **AC-8**: The wiring test asserts that a subject can carry several handlers, and CONV-EVT-03 states the new rule with a passing check. (covers FR-010)
- **AC-9**: The architecture document section 6, the event conventions, the subject contract text, and the upgrading guide describe the new behaviour; the upgrading guide has an entry for the stream conversion (what happens automatically, what an operator sees, what to do if a replica from the previous release restarts during the roll-out), and the PR carries a release-note line. (covers FR-011)

## Edge Cases
- Several replicas of the same handler share one consumer; adding a second handler does not cause double delivery to the first.
- Replicas from the previous release that restart during a roll-out cannot reconcile the converted stream and fail loudly at start; the upgrading guide tells the operator to finish the roll-out.
- Pending events larger than the stream count limit: the same bound that applied before still applies; none are silently dropped within the bound.
- A handler registered on a transient (fan-out) subject keeps the existing rule: durable subscriptions on transient subjects are rejected; fan-out handlers may also be several.
- A handler subject that overlaps a template namespace is covered by it and does not create a second binding.
- Subscriptions registered before the bus connects are still buffered; their subjects are known when the stream is configured.
- A handler that fails every delivery stops after the existing maximum delivery count; other handlers on the subject are unaffected.
- Unconsumed stored events are bounded by age and count, so a subject with no handler cannot grow the stream without limit.

## Out of Scope
- Event schema registry or versioning.
- Changing the existing template handlers, including the webhook fan-out chained inside them.
- Exactly-once processing: handlers remain at-least-once and must tolerate redelivery (CONV-EVT-07).
- Replaying history to a newly added handler.
- Persistent storage settings of the NATS server itself.

## Clarifications
- Q: Retention policy for the converted stream: limits or interest? -> A: Limits with a bounded age and count. Interest retention drops an event published while no consumer exists, including during startup and rolling deploys, which is a silent loss (docs/product/VISION.md P2, update guarantee 1). (chosen by agent)
- Q: Is the stream conversion automatic or a documented manual step? -> A: Automatic, with pending events carried over, plus an upgrading-guide entry. An update must apply cleanly or stop loudly and a failure needs a named recovery (docs/product/VISION.md update guarantees 1 and 2, docs/UPGRADING.md section 4 stable surface; issue AC "needs no manual NATS step"). (chosen by agent)
- Q: How does an adopter declare project subjects: settings prefixes or derived from registered handlers? -> A: Derived from the registered durable handlers; no second declaration. The in-process driver needs none, so the same code behaves the same on both drivers; a missing declaration cannot cause a production-only failure (issue user story; docs/product/VISION.md P3 and docs/product/DECISIONS.md D-02). (chosen by agent)
- Q: Does a handler added later replay stored events? -> A: No, it starts from new events. Replaying up to the retention window would re-send emails and notifications on a deploy (docs/product/VISION.md P2). (chosen by agent)
- Q: Is this one PR or does it need splitting? -> A: One PR. One area (api-events), one purpose (the NATS bus and registry stay consistent), and the retention change cannot ship without the multi-handler change that needs it (issue triage: `size:m`, `risk:high`). (chosen by agent)
