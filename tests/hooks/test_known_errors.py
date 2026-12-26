"""Known solutions arrive when a command fails (T-0045).

The payload shapes are copied from a real session, not from the docs: a failed
command carries `error`, a failure hidden by a pipe carries `tool_response`.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time

import pytest

from hook_runner import REPO_ROOT, run_hook

sys.path.insert(0, REPO_ROOT + "/.claude/hooks")
import git_guard  # noqa: E402

HEREDOC = "Deutsche Anführungszeichen brechen Python-Heredocs"
WIKILINK = "Wikilink über Zeilenumbruch wird nicht erkannt"
PROXY = "Git-Proxy verweigert Push"
GUARD = "git_guard verwechselt Erwähnung mit Gebrauch"
TITLES = (HEREDOC, WIKILINK, PROXY, GUARD)

HEREDOC_COMMAND = "python3 - <<'PY'\nx = (\nPY"
HEREDOC_ERROR = "Exit code 1\n    x = (\n        ^\nSyntaxError: '(' was never closed"
WIKILINK_ERROR = "ERROR T-0001.md: wikilink wrapped across lines [[REQ-0007 Grenzen und Benennung]]"
PROXY_ERROR = ("remote: access denied by the git proxy: a/b is not in this session's "
               "authorized repository set")


def failed(error, command="python3 x.py"):
    return {"hook_event_name": "PostToolUseFailure", "tool_name": "Bash",
            "tool_input": {"command": command}, "error": error}


def succeeded(stdout, command="python3 x.py | tail -1", stderr=""):
    return {"hook_event_name": "PostToolUse", "tool_name": "Bash",
            "tool_input": {"command": command},
            "tool_response": {"stdout": stdout, "stderr": stderr}}


def hint(event, project_dir=None):
    """The injected context, empty when the hook stayed silent."""
    code, out, err = run_hook("known_errors.py", event, project_dir)
    assert code == 0, err
    if not out.strip():
        return ""
    answer = json.loads(out)["hookSpecificOutput"]
    assert answer["hookEventName"] == event["hook_event_name"]
    return answer["additionalContext"]


# Over the three-parameter limit: each one is a part of the note being written.
def write_note(root, name, error_text, extra="status: active", body="Neu starten."):
    folder = root / "knowledge" / "30-troubleshooting"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / (name + ".md")).write_text(
        "---\ntitle: {0}\n{1}\nerror_text: {2}\n---\n\n# {0}\n\n## Lösung\n\n{3}\n\n"
        "## Vorbeugung\n\nNichts.\n".format(name, extra, error_text, body), encoding="utf-8")


# --- the real notes answer the real errors ---

# ids keep the error texts out of pytest's own output - it would trigger the hook
@pytest.mark.parametrize("command, error, title", [
    (HEREDOC_COMMAND, HEREDOC_ERROR, HEREDOC),
    (HEREDOC_COMMAND, "SyntaxError: unterminated string literal (detected at line 4)", HEREDOC),
    ("python3 tools/check_vault.py", WIKILINK_ERROR, WIKILINK),
    ("git push", PROXY_ERROR, PROXY),
], ids=["paren", "string", "wikilink", "proxy"])
def test_failure_names_exactly_one_note(command, error, title):
    text = hint(failed(error, command))
    assert [known for known in TITLES if known in text.split("\n")[1]] == [title]
    assert text.count("knowledge/30-troubleshooting/") == 1
    assert text.startswith("[FLEXIBLE]")


def test_hint_carries_the_solution():
    assert "Suchmuster" in hint(failed(HEREDOC_ERROR, HEREDOC_COMMAND))


@pytest.mark.parametrize("stream", ["stdout", "stderr"])
def test_failure_hidden_by_pipe_is_seen(stream):
    event = succeeded("", "python3 - <<'PY' 2>&1 | tail -1\nx = (\nPY")
    event["tool_response"][stream] = "SyntaxError: '(' was never closed"
    assert HEREDOC in hint(event)


# --- silence is the normal case ---

@pytest.mark.parametrize("error", [
    "ls: cannot access 'x': No such file or directory",
    "FAILED tests/a.py::test_b - AssertionError: assert 1 == 2",
    "The requested URL returned error: 403",
    "SyntaxError: invalid syntax",
    "ERROR T-0045.md: broken wikilink [[Notiz, die es noch nicht gibt]]",
    HEREDOC_ERROR,  # the same message without a heredoc is an ordinary typo
    "",
], ids=["missing-file", "pytest", "plain-403", "syntax", "missing-note", "no-heredoc", "empty"])
def test_foreign_errors_stay_silent(error):
    assert hint(failed(error)) == ""


def test_reading_the_notes_stays_silent():
    with open(REPO_ROOT + "/knowledge/30-troubleshooting/" + HEREDOC + ".md",
              encoding="utf-8") as handle:
        note = handle.read()
    assert hint(succeeded(note, "cat knowledge/30-troubleshooting/*.md")) == ""
    assert hint(succeeded(note, "git show HEAD")) == ""


def test_error_text_in_command_alone_stays_silent():
    """Searching for a message is not suffering it."""
    assert hint(succeeded("nothing found", "grep 'access denied by the git proxy' log")) == ""


def test_deprecated_note_stays_silent(tmp_path):
    write_note(tmp_path, "Alt", '["very specific failure"]', "status: deprecated")
    assert hint(failed("very specific failure"), tmp_path) == ""


# --- limits and broken surroundings ---

def test_at_most_two_notes(tmp_path):
    for name in ("Eins", "Zwei", "Drei"):
        write_note(tmp_path, name, '["very specific failure"]')
    text = hint(failed("very specific failure"), tmp_path)
    assert text.count("knowledge/30-troubleshooting/") == 2


def test_long_solution_is_cut(tmp_path):
    write_note(tmp_path, "Lang", '["very specific failure"]', body="wort " * 2000)
    assert len(hint(failed("very specific failure"), tmp_path)) < 2000


def test_missing_vault_stays_silent(tmp_path):
    assert hint(failed(HEREDOC_ERROR), tmp_path) == ""


@pytest.mark.parametrize("error_text", ["kaputt", '["offen', "[]", '[""]', "[1, 2]", '["kurz"]'])
def test_unusable_error_text_is_skipped(tmp_path, error_text):
    write_note(tmp_path, "Kaputt", error_text)
    write_note(tmp_path, "Gut", '["very specific failure"]')
    assert "Gut" in hint(failed("kurz: very specific failure"), tmp_path)
    assert "Kaputt" not in hint(failed("kurz: very specific failure"), tmp_path)


def test_unreadable_note_is_skipped(tmp_path):
    write_note(tmp_path, "Gut", '["very specific failure"]')
    (tmp_path / "knowledge" / "30-troubleshooting" / "Ordner.md").mkdir()
    assert "Gut" in hint(failed("very specific failure"), tmp_path)


@pytest.mark.parametrize("response", [None, "SyntaxError: '(' was never closed", 7, []])
def test_unexpected_response_shape_survives(response):
    event = succeeded("", HEREDOC_COMMAND)
    event["tool_response"] = response
    assert (HEREDOC in hint(event)) == isinstance(response, str)


def test_two_hundred_notes_under_a_second(tmp_path):
    for index in range(200):
        write_note(tmp_path, "Notiz {0}".format(index), '["failure number {0}!"]'.format(index),
                   body="Text. " * 500)
    started = time.monotonic()
    assert "Notiz 199" in hint(failed("failure number 199!"), tmp_path)
    assert time.monotonic() - started < 1


# --- refusals: git_guard fires neither event, so it carries the hint itself ---

# assembled at runtime, see the note this block is about
PUSH_MAIN = "git push origin ma" + "in"


def refusal(command, project_dir=None):
    _code, out, _err = run_hook("git_guard.py", {"tool_input": {"command": command}}, project_dir)
    answer = json.loads(out)["hookSpecificOutput"]
    assert answer["permissionDecision"] == "deny"
    return answer["permissionDecisionReason"]


def test_refused_heredoc_names_the_note():
    text = refusal("python3 - <<'PY'\n" + "x = 1\n" * 100 + "s = '" + PUSH_MAIN + "'\nPY")
    assert GUARD in text


def test_refused_real_push_gives_no_workaround():
    """The note explains how to split literals - never offer that to a real push."""
    assert GUARD not in refusal(PUSH_MAIN)


def test_refusal_survives_a_broken_vault(tmp_path):
    folder = tmp_path / "knowledge"
    folder.mkdir()
    (folder / "30-troubleshooting").write_text("kein Ordner", encoding="utf-8")
    refusal("cat <<X\n" + PUSH_MAIN + "\nX", tmp_path)


def test_refusal_survives_a_blocking_note(tmp_path):
    """Opening a FIFO waits forever; past the hook timeout the command would run."""
    folder = tmp_path / "knowledge" / "30-troubleshooting"
    folder.mkdir(parents=True)
    os.mkfifo(str(folder / "x.md"))
    started = time.monotonic()
    refusal("cat <<'X'\n" + PUSH_MAIN + "\nX", tmp_path)
    assert time.monotonic() - started < 5


@pytest.mark.parametrize("error", [
    subprocess.TimeoutExpired("x", 1), OSError("no interpreter")], ids=["slow", "missing"])
def test_refusal_survives_a_failing_lookup(monkeypatch, error):
    """Whatever the lookup does, the rigid guardrail answers."""
    def explode(*_args, **_kwargs):
        raise error

    monkeypatch.setattr(git_guard.subprocess, "run", explode)
    assert git_guard.known_solution("text", "cat <<'X'\n" + PUSH_MAIN + "\nX") == ""


@pytest.mark.parametrize("filler", [
    "cat <<'a'\n" * 20000, "<<'a'" * 20000, "cat <<'a'\n" + "\n" * 60000,
], ids=["openers", "one-line", "blank-lines"])
def test_refusal_is_quick_for_long_commands(filler):
    """A slow pattern before the refusal opens the guard just like a hanging read."""
    started = time.monotonic()
    refusal(filler + "\n" + PUSH_MAIN)
    assert time.monotonic() - started < 5


def test_unterminated_heredoc_gives_no_workaround():
    assert GUARD not in refusal("cat <<'X'\n" + PUSH_MAIN)


def test_garbled_lookup_answer_is_ignored(monkeypatch):
    answer = subprocess.CompletedProcess("x", 0, stdout="kein JSON", stderr="")
    monkeypatch.setattr(git_guard.subprocess, "run", lambda *_a, **_k: answer)
    assert git_guard.known_solution("text", "cat <<'X'\n" + PUSH_MAIN + "\nX") == ""


@pytest.mark.parametrize("command", [
    "cat > n.txt <<'EOF'\nText\nEOF\n" + PUSH_MAIN,
    PUSH_MAIN + " <<< ''",
    "echo $((1<<3)); " + PUSH_MAIN,
    "bash <<'X'\n" + PUSH_MAIN + "\nX",
    "cat <<'X' | sh\n" + PUSH_MAIN + "\nX",
    "cat <<X\n$(" + PUSH_MAIN + ")\nX",
], ids=["after-heredoc", "herestring", "shift", "bash", "piped-to-sh", "substitution"])
def test_executed_push_gives_no_workaround(command):
    assert GUARD not in refusal(command)


# --- found by the reviews of T-0045 ---

def test_block_list_is_read(tmp_path):
    """Obsidian rewrites list properties in this form."""
    write_note(tmp_path, "Block", "\n  - \"very specific failure\"\n  - plain other failure")
    assert "Block" in hint(failed("very specific failure"), tmp_path)
    assert "Block" in hint(failed("plain other failure"), tmp_path)


def test_printing_part_of_a_note_stays_silent():
    body = "remote: access denied by the git proxy: a/b"
    assert hint(succeeded(body, "sed 1,14d knowledge/30-troubleshooting/Git*.md")) == ""


@pytest.mark.parametrize("path", [
    "tools/check_vault.py", ".claude/hooks/session_brief.py", ".claude/hooks/git_guard.py"])
def test_printing_the_source_stays_silent(path):
    with open(os.path.join(REPO_ROOT, path), encoding="utf-8") as handle:
        assert hint(succeeded(handle.read(), "cat <<X; cat " + path)) == ""
