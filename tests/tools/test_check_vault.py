"""Frontmatter checks in tools/check_vault.py (T-0012)."""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.normpath(
    os.path.join(os.path.dirname(__file__), "..", "..", "tools")
))

import check_vault  # noqa: E402

COMPLETE = (
    "---\n"
    "title: Beispiel\n"
    "type: requirement\n"
    "tags: [topic/requirements]\n"
    "status: entwurf\n"
    "created: 2026-08-19\n"
    "updated: 2026-08-19\n"
    "review_after: 2026-11-19\n"
    "---\n\nText\n"
)

WITHOUT_REVIEW = (
    "---\n"
    "title: Beispiel\n"
    "type: requirement\n"
    "tags: [topic/requirements]\n"
    "status: entwurf\n"
    "created: 2026-08-19\n"
    "updated: 2026-08-19\n"
    "---\n\nText\n"
)


def check(text):
    errors = []
    check_vault.check_frontmatter("REQ-0001 Beispiel.md", text, errors)
    return errors


def test_complete_requirement_passes():
    assert check(COMPLETE) == []


def test_requirement_without_review_date_fails():
    errors = check(WITHOUT_REVIEW)
    assert len(errors) == 1
    assert "review_after" in errors[0]


def test_empty_board_is_not_an_orphan():
    """A freshly handed-over project starts with an empty board (T-0038).

    The board is plugin-owned and carries cards, not prose links. Empty is its
    legitimate starting state and must not greet a new project with a warning.
    """
    _targets, errors, warnings = check_vault.check_links(
        "knowledge/10-pm/board.md", "---\n\nkanban-plugin: board\n\n---\n\n## Ready\n", set())
    assert errors == []
    assert warnings == []


# --- a troubleshooting note nobody can find by its error (T-0045) ---

def recognition(line):
    text = "---\ntitle: X\ntype: troubleshooting\n" + line + "---\n\nText\n"
    warnings = []
    check_vault.check_error_text("knowledge/30-troubleshooting/X.md", text, warnings)
    return warnings


def test_missing_error_text_warns():
    assert "error_text" in recognition("")[0]


def test_unparsable_error_text_warns():
    assert len(recognition('error_text: ["offen\n')) == 1


def test_too_short_error_text_warns():
    assert len(recognition('error_text: ["403"]\n')) == 1


def test_present_error_text_passes():
    assert recognition('error_text: ["very specific failure"]\n') == []


def test_declared_absence_passes():
    """Some problems have no message; saying so is an answer, silence is not."""
    assert recognition("error_text: []\n") == []


def test_other_types_need_no_error_text():
    warnings = []
    check_vault.check_error_text("X.md", COMPLETE, warnings)
    assert warnings == []


# --- a wrapped link and a missing note are different mistakes (T-0045) ---

def link_errors(body):
    return check_vault.check_links("X.md", body, {"Lange Notiz"})[1]


def test_wrapped_link_is_named_as_such():
    assert link_errors("siehe [[Lange\n  Notiz]]") == [
        "X.md: wikilink wrapped across lines [[Lange Notiz]]"]


def test_missing_target_stays_broken_link():
    assert link_errors("siehe [[Fehlt]]") == ["X.md: broken wikilink [[Fehlt]]"]
