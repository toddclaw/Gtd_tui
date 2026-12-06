"""Every locale's help_text must stay structurally in sync with English."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest
from textual.content import Content

LOCALES = sorted((Path(__file__).parent.parent / "gtd_tui/i18n/locales").glob("*.json"))
# Style tags used in help_text; any other [x] must be escaped as \[x].
_TAG = re.compile(r"(?<!\\)\[/?(?:bold red|bold|yellow)\]")


def _help(path: Path) -> str:
    return str(json.loads(path.read_text(encoding="utf-8"))["help_text"])


EN = _help(next(p for p in LOCALES if p.stem == "en"))


@pytest.mark.parametrize("path", LOCALES, ids=lambda p: p.stem)
def test_same_line_count_as_english(path: Path) -> None:
    assert _help(path).count("\n") == EN.count("\n")


@pytest.mark.parametrize("path", LOCALES, ids=lambda p: p.stem)
def test_same_markup_tags_as_english(path: Path) -> None:
    assert sorted(_TAG.findall(_help(path))) == sorted(_TAG.findall(EN))


@pytest.mark.parametrize("path", LOCALES, ids=lambda p: p.stem)
def test_language_placeholder_present(path: Path) -> None:
    assert _help(path).count("{language}") == 1


@pytest.mark.parametrize("path", LOCALES, ids=lambda p: p.stem)
def test_literal_brackets_survive_markup(path: Path) -> None:
    """Only real style tags may be consumed; literal [x] must be written \\[x]."""
    raw = _help(path)
    expected = _TAG.sub("", raw).replace("\\[", "[")
    assert Content.from_markup(raw).plain == expected
