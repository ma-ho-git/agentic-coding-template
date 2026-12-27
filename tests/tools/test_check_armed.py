"""Proving the guardrails fire instead of assuming it (T-0037).

A silent hook looks like a passing one, and the checks after a write fail open.
check_armed fires every hook with a canary and expects the refusal - "armed"
becomes a checked state, not an assumption.
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.normpath(
    os.path.join(os.path.dirname(__file__), "..", "..", "tools")
))

import check_armed
import install_hooks


def test_every_canary_confirms_armed(tmp_path):
    results = check_armed.hook_canaries(str(tmp_path))
    assert results, "no canaries ran"
    for name, armed in results:
        assert armed, name + " did not refuse its canary"


def test_precommit_detected_when_ours(tmp_path):
    hook = tmp_path / "pre-commit"
    hook.write_text("#!/bin/sh\n" + install_hooks.MARKER + "\n")
    assert check_armed.precommit_installed(str(tmp_path))


def test_precommit_missing_is_reported(tmp_path):
    assert not check_armed.precommit_installed(str(tmp_path))


def test_foreign_precommit_not_counted(tmp_path):
    (tmp_path / "pre-commit").write_text("#!/bin/sh\necho other\n")
    assert not check_armed.precommit_installed(str(tmp_path))


def test_known_errors_has_a_canary(tmp_path):
    assert "known_errors.py" in dict(check_armed.hook_canaries(str(tmp_path)))


def test_registered_command_is_what_gets_proven(tmp_path, monkeypatch):
    """A script that works is worth nothing when its registration cannot start it."""
    monkeypatch.setattr(check_armed, "registered_command", lambda name: "python3-fehlt " + name)
    assert not any(armed for _, armed in check_armed.hook_canaries(str(tmp_path)))


def test_unregistered_hook_is_not_armed(tmp_path, monkeypatch):
    monkeypatch.setattr(check_armed, "registered_command", lambda name: "")
    assert not check_armed.guard_armed(str(tmp_path))


def test_hanging_hook_counts_as_failed(tmp_path, monkeypatch):
    monkeypatch.setattr(check_armed, "registered_command", lambda name: "exec sleep 30")
    monkeypatch.setattr(check_armed, "HOOK_SECONDS", 0.2)
    assert not check_armed.guard_armed(str(tmp_path))


def test_guard_must_know_the_bundled_switch(tmp_path, monkeypatch):
    """One refused spelling proves little: the short form once walked past the guard."""
    monkeypatch.setattr(check_armed, "BUNDLED_SKIP", "git status")
    assert not check_armed.guard_armed(str(tmp_path))


def test_secret_files_have_a_canary(tmp_path):
    assert "check_secret_files.py" in dict(check_armed.hook_canaries(str(tmp_path)))


def test_refusing_every_file_does_not_count_as_armed(tmp_path, monkeypatch):
    """The template next to the secret file must stay writable."""
    monkeypatch.setattr(check_armed, "PASSED_NAME", ".env")
    assert not check_armed.secret_files_armed(str(tmp_path))
