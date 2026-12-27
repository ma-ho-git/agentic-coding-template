"""A broken guardrail refuses instead of waving the call through (T-0049).

Three layers of failure: the hook cannot judge its input, the hook crashes, the
hook never runs. The first two are answered by the script on every version of
Claude Code, the third only by `onFailure` in settings.json (v2.1.295+).
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import time

import pytest
from hook_runner import HOOKS_DIR, REPO_ROOT

sys.path.insert(0, HOOKS_DIR)
import _common

BLOCKING = ("git_guard.py", "check_gate.py", "check_secret_files.py")
REFUSED = 2


def raw_run(name, payload, **variables):
    """Run a hook on raw bytes - the payload may be anything but valid."""
    env = dict(os.environ, CLAUDE_PROJECT_DIR=REPO_ROOT, **variables)
    return subprocess.run([sys.executable, os.path.join(HOOKS_DIR, name)], input=payload,
                          capture_output=True, env=env, timeout=15, check=False)


def before_tool_hooks():
    with open(os.path.join(REPO_ROOT, ".claude", "settings.json"), encoding="utf-8") as handle:
        groups = json.load(handle)["hooks"]["PreToolUse"]
    return [hook for group in groups for hook in group["hooks"]]


@pytest.mark.parametrize("name", BLOCKING)
def test_registration_blocks_on_failure(name):
    """Missing interpreter and timeout happen outside the script."""
    [hook] = [hook for hook in before_tool_hooks() if name in hook["command"]]
    assert hook["onFailure"] == "block"


def test_no_blocking_hook_is_forgotten():
    assert all(hook.get("onFailure") == "block" for hook in before_tool_hooks())


@pytest.mark.parametrize("name", BLOCKING)
@pytest.mark.parametrize("payload", [
    b"{kaputt", b"[]", b"null", b'{"tool_input": "x"}', b"\xff\xfe\x00",
    b'{"tool_input": {"command": 5, "file_path": 5}}',
    b"", b"{}", b'{"tool_input": null}', b'{"tool_input": {"cmd": "ls", "path": "a.md"}}',
], ids=["broken", "list", "null", "flat", "binary", "number",
        "empty", "no input", "null input", "renamed"])
def test_unreadable_payload_is_refused(name, payload):
    result = raw_run(name, payload)
    assert result.returncode == REFUSED
    assert b"[RIGID]" in result.stderr


@pytest.mark.parametrize("name", BLOCKING)
def test_harmless_call_still_passes(name):
    """Fail closed must not mean closed."""
    payload = {"tool_input": {"command": "ls", "file_path": "README.md"}}
    result = raw_run(name, json.dumps(payload).encode())
    assert (result.returncode, result.stdout) == (0, b"")


@pytest.mark.parametrize("name", BLOCKING)
def test_payload_is_utf8_whatever_the_locale(name):
    """The closing quote contains a byte Windows' default encoding cannot decode."""
    payload = {"tool_input": {"command": "echo \u201cHallo\u201d", "file_path": "Notiz \u201d.md"}}
    result = raw_run(name, json.dumps(payload, ensure_ascii=False).encode(),
                     PYTHONIOENCODING="cp1252", PYTHONUTF8="0")
    assert result.returncode == 0, result.stderr


def test_crash_is_refused_with_its_cause(capsys):
    def crash():
        raise RuntimeError("Ursache")

    with pytest.raises(SystemExit) as stop:
        _common.fail_closed(crash)
    assert stop.value.code == REFUSED
    assert "Ursache" in capsys.readouterr().err


def test_normal_exit_is_left_alone():
    with pytest.raises(SystemExit) as stop:
        _common.fail_closed(lambda: sys.exit(0))
    assert stop.value.code == 0


@pytest.mark.parametrize("name", ["check_secrets.py", "check_contract.py", "check_task.py"])
@pytest.mark.parametrize("payload", [b"{kaputt", b"\xff\xfe\x00"], ids=["broken", "binary"])
def test_check_after_write_fails_visibly(name, payload):
    """Too late to refuse, but a skipped rigid check must leave a trace."""
    result = raw_run(name, payload)
    assert result.returncode != 0
    assert result.stderr


@pytest.mark.parametrize("text", ["git push origin feature ", "git clean ", "git commit ",
                                  "rm -" + "r" * 30, "rm -r a ", "'a b' ", '"$(a) ', "`a ", "(a ",
                                  "cat <<'a'\n", "git commit -m 'a b' ", "git tag 'a b' ",
                                  "${a b} ", "${a b}'c d' ", "``'a b' ", "a\\ b "])
def test_long_harmless_command_is_judged_in_time(text):
    """Past the hook timeout even a harmless command would be refused."""
    command = "echo " + text * (300_000 // len(text))
    started = time.monotonic()
    result = raw_run("git_guard.py", json.dumps({"tool_input": {"command": command}}).encode())
    assert (result.returncode, result.stdout) == (0, b"")
    assert time.monotonic() - started < 5


def test_broken_rule_file_refuses(tmp_path):
    """The rules live in their own module: failing to load it is a crash like any other."""
    folder = tmp_path / "hooks"
    shutil.copytree(HOOKS_DIR, folder)
    (folder / "_commands.py").write_text("kaputt(", encoding="utf-8")
    result = subprocess.run([sys.executable, str(folder / "git_guard.py")], timeout=15, check=False,
                            input=b'{"tool_input": {"command": "ls"}}', capture_output=True)
    assert result.returncode == REFUSED


@pytest.mark.parametrize("command", [
    "cat " + "x " * 120_000 + "<<'a' " * 20_000 + "\n" + "a\n" * 20_000,
    "git commit " + "x " * 100_000 + '"' + "$(cat <<'a'\na\n)" * 6_000 + '"',
    "A=1 " * 70_000 + "git commit -m x",
    "git checkout " + "." * 60 + "page 12",
    "git checkout " + "../" * 60 + "src",
    "echo " + "${" * 150_000,
    "git " + "alias.a=" * 37_000 + "x",
], ids=["many-heredocs", "quoted-heredocs", "assignments", "dots", "parents", "expansions",
        "aliases"])
def test_long_harmless_shape_is_judged_in_time(command):
    """Work per heredoc must not grow with the command around it."""
    started = time.monotonic()
    result = raw_run("git_guard.py", json.dumps({"tool_input": {"command": command}}).encode())
    assert (result.returncode, result.stdout) == (0, b"")
    assert time.monotonic() - started < 5
