"""BACKLOG-115 guard: Down/Up must move the selection in every pop-up screen.

Arrows are re-posted as j/k by GtdApp.action_arrow_as_vim, so a screen that
only relied on the widget's native arrow handling would silently break.
Add new screens here.
"""

from __future__ import annotations

from collections.abc import Callable
from datetime import date
from pathlib import Path
from typing import Any

import pytest
from textual.screen import Screen
from textual.widgets import ListView

from gtd_tui.app import (
    AreaPickerScreen,
    CalendarScreen,
    GtdApp,
    HelpScreen,
    ImportMdScreen,
    SearchScreen,
    SnoozePickerScreen,
    _ActionPickerScreen,
)
from gtd_tui.gtd.area import Area
from gtd_tui.gtd.task import Task
from tests.cfg import CFG_TASK_LIST_FOCUS


def _list_index(screen: Screen[Any]) -> object:
    return screen.query_one(ListView).index


def _scroll_y(screen: Screen[Any]) -> object:
    return screen.query_one("#help-scroll").scroll_y


def _selected_date(screen: Screen[Any]) -> object:
    return screen._selected  # type: ignore[attr-defined]


def _search_index(screen: Screen[Any]) -> object:
    return screen.query_one("#search-results", ListView).index


CASES: list[tuple[str, Callable[[], Screen[Any]], Callable[[Screen[Any]], object]]] = [
    (
        "area_picker",
        lambda: AreaPickerScreen([Area(name="A1"), Area(name="A2")]),
        _list_index,
    ),
    (
        "action_picker",
        lambda: _ActionPickerScreen([("One", ("k", "1")), ("Two", ("k", "2"))]),
        _list_index,
    ),
    ("snooze_picker", SnoozePickerScreen, _list_index),
    ("import_md", lambda: ImportMdScreen(folders=[], areas=[]), _list_index),
    ("calendar", lambda: CalendarScreen(date(2026, 12, 9)), _selected_date),
    ("help", HelpScreen, _scroll_y),
    (
        "search",
        lambda: SearchScreen([Task(title="alpha one"), Task(title="alpha two")]),
        _search_index,
    ),
]


@pytest.mark.parametrize("name,factory,state", CASES, ids=[c[0] for c in CASES])
async def test_down_up_change_selection(
    tmp_path: Path,
    name: str,
    factory: Callable[[], Screen[Any]],
    state: Callable[[Screen[Any]], object],
) -> None:
    app = GtdApp(data_file=tmp_path / "data.json", config=CFG_TASK_LIST_FOCUS)
    async with app.run_test() as pilot:
        await pilot.pause()
        screen = factory()
        app.push_screen(screen)
        await pilot.pause()
        if name == "import_md":
            screen.query_one(ListView).focus()
        if name == "search":
            await pilot.press(*"alpha")
            await pilot.pause()
        start = state(screen)
        await pilot.press("down")
        await pilot.pause()
        moved = state(screen)
        assert moved != start, f"{name}: Down did nothing"
        await pilot.press("up")
        await pilot.pause()
        assert state(screen) != moved, f"{name}: Up did nothing"


# Screens not driven above, with the reason. A new ModalScreen must go in
# CASES or here, so nobody forgets to check its arrow keys.
EXEMPT = {
    "TaskDetailScreen": "fields are VimInputs; arrows stay native (SkipAction)",
    "WeeklyReviewScreen": "same scroll handling as HelpScreen (j/k scroll)",
}


def test_every_modal_screen_is_covered() -> None:
    from textual.screen import ModalScreen

    import gtd_tui.app as app_module

    screens = {
        name
        for name, obj in vars(app_module).items()
        if isinstance(obj, type)
        and issubclass(obj, ModalScreen)
        and obj.__module__ == app_module.__name__
    }
    covered = {type(factory()).__name__ for _, factory, _ in CASES} | set(EXEMPT)
    assert screens - covered == set(), "add these screens to CASES or EXEMPT"
