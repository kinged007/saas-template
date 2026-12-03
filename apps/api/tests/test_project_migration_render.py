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
    section = text[text.index("db-new-project:") :]
    head_followup = section.index("--head=project@head")
    label_empty = section.index('LABEL_ARGS="";')
    else_at = section.index("else")
    head_root = section.index("--head=base --depends-on=template@head")
    label_root = section.index('LABEL_ARGS="--branch-label project";')
    assert head_followup < label_empty < else_at < head_root < label_root
    assert "$${LABEL_ARGS}" in section


def test_env_wires_render_item_in_both_contexts():
    env_text = (MAKEFILE.parent / "apps/api/alembic/env.py").read_text()
    assert env_text.count("render_item=_render_project_item") == 2


def test_template_path_renders_stringuuid_portably():
    """Template autogenerate (`make db-new`) renders StringUUID as sa.Uuid() (#1779).

    `db-new` generates with `--head template@head` through the same
    `alembic/env.py` that wires `render_item` in both contexts (pinned
    above), so the template path shares the portable rendering: no
    `src.db.base.StringUUID` reference with no import in the output.
    """
    text = MAKEFILE.read_text()
    section = text[text.index("db-new:") : text.index("db-new-project:")]
    assert "--head template@head" in section
    rendered = render_project_item("type", StringUUID(), None)
    assert rendered == "sa.Uuid()"
    assert "src.db.base" not in rendered
