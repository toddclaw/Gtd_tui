"""BACKLOG-104: '/' search inside the help screen."""

from __future__ import annotations

from pathlib import Path

from gtd_tui.app import GtdApp, HelpScreen, find_text_matches
from tests.cfg import CFG_TASK_LIST_FOCUS


def test_find_text_matches_is_case_insensitive() -> None:
    assert find_text_matches("Foo bar\nbaz foo", "foo") == [(0, 3), (12, 15)]


def test_find_text_matches_empty_query() -> None:
    assert find_text_matches("abc", "") == []


async def _open_help(pilot) -> HelpScreen:  # type: ignore[no-untyped-def]
    await pilot.pause()
    await pilot.press("question_mark")
    await pilot.pause()
    screen = pilot.app.screen
    assert isinstance(screen, HelpScreen)
    return screen


async def test_slash_search_jumps_and_n_advances(tmp_path: Path) -> None:
    app = GtdApp(data_file=tmp_path / "data.json", config=CFG_TASK_LIST_FOCUS)
    async with app.run_test() as pilot:
        screen = await _open_help(pilot)
        await pilot.press("slash", *"suspend", "enter")
        await pilot.pause()
        assert isinstance(app.screen, HelpScreen)
        assert len(screen._matches) >= 1
        assert screen._match_idx == 0
        assert screen.query_one("#help-scroll").scroll_y > 0
        await pilot.press("n")
        await pilot.pause()
        assert screen._match_idx == 1 % len(screen._matches)


async def test_escape_clears_search_then_closes(tmp_path: Path) -> None:
    app = GtdApp(data_file=tmp_path / "data.json", config=CFG_TASK_LIST_FOCUS)
    async with app.run_test() as pilot:
        screen = await _open_help(pilot)
        await pilot.press("slash", *"undo", "enter")
        await pilot.pause()
        assert screen._matches
        await pilot.press("escape")
        await pilot.pause()
        assert isinstance(app.screen, HelpScreen)
        assert screen._matches == []
        await pilot.press("escape")
        await pilot.pause()
        assert not isinstance(app.screen, HelpScreen)


def test_visual_row_counts_wrapped_lines() -> None:
    from gtd_tui.app import visual_row

    text = "aaaa bbbb cccc\nzz"
    assert visual_row(text, text.index("aaaa"), width=5) == 0
    assert visual_row(text, text.index("cccc"), width=5) == 2
    assert visual_row(text, text.index("zz"), width=5) == 3
    assert visual_row(text, text.index("zz"), width=80) == 1


def test_visual_row_counts_blank_lines() -> None:
    from gtd_tui.app import visual_row

    text = "a\n\nb"
    assert visual_row(text, text.index("b"), width=5) == 2


async def test_h_m_l_jump_to_top_middle_end(tmp_path: Path) -> None:
    app = GtdApp(data_file=tmp_path / "data.json", config=CFG_TASK_LIST_FOCUS)
    async with app.run_test() as pilot:
        screen = await _open_help(pilot)
        scroll = screen.query_one("#help-scroll")
        await pilot.press("L")
        await pilot.pause()
        assert scroll.scroll_y == scroll.max_scroll_y > 0
        await pilot.press("M")
        await pilot.pause()
        assert abs(scroll.scroll_y - scroll.max_scroll_y // 2) <= 1
        await pilot.press("H")
        await pilot.pause()
        assert scroll.scroll_y == 0
