# Areas

One area per label `area:<name>`. Each area file lists paths, entry points, conventions and checks.

| Area | Label | Paths | Purpose |
| --- | --- | --- | --- |
| [api-http](api-http.md) | `area:api-http` | `apps/api/src/{main.py,container.py,settings.py,extensions.py,__init__.py,api,core,schemas,project}/**`, `apps/api/{pyproject.toml,uv.lock}`, `apps/api/.env.example` | FastAPI app, routers, auth dependencies, permissions, settings, project extension seam |
| [api-domain](api-domain.md) | `area:api-domain` | `apps/api/src/{models,db,services,secrets}/**` (except `services/{webhooks,webhook_dispatcher,jobs,notifications}.py`, owned by api-events), `apps/api/src/seed.py`, `apps/api/{alembic/**,alembic.ini}`, `apps/api/alembic/project_versions/**`, `scripts/db-*.sh`, `docs/MIGRATIONS.md` | SQLAlchemy models, business logic, migrations, seed data |
| [api-events](api-events.md) | `area:api-events` | `apps/api/src/{events,jobs,workflows,realtime,email}/**`, `apps/api/src/services/{webhooks,webhook_dispatcher,jobs,notifications}.py`, `docs/WEBHOOKS.md` | Event bus, event workflows, scheduled jobs, webhooks, WebSocket push, email |
| [web-app](web-app.md) | `area:web-app` | `apps/web/src/**`, `apps/web/{package.json,package-lock.json,vite.config.ts,tsconfig.json,tailwind.config.js,components.json,postcss.config.js,index.html}`, `apps/web/public/**` | Refine + shadcn/ui SPA and its unit tests |
| [web-e2e](web-e2e.md) | `area:web-e2e` | `apps/web/e2e/**`, `apps/web/playwright*.ts` | Playwright specs against a mocked API |
| [infra-ci](infra-ci.md) | `area:infra-ci` | `infra/**`, `.github/**`, `Makefile`, `scripts/**` (except `db-*.sh`, owned by api-domain), `.editorconfig`, `.template-version`, `TEMPLATE_PATHS`, `package.json`, `package-lock.json` | Dev tooling, CI, Docker, Helm, Terraform |
| [docs-agents](docs-agents.md) | `area:docs-agents` | `docs/*.md` (except `MIGRATIONS.md`, `WEBHOOKS.md`), `docs/{architecture,product}/**`, `README.md`, `AGENTS.md`, `CHANGELOG.md`, `UPDATES.md`, `.agents/**`, `.codesight/**`, `.claude/**`, `plans/**`, `_bmad-output/**`, `review-artifacts/**`, `specs/**` | Documentation and agent tooling |

## Tests

`apps/api/tests/**` belongs to the area of the code a test file exercises. Exceptions: `conftest.py` and `bus_doubles.py` belong to `api-http`; `test_db_squash_script.py` to `api-domain`; `test_dev_supervisor_env.py` and `test_node_floor.py` to `infra-ci`.

## Unowned paths

- `LICENSE`, `.gitignore`: no owner.
