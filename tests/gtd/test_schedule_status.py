"""BACKLOG-110: scheduled-date indicator status."""

from datetime import date

from gtd_tui.gtd.operations import schedule_status
from gtd_tui.gtd.task import Task

REF = date(2026, 12, 6)  # Sunday


def test_none_when_unscheduled() -> None:
    assert schedule_status(Task(title="x"), as_of=REF) is None


def test_today() -> None:
    assert schedule_status(Task(title="x", scheduled_date=REF), as_of=REF) == (
        "today",
        "today",
    )


def test_overdue_counts_as_today() -> None:
    task = Task(title="x", scheduled_date=date(2026, 12, 1))
    assert schedule_status(task, as_of=REF) == ("today", "today")


def test_future_uses_relative_date() -> None:
    task = Task(title="x", scheduled_date=date(2026, 12, 9))
    assert schedule_status(task, as_of=REF) == ("Wednesday", "future")
