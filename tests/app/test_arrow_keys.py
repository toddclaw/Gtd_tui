"""BACKLOG-115: arrow keys behave like h/j/k/l everywhere except text fields."""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path

from textual.widgets import ListView

from gtd_tui.app import GtdApp, ImportMdScreen
from gtd_tui.config import load_config
from gtd_tui.gtd.operations import add_task
from gtd_tui.storage.file import save_data
from gtd_tui.widgets.vim_input import VimInput
from tests.cfg import CFG_TASK_LIST_FOCUS


def _data(tmp_path: Path) -> Path:
    tasks = add_task([], "B")
    tasks = add_task(tasks, "A")
    data_file = tmp_path / "data.json"
    save_data(tasks, [], data_file)
    return data_file


async def test_left_right_move_between_sidebar_and_task_list(tmp_path: Path) -> None:
    cfg = replace(load_config(), startup_focus_sidebar=True, language="en")
    app = GtdApp(data_file=_data(tmp_path), config=cfg)
    async with app.run_test() as pilot:
        await pilot.pause()
        assert app.focused is app.query_one("#sidebar", ListView)
        await pilot.press("right")
        await pilot.pause()
        assert app.focused is app.query_one("#task-list", ListView)
        await pilot.press("left")
        await pilot.pause()
        assert app.focused is app.query_one("#sidebar", ListView)


async def test_down_up_move_like_j_k(tmp_path: Path) -> None:
    app = GtdApp(data_file=_data(tmp_path), config=CFG_TASK_LIST_FOCUS)
    async with app.run_test() as pilot:
        await pilot.pause()
        lv = app.query_one("#task-list", ListView)
        await pilot.press("down")
        await pilot.pause()
        assert lv.index == 1
        await pilot.press("up")
        await pilot.pause()
        assert lv.index == 0


async def test_arrows_still_move_text_cursor_in_insert_mode(tmp_path: Path) -> None:
    app = GtdApp(data_file=_data(tmp_path), config=CFG_TASK_LIST_FOCUS)
    async with app.run_test() as pilot:
        await pilot.pause()
        await pilot.press("o", "a", "b", "left", "X")
        await pilot.pause()
        assert app.query_one("#vim-input", VimInput).value == "aXb"
        assert app._mode == "INSERT"


async def test_import_md_folder_list_j_k(tmp_path: Path) -> None:
    app = GtdApp(data_file=_data(tmp_path), config=CFG_TASK_LIST_FOCUS)
    async with app.run_test() as pilot:
        await pilot.pause()
        screen = ImportMdScreen(folders=[], areas=[])
        app.push_screen(screen)
        await pilot.pause()
        lv = screen.query_one("#import-md-folder-list", ListView)
        lv.focus()
        await pilot.pause()
        await pilot.press("j")
        await pilot.pause()
        assert lv.index == 1
        await pilot.press("up")
        await pilot.pause()
        assert lv.index == 0
