"""A broken guardrail refuses instead of waving the call through (T-0049).

Three layers of failure: the hook cannot judge its input, the hook crashes, the
hook never runs. The first two are answered by the script on every version of
Claude Code, the third only by `onFailure` in settings.json (v2.1.295+).
"""
from __future__ import annotations

import json
import os
import subprocess
import sys

import pytest

from hook_runner import HOOKS_DIR, REPO_ROOT

sys.path.insert(0, HOOKS_DIR)
import _common  # noqa: E402

BLOCKING = ("git_guard.py", "check_gate.py")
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
], ids=["broken", "list", "null", "flat", "binary", "number"])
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
