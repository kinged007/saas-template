"""Test-only example event subscription (mirrors the demo's ping handler)."""

from __future__ import annotations

import logging
from collections import deque

logger = logging.getLogger(__name__)

EXAMPLE_PING = "example.ping"

# Payloads observed by the fixture handler, in arrival order. Bounded so a
# long-running process cannot grow memory with event volume.
received: deque = deque(maxlen=100)


def register_workflows(registry, bus, connection_manager=None, cipher=None) -> None:
    async def on_example_ping(payload: dict, metadata) -> None:
        received.append(payload)
        logger.info("example.ping received (correlation_id=%s)", metadata.correlation_id)

    registry.register(EXAMPLE_PING, on_example_ping)
