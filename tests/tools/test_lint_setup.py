"""The linter means the same thing everywhere (T-0050).

Without a pinned rule set every ruff release changes what "no new findings" means.
CI runs the linter itself; these tests keep the setup around it honest.
"""
from __future__ import annotations

import os
import re
import tomllib

REPO_ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", ".."))
RULE_CODE = re.compile(r'"[A-Z]+\d+"')
REASON = re.compile(r"#\s*\S.{9,}")


def read(*parts):
    with open(os.path.join(REPO_ROOT, *parts), encoding="utf-8") as handle:
        return handle.read()


def python_files():
    for top in (".claude", "tools", "tests"):
        for folder, _, names in os.walk(os.path.join(REPO_ROOT, top)):
            yield from (os.path.join(folder, name) for name in names if name.endswith(".py"))


def switched_off(text):
    """Lines naming single rules, everything after the selection."""
    return [line for line in text.split("\nignore = [")[1].splitlines() if RULE_CODE.search(line)]


def test_rule_set_and_python_version_are_pinned():
    config = tomllib.loads(read("ruff.toml"))
    assert config["target-version"]
    assert config["lint"]["select"], "without select the defaults of the installed release apply"


def test_every_switched_off_rule_has_a_reason():
    lines = switched_off(read("ruff.toml"))
    assert lines, "nothing found - the pattern no longer matches the file"
    assert [line for line in lines if not REASON.search(line)] == []


def test_every_inline_exception_has_a_reason():
    marker = "# no" + "qa"
    bare = [path for path in python_files() for line in read(path).splitlines()
            if marker in line and not re.search(marker + r": [A-Z]+\d+ - \S.{9,}", line)]
    assert bare == []


def test_ci_runs_the_documented_command_with_a_fixed_release():
    workflow = read(".github", "workflows", "rules.yml")
    assert re.search(r"ruff==\d+\.\d+\.\d+\b", workflow)
    assert re.search(r"^\s*(?:run: )?ruff check \.$", workflow, re.MULTILINE)
