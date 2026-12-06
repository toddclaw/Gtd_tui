"""BACKLOG-106: 't' in the sidebar jumps to Today."""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path

from gtd_tui.app import GtdApp
from gtd_tui.config import load_config


async def test_t_in_sidebar_opens_today(tmp_path: Path) -> None:
    cfg = replace(
        load_config(), startup_focus_sidebar=True, default_view="inbox", language="en"
    )
    app = GtdApp(data_file=tmp_path / "data.json", config=cfg)
    async with app.run_test() as pilot:
        await pilot.pause()
        assert app._current_view == "inbox"
        await pilot.press("t")
        await pilot.pause()
        assert app._current_view == "today"
