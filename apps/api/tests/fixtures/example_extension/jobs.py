"""Test-only example job (mirrors the demo's heartbeat)."""

from __future__ import annotations

import logging

from src.jobs.registry import JobContext, JobSpec, job_registry

logger = logging.getLogger(__name__)


@job_registry.register(
    JobSpec(
        key="example.heartbeat",
        name="Example heartbeat",
        description="Seam-fixture demo: proves project jobs register.",
        scope="global",
        schedule="*/5 * * * *",
        params_schema={
            "message": {
                "type": "string",
                "default": "example-heartbeat",
                "max_length": 200,
            },
        },
        default_enabled=False,
        missed_policy="single",
        timeout_seconds=60,
    )
)
async def example_heartbeat(ctx: JobContext) -> None:
    logger.info("[%s] %s", ctx.run_id[:8], ctx.params.get("message", "example-heartbeat"))
