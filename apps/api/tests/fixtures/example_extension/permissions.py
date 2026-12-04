"""Test-only example permissions (mirrors the demo's `demo:*` pair)."""

from src.core.permissions import register_permission

EXAMPLE_READ = register_permission("example:read", resource="example", action="read")
EXAMPLE_CREATE = register_permission("example:create", resource="example", action="create")
