"""The commit range CI has to check for a push (T-0054).

A new branch has no previous state. Checking only its last commit let a secret
file from an earlier one through.
"""
from __future__ import annotations

import os
import subprocess
import sys

import pytest

REPO_ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(REPO_ROOT, "tools"))

import ci_range

UNKNOWN = "0" * 40


def git(*arguments):
    result = subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid",
                             *arguments], check=True, capture_output=True, text=True)
    return result.stdout.strip()


@pytest.fixture
def pushed(tmp_path, monkeypatch):
    """A checkout of main, one commit deep, the way CI sees it."""
    monkeypatch.chdir(tmp_path)
    git("init", "-q", "-b", "main")
    git("commit", "-q", "--allow-empty", "-m", "start")
    git("update-ref", "refs/remotes/origin/main", "HEAD")
    return tmp_path


def test_known_previous_state_is_the_start(pushed):
    before = git("rev-parse", "HEAD")
    git("commit", "-q", "--allow-empty", "-m", "next")
    assert ci_range.push_range(before, "main", "main") == before + "..HEAD"


@pytest.mark.parametrize("before", [UNKNOWN, "", "nonsense"])
def test_new_branch_is_checked_from_where_it_left_the_default(before, pushed):
    git("checkout", "-q", "-b", "work")
    assert ci_range.push_range(before, "work", "main") == "origin/main...HEAD"


def test_first_push_of_the_default_branch_checks_everything(pushed):
    assert ci_range.push_range(UNKNOWN, "main", "main") == "--all"


def test_branch_without_common_history_checks_everything(pushed):
    git("checkout", "-q", "--orphan", "island")
    git("commit", "-q", "--allow-empty", "-m", "alone")
    assert ci_range.push_range(UNKNOWN, "island", "main") == "--all"


def test_missing_default_branch_checks_everything(pushed):
    assert ci_range.push_range(UNKNOWN, "work", "trunk") == "--all"


def test_workflow_uses_it_without_pasting_names_into_the_shell():
    """A branch name is chosen by whoever pushes; in a script it would be code."""
    path = os.path.join(REPO_ROOT, ".github", "workflows", "rules.yml")
    with open(path, encoding="utf-8") as handle:
        text = handle.read()
    assert "tools/ci_range.py" in text
    assert "HEAD~1" not in text
    assert "${{ github.ref_name }}" not in text
