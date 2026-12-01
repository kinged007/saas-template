# Feature Specification: Project owns the extension area

**Issue**: #1908  **Status**: Draft  **Areas**: area:api-http, area:api-domain

## User Scenarios and Testing

### User Story 1 - Remove the shipped demo cleanly (Priority: P1)

A derived-project maintainer who does not want the shipped demonstration
feature deletes the project extension area using the documented one-command
removal, then runs the template's standard quality checks for migrations,
the API test suite, and the web test suite, and all of them pass with no
leftover demo schema, routes, permissions, background jobs, or event
subscriptions.

**Independent test**: delete the project extension area (API side plus the
demo page and its exports on the web side), then run the migration-consistency
check, the full API test suite, and the web unit tests; every check passes.

**Acceptance scenarios**:
1. Given a project that has deleted the extension area, When the
   migration-consistency check runs, Then it reports a single consistent
   history with no demo schema on the template branch.
2. Given a project that has deleted the extension area, When the full API
   test suite runs, Then it passes with no test depending on the removed demo.
3. Given a project that has deleted the extension area including the demo
   page, When the web unit tests run, Then they pass.

### User Story 2 - Replace the demo with project features (Priority: P1)

A derived-project maintainer builds project-specific features inside the
project extension area (routers, data models, settings, event subscriptions,
background jobs, permissions) without editing, deleting, or otherwise
touching any template-owned file, and the template's checks still pass.

**Independent test**: replace the demo content of the extension area with
different project code that exercises each seam kind, then run the
migration-consistency check and the API test suite; both pass and no
template-owned file was modified.

**Acceptance scenarios**:
1. Given a project that replaced the demo with its own extension code, When
   the maintainer reviews the change set, Then every changed file is inside
   project-owned paths.
2. Given a project that replaced the demo with its own extension code, When
   the migration-consistency check and the API test suite run, Then both pass.

### User Story 3 - Keep project API tests out of template-owned paths (Priority: P2)

A derived-project maintainer adds API tests for project-specific features in
a project-owned test location that the test runner collects automatically,
and template releases never modify files there.

**Independent test**: place a passing test in the project-owned test
location, run the API test suite, and confirm the new test ran; then simulate
a template update and confirm the project-owned location is untouched.

**Acceptance scenarios**:
1. Given a test placed in the project-owned test location, When the API test
   suite runs, Then that test is collected and executed.
2. Given the ownership manifest, When it is inspected, Then the
   project-owned test location is listed as project-owned.

## Requirements

- **FR-001**: The system MUST create the demonstration feature's database
  schema exclusively through the project migration branch, so deleting the
  project extension area removes the demo schema with it. (covers AC-3)
- **FR-002**: The system MUST keep the migration history consistent after
  the demo schema move, with no dangling references and no extra history
  heads on either branch. (covers AC-1, AC-3)
- **FR-003**: The template's extension-seam tests MUST verify the seams
  (routing, models, settings, event subscriptions, jobs, permissions)
  through a test-only example extension, independent of whether the shipped
  demo is present, removed, or replaced. (covers AC-1, AC-2, AC-5)
- **FR-004**: Replacing the demo with other extension code MUST require no
  edit to any template-owned file. (covers AC-2)
- **FR-005**: The system MUST collect tests placed in the project-owned
  API test location as part of the standard API test run. (covers AC-4)
- **FR-006**: The project-owned API test location MUST be declared
  project-owned in the ownership manifest so template releases never touch
  it, and an empty placeholder for it MUST ship with the template so the
  location exists from the start. (covers AC-4)
- **FR-007**: After removal of the extension area and the demo page, the
  migration-consistency check, the API test suite, and the web unit tests
  MUST all pass. (covers AC-1)

## Acceptance Criteria

- **AC-1**: After deleting the project extension area and emptying the
  project page exports on the web side, the migration-consistency check,
  the full API test suite, and the web unit tests all pass. (covers FR-007,
  FR-002, FR-003)
- **AC-2**: Replacing the demo with different extension code requires no
  edit to any template-owned file. (covers FR-003, FR-004)
- **AC-3**: No demonstration-example table is created by any migration on
  the template migration branch. (covers FR-001, FR-002)
- **AC-4**: The project-owned API test location is listed in the ownership
  manifest, and tests placed there are executed by the standard API test
  run. (covers FR-005, FR-006)
- **AC-5**: The template's extension-seam tests pass unchanged with the
  shipped demo present, with the extension area removed, and with the demo
  replaced by different extension code. (covers FR-003)

## Edge Cases

- Extension area absent at startup: the application starts with plain
  template behaviour and no failure.
- Extension area replaced with code that exercises every seam kind at once
  (routes, models, settings, subscriptions, jobs, permissions): checks stay
  green and no template-owned edit is needed.
- Project-owned test location empty: the API test suite still passes and
  the empty location causes no collection error.
- Migration history after the move: exactly one head per branch and no
  reference to a removed revision.

## Out of Scope

- Changes to the web application beyond verifying that removal of the demo
  page keeps the web unit tests green; no new web behaviour or web-side
  project test path.
- Changes to the event, job, or workflow template-owned source files; the
  seam tests continue to exercise those seams but the seams themselves are
  unchanged.
- The mechanics of how template releases are merged into derived projects;
  only the ownership manifest declaration is in scope.

## Clarifications

- None: the issue description and the triage record settle scope, behaviour,
  and acceptance; the remaining open points (migration revision mechanics,
  test-fixture design, manifest documentation sync) are implementation
  choices for the plan stage, not scope decisions.
