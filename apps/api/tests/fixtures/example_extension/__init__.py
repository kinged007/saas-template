"""Test-only example extension (seam fixture, see #1908).

Mirrors the shipped demo's seam kinds — router, model, setting, workflow,
job, permission — under `example_*` names, without importing `src.project`.
The seam tests point `EXTENSION_MODULES` here so they pass whether the demo
is present, removed, or replaced.
"""

from __future__ import annotations

__all__ = ["register", "register_jobs", "register_workflows"]


def register(app) -> None:
    """Serve the fixture router on the API."""
    from tests.fixtures.example_extension.router import router

    app.include_router(router, prefix="/api/v1")


def register_jobs() -> None:
    """Register the fixture job spec on the shared `job_registry`."""
    from tests.fixtures.example_extension import jobs  # noqa: F401


def register_workflows(registry, bus, connection_manager=None, cipher=None) -> None:
    """Subscribe the fixture handler with the shared registry and bus."""
    from tests.fixtures.example_extension.workflows import register_workflows as _register

    _register(registry, bus, connection_manager, cipher)
