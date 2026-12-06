"""BACKLOG-110: scheduled indicator in folder lists updates immediately."""

from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path

from textual.widgets import Label, ListView

from gtd_tui.app import GtdApp
from gtd_tui.gtd.folder import Folder
from gtd_tui.gtd.operations import add_task_to_folder
from gtd_tui.storage.file import save_data
from tests.cfg import CFG_TASK_LIST_FOCUS


def _row(app: GtdApp) -> str:
    lv = app.query_one("#task-list", ListView)
    return str(lv.children[0].query_one(Label).render())


async def _open_folder(tmp_path: Path, scheduled: date | None = None) -> GtdApp:
    tasks = add_task_to_folder([], "work", "Report")
    tasks[0].scheduled_date = scheduled
    data_file = tmp_path / "data.json"
    save_data(tasks, [Folder(name="Work", id="work")], data_file)
    return GtdApp(data_file=data_file, config=CFG_TASK_LIST_FOCUS)


async def test_t_shows_today_star_in_folder(tmp_path: Path) -> None:
    app = await _open_folder(tmp_path)
    async with app.run_test() as pilot:
        await pilot.pause()
        app._current_view = "work"
        app._refresh_list()
        await pilot.pause()
        assert "★" not in _row(app)
        await pilot.press("t")
        await pilot.pause()
        assert "★" in _row(app)


async def test_future_date_shown_in_folder(tmp_path: Path) -> None:
    future = date.today() + timedelta(days=30)
    app = await _open_folder(tmp_path, scheduled=future)
    async with app.run_test() as pilot:
        await pilot.pause()
        app._current_view = "work"
        app._refresh_list()
        await pilot.pause()
        row = _row(app)
        assert "★" not in row
        assert future.strftime("%b") in row
