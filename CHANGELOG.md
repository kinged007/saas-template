# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.2.0] - 2026-12-01

Second template release. It carries the seven update-path slices
(#1799, #1800, #1801, #1804, #1812, #1813, #1879), so a project seeded from
`v0.1.0` takes this tag by following `docs/UPGRADING.md` alone.

- Seed commits: `v0.1.0` seeds `779577e` (left exactly as published);
  `v0.2.0` seeds `d6bd2c8` (`dev` head at release time).
- Adopter branch: `dev` until the promotion pipeline lands; `v0.2.0` is an
  ancestor of `dev`.

### Added

- API project extension seams: routers, models, settings, workflows, jobs and
  permissions load from `apps/api/src/project/` via `EXTENSION_MODULES` with no
  template edits; removable `demo_*` example included (#1812).
- Web project extension seams: resources, routes, menu items, permission map
  and types in `apps/web/src/project/` (#1879).
- `TEMPLATE_PATHS` manifest, `scripts/check-template-paths.sh` rename report
  and advisory CI job: names which paths the template owns and which a derived
  project owns (#1813).
- Project Alembic branch root (`20261120132303_project_branch_root.py`) with
  `Makefile` / `db-check` support for the second migration branch (#1804).
- `docs/UPGRADING.md` seed/update procedure as merged to `dev` (#1801).

### Fixed

- `make db-new` emits 14-digit timestamp revision ids per D-04, so a template
  migration and a project migration never share an id (#1800).

### Removed

- 44 generated and agent-local files untracked and ignored, so a fresh clone no
  longer carries `_bmad-output/`, `review-artifacts/`, `.codesight/` or
  `plans/` (#1799).

## [0.1.0] - 2026-11-20

### Added

- `docs/UPGRADING.md`: the one supported seed path (pinned release tag/commit,
  read-only `template` remote) and the per-release update procedure
  (`template-sync/<tag>` branch, merge, review, verify). First release tag `v0.1.0`.
