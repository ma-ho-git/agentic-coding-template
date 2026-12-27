"""The linter means the same thing everywhere (T-0050).

Without a pinned rule set every ruff release changes what "no new findings" means.
CI runs the linter itself; these tests keep the setup around it honest.
"""
from __future__ import annotations

import os
import re
import tomllib
from collections import Counter

REPO_ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", ".."))
SKIPPED = {".git", ".venv", "venv", "node_modules", "dist", "build"}
QUOTED_RULE = re.compile(r'"([A-Z]+\d*)"')
REASON = re.compile(r"#\s*\S.{9,}")
# Families a rigid or security rule of this project stands behind.
INDISPENSABLE = {"E", "F", "S", "BLE", "SIM", "PLW", "RUF100"}
INLINE = re.compile(r"#\s*(?:(?:ruff|flake8)\s*:\s*)?no" r"qa\b.*", re.IGNORECASE)
EXPLAINED = re.compile(r"# no" r"qa: [A-Z]+\d+(?:, [A-Z]+\d+)* - \S.{9,}")
LINT_STEP = "      - name: Lint\n        run: ruff check .\n\n"


def read(*parts):
    with open(os.path.join(REPO_ROOT, *parts), encoding="utf-8") as handle:
        return handle.read()


def python_files():
    """Every Python file ruff sees, product code included."""
    for folder, folders, names in os.walk(REPO_ROOT):
        folders[:] = [name for name in folders if name not in SKIPPED]
        yield from (os.path.join(folder, name) for name in names if name.endswith(".py"))


def ignored_rules(lint):
    """Every rule or family switched off anywhere in the lint section."""
    lists = [lint.get("ignore", []), lint.get("extend-ignore", [])]
    for key in ("per-file-ignores", "extend-per-file-ignores"):
        lists.extend(lint.get(key, {}).values())
    return [rule for rules in lists for rule in rules]


def explained_rules(text):
    """Rules whose line carries a reason, one entry per line."""
    return [rule for line in text.splitlines() if REASON.search(line)
            for rule in QUOTED_RULE.findall(line)]


def test_rule_set_and_python_version_are_pinned():
    config = tomllib.loads(read("ruff.toml"))
    assert config["target-version"]
    assert set(config["lint"]["select"]) >= INDISPENSABLE


def test_no_folder_is_taken_out_of_the_check():
    config = tomllib.loads(read("ruff.toml"))
    everywhere = {**config, **config["lint"]}
    assert [key for key in everywhere if "exclude" in key or key == "include"] == []


def test_every_switched_off_rule_has_a_reason():
    text = read("ruff.toml")
    lint = tomllib.loads(text)["lint"]
    missing = Counter(ignored_rules(lint) + lint["select"]) - Counter(explained_rules(text))
    assert not missing


def test_every_inline_exception_has_a_reason():
    found = [(path, match) for path in python_files() for match in INLINE.findall(read(path))]
    assert found, "nothing found - the pattern no longer matches"
    assert [entry for entry in found if not EXPLAINED.match(entry[1])] == []


def test_ci_runs_the_linter_with_a_fixed_release():
    workflow = read(".github", "workflows", "rules.yml")
    assert re.search(r"^\s*run: [^#\n]*\bruff==\d+\.\d+\.\d+$", workflow, re.MULTILINE)
    assert LINT_STEP in workflow, "an extra condition could switch the step off"


def test_documented_fix_command_never_reformats():
    """Reformatting rewrites the hooks and leaves lines the linter then refuses."""
    commands = [line for name in ("active.md", "python.md") if os.path.exists(
                    os.path.join(REPO_ROOT, "stacks", name))
                for line in read("stacks", name).splitlines() if line.startswith("| Auto-fix")]
    assert [line for line in commands if "&& " in line and "ruff format ." in line] == []
