"""BACKLOG-111: reorder Today as one list; origin shown dimmed at row end."""

from __future__ import annotations

from datetime import date
from pathlib import Path

from textual.widgets import Label, ListView

from gtd_tui.app import GtdApp
from gtd_tui.gtd.folder import Folder
from gtd_tui.gtd.operations import add_task, add_task_to_folder, schedule_task
from gtd_tui.gtd.project import Project
from gtd_tui.gtd.task import Task
from gtd_tui.storage.file import save_data
from tests.cfg import CFG_TASK_LIST_FOCUS


def _write(tmp_path: Path) -> Path:
    tasks: list[Task] = add_task_to_folder([], "work", "X")
    tasks = schedule_task(tasks, tasks[0].id, date.today())
    tasks[0].project_id = "p1"
    tasks = add_task(tasks, "B")
    tasks = add_task(tasks, "A")
    data_file = tmp_path / "data.json"
    save_data(
        tasks,
        [Folder(name="Work", id="work")],
        data_file,
        projects=[Project(title="Launch", id="p1", folder_id="work")],
    )
    return data_file


def _labels(app: GtdApp) -> list[str]:
    lv = app.query_one("#task-list", ListView)
    return [str(item.query_one(Label).render()) for item in lv.children]


def _titles(app: GtdApp) -> list[str]:
    return [e.title for e in app._list_entries if e is not None]


async def test_today_is_one_list_with_origin_suffix(tmp_path: Path) -> None:
    app = GtdApp(data_file=_write(tmp_path), config=CFG_TASK_LIST_FOCUS)
    async with app.run_test() as pilot:
        await pilot.pause()
        labels = _labels(app)
        assert not any("Also Due" in lbl for lbl in labels)
        assert _titles(app) == ["A", "B", "X"]
        x_label = next(lbl for lbl in labels if lbl.startswith("X"))
        assert "Work › Launch" in x_label


async def test_shift_k_moves_other_folder_task_up(tmp_path: Path) -> None:
    app = GtdApp(data_file=_write(tmp_path), config=CFG_TASK_LIST_FOCUS)
    async with app.run_test() as pilot:
        await pilot.pause()
        await pilot.press("G", "K")
        await pilot.pause()
        assert _titles(app) == ["A", "X", "B"]
        x = next(t for t in app._all_tasks if t.title == "X")
        assert x.folder_id == "work"
