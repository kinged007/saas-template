"""Test-only example endpoints (mirrors the demo's widget routes)."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Query, Response
from pydantic import BaseModel, Field
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.deps import get_current_workspace_id, get_db, require_permission
from tests.fixtures.example_extension.models import ExampleWidget
from tests.fixtures.example_extension.permissions import EXAMPLE_CREATE, EXAMPLE_READ
from tests.fixtures.example_extension.settings import example_settings

router = APIRouter(prefix="/example", tags=["example"])


class ExampleWidgetCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)


def _widget_dict(widget: ExampleWidget) -> dict:
    return {"id": widget.id, "name": widget.name}


@router.get(
    "/widgets",
    dependencies=[Depends(require_permission(EXAMPLE_READ))],
)
async def list_example_widgets(
    response: Response,
    db: AsyncSession = Depends(get_db),
    workspace_id: str = Depends(get_current_workspace_id),
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
) -> dict:
    total = (
        await db.execute(
            select(func.count())
            .select_from(ExampleWidget)
            .where(ExampleWidget.workspace_id == workspace_id)
        )
    ).scalar_one()
    rows = (
        (
            await db.execute(
                select(ExampleWidget)
                .where(ExampleWidget.workspace_id == workspace_id)
                .order_by(ExampleWidget.created_at, ExampleWidget.id)
                .offset(offset)
                .limit(limit)
            )
        )
        .scalars()
        .all()
    )
    response.headers["X-Total-Count"] = str(total)
    return {
        "message": example_settings.example_message,
        "widgets": [_widget_dict(w) for w in rows],
    }


@router.post(
    "/widgets",
    status_code=201,
    dependencies=[Depends(require_permission(EXAMPLE_CREATE))],
)
async def create_example_widget(
    body: ExampleWidgetCreate,
    db: AsyncSession = Depends(get_db),
    workspace_id: str = Depends(get_current_workspace_id),
) -> dict:
    widget = ExampleWidget(workspace_id=workspace_id, name=body.name)
    db.add(widget)
    await db.commit()
    await db.refresh(widget)
    return _widget_dict(widget)
