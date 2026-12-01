"""Project extension seams, driven by a test-only example extension.

The seams (router, model, setting, workflow, job, permission) are verified
against `tests.fixtures.example_extension`, pointed at via `EXTENSION_MODULES`,
so these tests pass whether `src/project/` holds the shipped demo, is absent,
or carries project code (#1908). Nothing here imports `src.project` or calls
the demo routes.
"""

from __future__ import annotations

import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient
from sqlalchemy import func, select

from src import settings as settings_module
from src.db.base import Base
from src.db.session import SessionFactory
from src.extensions import (
    extension_module_names,
    load_extension_cascade_models,
    load_extension_models,
    load_extension_modules,
)
from src.jobs.registry import job_registry
from tests.bus_doubles import ReplayBus
from tests.conftest import (
    auth_headers,
    create_workspace,
    register_user,
    ws_headers,
)
from tests.fixtures.example_extension import (
    jobs as _example_jobs,  # noqa: F401 (registers the spec)
)
from tests.fixtures.example_extension import workflows as example_workflows
from tests.fixtures.example_extension.models import ExampleWidget
from tests.fixtures.example_extension.permissions import EXAMPLE_CREATE, EXAMPLE_READ
from tests.fixtures.example_extension.settings import example_settings

FIXTURE_MODULE = "tests.fixtures.example_extension"


@pytest.fixture(autouse=True)
def _restore_extension_explicitness():
    """Keep EXTENSION_MODULES overrides from leaking between tests.

    Assigning `settings.extension_modules` marks the field explicitly set on
    the shared singleton (pydantic records every assignment, including
    monkeypatch's own undo). Without this reset, tests after an override
    would treat the absent default module as a loud startup failure instead
    of plain template behaviour — failing the suite only when
    `src/project/` is removed (#1908).
    """
    settings = settings_module.settings
    had_explicit = "extension_modules" in settings.model_fields_set
    old_value = settings.extension_modules
    yield
    settings.extension_modules = old_value
    if not had_explicit:
        settings.model_fields_set.discard("extension_modules")


async def _add_member(client, owner_tokens, ws, email: str, role_name: str):
    roles = (await client.get("/api/v1/roles", headers=ws_headers(owner_tokens, ws["id"]))).json()
    role = next(r for r in roles if r["name"] == role_name)
    invite = (
        await client.post(
            "/api/v1/invitations",
            json={"email": email, "role_id": role["id"]},
            headers=ws_headers(owner_tokens, ws["id"]),
        )
    ).json()
    user = await register_user(client, email)
    resp = await client.post(
        "/api/v1/invitations/accept",
        params={"token": invite["token"]},
        headers=auth_headers(user),
    )
    assert resp.status_code == 200, resp.text
    return user


def _example_client():
    """The fixture router on a bare app: no template routes, no demo."""
    from tests.fixtures.example_extension import register as register_example

    bare = FastAPI()
    register_example(bare)
    return AsyncClient(transport=ASGITransport(app=bare), base_url="http://test")


async def test_example_router_served_and_authorized(app_client):
    client = app_client
    owner = await register_user(client, "example-owner@example.com")
    ws = await create_workspace(client, owner)
    headers = ws_headers(owner, ws["id"])
    viewer = await _add_member(client, owner, ws, "example-viewer@example.com", "viewer")

    async with _example_client() as example:
        # Served: the fixture setting rides along with the empty list.
        resp = await example.get("/api/v1/example/widgets", headers=headers)
        assert resp.status_code == 200, resp.text
        assert resp.json() == {"message": example_settings.example_message, "widgets": []}

        # Authorized: viewer (no example permission) is denied, owner passes.
        resp = await example.get("/api/v1/example/widgets", headers=ws_headers(viewer, ws["id"]))
        assert resp.status_code == 403, resp.text
        resp = await example.post(
            "/api/v1/example/widgets",
            json={"name": "denied"},
            headers=ws_headers(viewer, ws["id"]),
        )
        assert resp.status_code == 403, resp.text

        # Model: created rows persist and list back workspace-scoped.
        resp = await example.post(
            "/api/v1/example/widgets", json={"name": "first"}, headers=headers
        )
        assert resp.status_code == 201, resp.text
        assert resp.json()["name"] == "first"
        resp = await example.get("/api/v1/example/widgets", headers=headers)
        assert [w["name"] for w in resp.json()["widgets"]] == ["first"]


