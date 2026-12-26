"""What the vault already knows about a task (T-0046)."""
from __future__ import annotations

import os
import subprocess
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import task_context  # noqa: E402

REQUIREMENT = "REQ-0001 Etwas"


# Over the three-parameter limit: each one is a part of the note being written.
def write(root, relative, title, body="", extra=""):
    path = root / "knowledge" / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("---\ntitle: {0}\n{1}---\n\n{2}\n".format(title, extra, body),
                    encoding="utf-8")


def make_vault(root, task_body="", requirement_body=""):
    write(root, "10-pm/tasks/T-0001 Aufgabe.md", "Aufgabe", task_body,
          'implements: ["[[{0}]]"]\n'.format(REQUIREMENT))
    write(root, "05-requirements/{0}.md".format(REQUIREMENT), "Etwas", requirement_body)


def note(root, name, body="", extra="status: active\n"):
    write(root, "20-knowledge/{0}.md".format(name), name, body, extra)


def found(root):
    return [(entry["title"], entry["reason"]) for entry in
            task_context.find_context(str(root), "T-0001")]


def test_reasons_come_in_order(tmp_path):
    make_vault(tmp_path, "[[Direkt]] und `src/app.py`", "[[Regel]]")
    note(tmp_path, "Datei", "Betrifft `app.py`.")
    note(tmp_path, "Zurueck", "[[{0}]]".format(REQUIREMENT))
    note(tmp_path, "Regel")
    note(tmp_path, "Direkt")
    assert [title for title, _reason in found(tmp_path)] == ["Direkt", "Regel", "Zurueck", "Datei"]
    assert len({reason for _title, reason in found(tmp_path)}) == 4


def test_strongest_reason_wins(tmp_path):
    make_vault(tmp_path, "[[Direkt]]", "[[Direkt]]")
    note(tmp_path, "Direkt", "[[{0}]]".format(REQUIREMENT))
    assert len(found(tmp_path)) == 1


def test_shared_topic_tag_is_no_reason(tmp_path):
    make_vault(tmp_path)
    note(tmp_path, "Nur Tag", extra="tags: [topic/meta]\n")
    assert found(tmp_path) == []


def test_deprecated_note_is_left_out(tmp_path):
    make_vault(tmp_path, "[[Alt]]")
    note(tmp_path, "Alt", extra="status: deprecated\n")
    assert found(tmp_path) == []


def test_link_by_alias_counts(tmp_path):
    make_vault(tmp_path, "[[Spitzname]]")
    note(tmp_path, "Langer Titel", extra='aliases: ["Spitzname"]\n')
    assert [title for title, _reason in found(tmp_path)] == ["Langer Titel"]


def test_widely_named_file_is_no_reason(tmp_path):
    """A file half the vault mentions says nothing about this task."""
    make_vault(tmp_path, "`config.json`")
    for index in range(task_context.LIMIT + 1):
        note(tmp_path, "Notiz {0}".format(index), "`config.json`")
    assert found(tmp_path) == []
    result = run(tmp_path, "T-0001")
    assert "config.json" in result.stdout and "6 notes" in result.stdout


def test_same_name_elsewhere_is_no_reason(tmp_path):
    make_vault(tmp_path, "`skills/task-next/SKILL.md`")
    note(tmp_path, "Fremd", "`examples/pdf/SKILL.md`")
    note(tmp_path, "Kurz", "`SKILL.md`")
    note(tmp_path, "Lang", "`.claude/skills/task-next/SKILL.md`")
    assert [title for title, _reason in found(tmp_path)] == ["Kurz", "Lang"]


def test_file_name_must_match_whole(tmp_path):
    make_vault(tmp_path, "`check.py`")
    note(tmp_path, "Andere", "`precheck.py`")
    assert found(tmp_path) == []


def test_task_without_requirement_works(tmp_path):
    write(tmp_path, "10-pm/tasks/T-0001 Aufgabe.md", "Aufgabe", "[[Direkt]]",
          "infrastruktur: Werkzeug\n")
    note(tmp_path, "Direkt")
    assert len(found(tmp_path)) == 1


# --- command line ---

def run(root, *arguments):
    return subprocess.run([sys.executable, os.path.join(ROOT, "tools", "task_context.py"),
                           *arguments], cwd=root, capture_output=True, text=True, check=False)


def test_output_is_capped_and_says_so(tmp_path):
    names = ["Notiz {0}".format(index) for index in range(8)]
    make_vault(tmp_path, " ".join("[[{0}]]".format(name) for name in names))
    for name in names:
        note(tmp_path, name)
    result = run(tmp_path, "T-0001")
    assert result.returncode == 0
    assert result.stdout.count("knowledge/20-knowledge/") == 5
    assert "3 more" in result.stdout


def test_nothing_found_is_said(tmp_path):
    make_vault(tmp_path)
    result = run(tmp_path, "T-0001")
    assert result.returncode == 0
    assert "No notes" in result.stdout


def test_unknown_task_is_an_error(tmp_path):
    make_vault(tmp_path)
    result = run(tmp_path, "T-9999")
    assert result.returncode == 1
    assert "T-9999" in result.stderr
    assert result.stdout == ""


def test_malformed_id_shows_usage(tmp_path):
    for arguments in ((), ("../x",), ("T-1", "T-2")):
        assert run(tmp_path, *arguments).returncode == 2


def test_missing_vault_is_an_error(tmp_path):
    assert run(tmp_path, "T-0001").returncode == 1
