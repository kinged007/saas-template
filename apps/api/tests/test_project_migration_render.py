"""Portable project-migration rendering (#1909).

`_render_project_item` lived in `alembic/env.py`, which cannot be imported
(`asyncio.run` at module bottom), so no test could pin it. It now lives in
`src.db.render`; this pins the portable forms `db-new-project` relies on.
"""

from pathlib import Path

import sqlalchemy as sa
from sqlalchemy import func
from sqlalchemy.schema import DefaultClause

from src.db.base import StringUUID
from src.db.render import render_project_item

MAKEFILE = Path(__file__).resolve().parents[3] / "Makefile"


def test_stringuuid_renders_as_portable_uuid():
    assert render_project_item("type", StringUUID(), None) == "sa.Uuid()"


def test_now_default_renders_as_func_now():
    assert render_project_item("server_default", func.now(), None) == "sa.func.now()"
    assert render_project_item("server_default", DefaultClause(func.now()), None) == "sa.func.now()"


def test_non_matching_items_fall_through():
    assert render_project_item("type", sa.String(36), None) is False
    assert render_project_item("server_default", sa.text("now()"), None) is False
    assert render_project_item("server_default", func.count(), None) is False


def test_db_new_project_labels_only_the_root():
    text = MAKEFILE.read_text()
    assert 'LABEL_ARGS="";' in text
    assert 'LABEL_ARGS="--branch-label project";' in text
    assert "$${LABEL_ARGS}" in text
