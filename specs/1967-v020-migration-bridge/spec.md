# Feature Specification: Upgrade bridge for databases migrated at v0.2.0

**Issue**: #1967  **Status**: Clarified  **Areas**: area:api-domain

## User Scenarios and Testing

### User Story 1 - A v0.2.0 database upgrades with one command (Priority: P1)

A maintainer of a project seeded from `v0.1.0` and synced to `v0.2.0` merges the
next template release and runs `make api-migrate`. Their database records the
template revision `20261122221005` (the demo-widgets migration as shipped in
`v0.2.0`). That revision no longer exists in the template, so the upgrade
fails today. The upgrade must succeed with no edit to the database.

**Independent test**: Build a database at the `v0.2.0` schema state, run the
upgrade with the current migrations, and check that it ends at both current
heads with the `demo_widgets` table intact.
**Acceptance scenarios**:
1. Given a database migrated at `v0.2.0`, When `make api-migrate` runs on the current migrations, Then it exits 0 and the recorded revisions are the current template and project heads.
2. Given that upgraded database, When `make db-check` runs, Then it passes.

### User Story 2 - A project migration written at v0.2.0 keeps working (Priority: P1)

A project that followed `v0.2.0` added its own migration chained on the project
branch root `20261120132303`. After merging the next release it must still
resolve and upgrade without editing that migration's parent revision.

**Independent test**: Add a project migration whose parent is `20261120132303` to a `v0.2.0` database state, upgrade, and run the head check.
**Acceptance scenarios**: 1. Given a project migration chained on `20261120132303` and a `v0.2.0` database, When `make api-migrate` runs, Then the project migration is applied and `alembic heads` reports exactly one template head and one project head. 2. Given the same project, When `make db-check` runs, Then it passes.

### User Story 3 - Fresh installs and current databases are unaffected (Priority: P2)

A new project, or a database already migrated on the current `dev` without the
bridge, migrates cleanly.

**Independent test**: Migrate an empty database to both heads; migrate a database stamped at the current `dev` state.
**Acceptance scenarios**: 1. Given an empty database, When `make api-migrate` runs, Then the schema contains `demo_widgets` once and `make db-check` passes. 2. Given a database already at the pre-bridge `dev` heads, When `make api-migrate` runs, Then it exits 0.

### User Story 4 - The move is recorded for adopters (Priority: P3)

An adopter reading the release notes learns that the demo migration moved to
the project branch and that the upgrade needs no manual step.

**Independent test**: Read `[Unreleased]` in the changelog.
**Acceptance scenarios**: 1. Given the changelog, When `[Unreleased]` is read, Then it names the demo-migration move and states that no manual database step is needed.

## Requirements

- **FR-001**: The migration history MUST contain the revision id `20261122221005` on the template branch, so a database that records it resolves.
- **FR-002**: That revision MUST NOT change the schema.
- **FR-003**: The demo-widgets migration on the project branch MUST succeed on a database where `demo_widgets` already exists and MUST create it where it does not.
- **FR-004**: A project migration whose parent is the project branch root `20261120132303` MUST resolve without editing its parent revision.
- **FR-005**: After the change the migration history MUST report exactly two heads, one per branch.
- **FR-006**: `make api-migrate` alone MUST upgrade a `v0.2.0` database, a `v0.2.0`-chained project, an empty database and a database at the pre-bridge `dev` heads.
- **FR-007**: An automated test MUST cover the `v0.2.0` to current upgrade, including a project migration chained on `20261120132303`.
- **FR-008**: The changelog `[Unreleased]` section MUST record the demo-migration move.
- **FR-009**: The migration docs MUST state that the template-branch revision retained for `v0.2.0` databases is a no-op and when it may be removed.

## Acceptance Criteria

- **AC-1**: A database migrated at `v0.2.0` upgrades to the current heads with `make api-migrate` and no edit to `alembic_version`; `demo_widgets` still exists afterwards. (covers FR-001, FR-002, FR-003, FR-006)
- **AC-2**: A project migration chained on `20261120132303` upgrades with no edit to its parent revision; `alembic heads` lists one template head and one project head and `make db-check` passes. (covers FR-004, FR-005, FR-006)
- **AC-3**: An empty database migrates to both heads, `demo_widgets` exists once, and `make db-check` passes. (covers FR-003, FR-005, FR-006)
- **AC-4**: A database already at the pre-bridge `dev` heads upgrades with `make api-migrate` without error. (covers FR-003, FR-006)
- **AC-5**: An automated test reproduces the `v0.2.0` database state, upgrades it with the current migrations with and without a `20261120132303`-chained project migration, and fails if the upgrade raises or ends on other than the expected heads. (covers FR-007)
- **AC-6**: The `[Unreleased]` changelog section records the demo-migration move and that no manual database step is needed. (covers FR-008)
- **AC-7**: The migration docs describe the retained no-op revision, why it exists and the condition for removing it. (covers FR-009)

## Edge Cases

- A project that deleted its demo area on `v0.2.0`: the `demo_widgets` table stays in its database; the upgrade must still succeed.
- A project whose project branch has later migrations chained on `20261120132303`: unaffected by the demo migration's presence.
- A database where `demo_widgets` was dropped by hand: the project-branch migration creates it again.
- Downgrade of the retained template-branch revision: a no-op, no schema change.
- A later release squash replaces the template chain and the retained revision with it; `v0.2.0` databases then follow the squash stamp procedure in the migration docs.
- SQLite and Postgres: both dialects must upgrade the `v0.2.0` state.

## Out of Scope

- Changing `v0.2.0` or any published tag.
- Repairing databases someone already edited by hand.
- Moving the demo migration back to the template branch.
- Squashing the template chain.
- Changes to the demo's runtime code.

## Clarifications

- Q: Which bridge mechanism? -> A: Keep revision `20261122221005` on the template branch as a no-op revision with its original parent `0020`. Alembic resolves it for `v0.2.0` databases with no edit to `alembic_version`. Keeping two unmerged branches is required by `docs/MIGRATIONS.md` ("Two branches"); a merge revision or a stamp step would need a manual step, which the issue's owner decision rules out. (chosen by agent; sources: issue body Decision, docs/MIGRATIONS.md)
- Q: What happens to `demo_widgets` on a `v0.2.0` database, which already has the table, when the project-branch demo migration runs? -> A: That migration must skip creation when the table exists (FR-003). Without this the upgrade fails with "table already exists" even after the bridge. (chosen by agent; sources: issue body AC-1, docs/product/UPDATE-PATH.md section 4 on unmigratable databases)
- Q: Must the new-id demo migration stay on the project branch? -> A: Yes. The project branch is project-owned (`TEMPLATE_PATHS`) and the template branch must carry no `demo_*` table creation, as decided in #1908. The bridge only keeps the old id resolvable. (chosen by agent; sources: specs/1908-extension-area-ownership/spec.md AC-3, docs/UPGRADING.md)
- Q: How long is the bridge kept? -> A: Until a release squash replaces the template chain (`docs/MIGRATIONS.md`, "Release squashes"). Databases at `v0.2.0` then follow the stamp procedure documented for that release. (chosen by agent; sources: docs/MIGRATIONS.md)
- Q: Does the test need the real `v0.2.0` tag? -> A: No. The test reproduces the `v0.2.0` database state directly, so it runs on checkouts without tags. A one-time manual check against the tag is recorded in the plan. (chosen by agent; sources: issue body AC-4, AGENTS.md test conventions)
