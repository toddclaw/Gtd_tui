"""BACKLOG-111: Today is one merged, reorderable priority list."""

from datetime import date

from gtd_tui.gtd.operations import (
    add_task,
    add_task_to_folder,
    insert_task_after,
    move_today_block,
    schedule_task,
    today_tasks,
)
from gtd_tui.gtd.task import Task


def _setup() -> list[Task]:
    # Today: A, B (home) then X (custom folder, due today)
    tasks = add_task_to_folder([], "custom", "X")
    tasks = schedule_task(tasks, tasks[0].id, date.today())
    tasks = add_task(tasks, "B")
    tasks = add_task(tasks, "A")
    return tasks


def _titles(tasks: list[Task]) -> list[str]:
    return [t.title for t in today_tasks(tasks)]


def _id(tasks: list[Task], title: str) -> str:
    return next(t.id for t in tasks if t.title == title)


def test_unranked_other_tasks_follow_home_tasks() -> None:
    assert _titles(_setup()) == ["A", "B", "X"]


def test_move_other_folder_task_up_past_home_task() -> None:
    tasks = _setup()
    tasks = move_today_block(tasks, {_id(tasks, "X")}, -1)
    assert _titles(tasks) == ["A", "X", "B"]
    tasks = move_today_block(tasks, {_id(tasks, "X")}, -1)
    assert _titles(tasks) == ["X", "A", "B"]


def test_move_keeps_other_task_in_its_folder() -> None:
    tasks = _setup()
    x = next(t for t in tasks if t.title == "X")
    tasks = move_today_block(tasks, {x.id}, -1)
    assert x.folder_id == "custom"
    assert x.today_position is not None


def test_move_home_task_down_past_other_task() -> None:
    tasks = _setup()
    tasks = move_today_block(tasks, {_id(tasks, "B")}, 1)
    assert _titles(tasks) == ["A", "X", "B"]


def test_move_at_edge_is_noop() -> None:
    tasks = _setup()
    tasks = move_today_block(tasks, {_id(tasks, "A")}, -1)
    tasks = move_today_block(tasks, {_id(tasks, "X")}, 1)
    assert _titles(tasks) == ["A", "B", "X"]


def test_move_block() -> None:
    tasks = _setup()
    tasks = move_today_block(tasks, {_id(tasks, "B"), _id(tasks, "X")}, -1)
    assert _titles(tasks) == ["B", "X", "A"]


def test_insert_after_other_folder_task() -> None:
    tasks = _setup()
    tasks = move_today_block(tasks, {_id(tasks, "X")}, -1)  # A X B
    tasks = insert_task_after(tasks, _id(tasks, "X"), "N")
    assert _titles(tasks) == ["A", "X", "N", "B"]


def test_rescheduling_clears_today_position() -> None:
    tasks = _setup()
    tasks = move_today_block(tasks, {_id(tasks, "X")}, -1)
    tasks = schedule_task(tasks, _id(tasks, "X"), date(2099, 1, 1))
    assert next(t for t in tasks if t.title == "X").today_position is None
