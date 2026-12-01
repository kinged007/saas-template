"""Test-only example table (mirrors the demo's workspace-scoped widget table)."""

from __future__ import annotations

import uuid

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from src.db.base import Base, StringUUID, TimestampMixin
from tests.fixtures.example_extension.permissions import (  # noqa: F401 (register on import)
    EXAMPLE_CREATE,
    EXAMPLE_READ,
)

__all__ = ["ExampleWidget"]


class ExampleWidget(Base, TimestampMixin):
    """A named thing in a workspace, proving the model seam."""

    __tablename__ = "example_widgets"

    id: Mapped[str] = mapped_column(
        StringUUID(), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    workspace_id: Mapped[str] = mapped_column(StringUUID(), index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
