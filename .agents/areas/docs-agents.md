# docs-agents

Paths: `docs/ARCHITECTURE.md`, `docs/API_VERSIONING.md`, `docs/FEATURE_FLAGS.md`, `docs/FLEET_LABELS.md`, `docs/OPERATIONS.md`, `docs/UPGRADING.md`, `docs/architecture/**`, `docs/product/**`, `README.md`, `AGENTS.md`, `CHANGELOG.md`, `UPDATES.md`, `.agents/**`, `.claude/**`, `plans/**`, `_bmad-output/**`, `review-artifacts/**`, `specs/**`.

Purpose: documentation and agent tooling. `docs/MIGRATIONS.md` belongs to api-domain, `docs/WEBHOOKS.md` to api-events.

Entry points:
- `AGENTS.md`: project context, frontend rules, migration rules, dev ports.
- `docs/ARCHITECTURE.md`: topology and domain model.
- `docs/FLEET_LABELS.md`: the `agent:*` label contract; `docs/UPGRADING.md`: taking template updates.
- `.agents/areas/`: this area map.

Conventions:
- New `agent:*` labels must be classified in `docs/FLEET_LABELS.md`; `make label-contract` fails when `.agents/` prose and label descriptions drift.
- `docs/OPERATIONS.md` covers request tracing, retention, backup and restore.
- `docs/FEATURE_FLAGS.md`: flags are stored in `workspaces.flags`; a missing key means enabled.

Pitfalls:
- `docs/ARCHITECTURE.md` describes the web app as Refine + Antd; `apps/web/package.json` has no `antd` and the code uses shadcn/ui.

Checks:
- `make label-contract` (`./scripts/check-label-contract.sh`)