async def test_example_permissions_assignable_to_roles(app_client):
    client = app_client
    owner = await register_user(client, "example-perm-owner@example.com")
    ws = await create_workspace(client, owner)
    headers = ws_headers(owner, ws["id"])

    catalog = (await client.get("/api/v1/roles/permission-catalog", headers=headers)).json()
    assert EXAMPLE_READ in catalog["catalog"]
    assert EXAMPLE_CREATE in catalog["catalog"]

    resp = await client.post(
        "/api/v1/roles",
        json={"name": "example-ops", "permissions": [EXAMPLE_READ, EXAMPLE_CREATE]},
        headers=headers,
    )
    assert resp.status_code == 201, resp.text

    roles = (await client.get("/api/v1/roles", headers=headers)).json()
    created = next(r for r in roles if r["name"] == "example-ops")
    assert set(created["permissions"]) == {EXAMPLE_READ, EXAMPLE_CREATE}


async def test_example_job_registered():
    assert job_registry.get("example.heartbeat") is not None


async def test_example_workflows_registered_with_template_ones():
    from src.events.factory import WorkflowRegistry
    from src.workflows import build_workflows

    example_workflows.received.clear()
    bus = ReplayBus()
    registry = WorkflowRegistry(bus)
    build_workflows(registry, bus, None, None)

    example_workflows.register_workflows(registry, bus, None, None)
    assert example_workflows.EXAMPLE_PING in registry.subjects
    # Template subscriptions are still registered alongside the fixture one.
    assert "workspaces.member.joined" in registry.subjects

    await bus.start()
    try:
        await registry.wire()
        await bus.publish(example_workflows.EXAMPLE_PING, {"hello": "example"})
        assert {"hello": "example"} in example_workflows.received
    finally:
        await bus.stop()
        await registry.stop()


def test_example_models_registered_and_cascade_listed(monkeypatch):
    monkeypatch.setattr(settings_module.settings, "extension_modules", FIXTURE_MODULE)
    assert extension_module_names() == [FIXTURE_MODULE]
    load_extension_models()  # must not raise
    assert "example_widgets" in Base.metadata.tables
    assert ExampleWidget in load_extension_cascade_models()


async def test_example_rows_scoped_to_workspace(app_client):
    from tests.fixtures.example_extension.models import ExampleWidget as Widget

    client = app_client
    owner = await register_user(client, "example-scope-owner@example.com")
    ws = await create_workspace(client, owner)
    headers = ws_headers(owner, ws["id"])

    async with _example_client() as example:
        for name in ("one", "two"):
            resp = await example.post(
                "/api/v1/example/widgets", json={"name": name}, headers=headers
            )
            assert resp.status_code == 201, resp.text

    async with SessionFactory() as session:
        count = (
            await session.execute(
                select(func.count()).select_from(Widget).where(Widget.workspace_id == ws["id"])
            )
        ).scalar_one()
    assert count == 2


def test_extension_module_names_default():
    assert extension_module_names() == ["src.project"]


def test_extension_load_failure_is_loud(monkeypatch):
    monkeypatch.setattr(settings_module.settings, "extension_modules", "src.nonexistent_ext_xyz")
    with pytest.raises(RuntimeError, match="src.nonexistent_ext_xyz"):
        load_extension_modules()
    with pytest.raises(RuntimeError, match="src.nonexistent_ext_xyz"):
        load_extension_models()


def test_empty_extension_modules_loads_nothing(monkeypatch):
    monkeypatch.setattr(settings_module.settings, "extension_modules", "")
    assert extension_module_names() == []
    assert load_extension_modules() == []
    load_extension_models()  # must not raise
