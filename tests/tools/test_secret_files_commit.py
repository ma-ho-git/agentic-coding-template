"""Commit and CI refuse files that hold secrets by name, whoever wrote them (T-0054)."""
from __future__ import annotations

import os
import subprocess
import sys

import pytest

REPO_ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", ".."))
CHECK_ALL = os.path.join(REPO_ROOT, "tools", "check_all.py")
UNKNOWN_PATTERN = "DB_LOGIN=hunter2-hunter2\n"


def git(root, *arguments):
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", *arguments],
                   cwd=root, check=True, capture_output=True)


def check(root, *arguments):
    """Exit code and whole output of check_all inside the given repository."""
    environment = {key: value for key, value in os.environ.items() if key != "CLAUDE_PROJECT_DIR"}
    result = subprocess.run([sys.executable, CHECK_ALL, *arguments], cwd=root, env=environment,
                            capture_output=True, text=True, timeout=60, check=False)
    return result.returncode, result.stdout + result.stderr


@pytest.fixture
def repo(tmp_path):
    git(tmp_path, "init", "-q")
    (tmp_path / "README.md").write_text("x\n")
    git(tmp_path, "add", "-A")
    git(tmp_path, "commit", "-qm", "start")
    return tmp_path


def refuses(root, *arguments):
    return "SECRET FILE" in check(root, *arguments)[1]


def test_staged_secret_file_is_refused(repo):
    (repo / "app").mkdir()
    (repo / "app" / ".env").write_text(UNKNOWN_PATTERN)
    git(repo, "add", "-A")
    code, output = check(repo, "--staged")
    assert code == 1
    assert "app/.env" in output
    assert ".env.example" in output


def test_template_file_passes(repo):
    (repo / ".env.example").write_text("DB_LOGIN=\n")
    git(repo, "add", "-A")
    assert not refuses(repo, "--staged")


def test_staged_file_already_gone_from_disk_is_refused(repo):
    """The commit takes the staged version, not the one on disk."""
    (repo / ".env").write_text(UNKNOWN_PATTERN)
    git(repo, "add", "-A")
    (repo / ".env").unlink()
    assert refuses(repo, "--staged")


def test_rename_to_a_secret_name_is_refused(repo):
    git(repo, "mv", "README.md", "server.key")
    assert refuses(repo, "--staged")


def test_deleting_stays_possible(repo):
    (repo / ".env").write_text(UNKNOWN_PATTERN)
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "leak")
    git(repo, "rm", "-q", ".env")
    assert not refuses(repo, "--staged")


@pytest.mark.parametrize("arguments", [("--range", "HEAD~1..HEAD"), ("--all",)])
def test_ci_modes_refuse_it(repo, arguments):
    (repo / "id_rsa").write_text(UNKNOWN_PATTERN)
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "leak")
    assert refuses(repo, *arguments)


def test_content_of_a_refused_file_is_never_printed(repo):
    """CI logs of a public repository are public."""
    line = "AKIA" + "QZMJ3K7WPBXR2LDV"
    (repo / ".env").write_text(line + "\n")
    git(repo, "add", "-A")
    assert line not in check(repo, "--staged")[1]


def test_exception_with_reason_holds_at_commit_too(repo):
    (repo / ".claude" / "hooks").mkdir(parents=True)
    (repo / ".claude" / "hooks" / "config.json").write_text(
        '{"secret_file_exceptions": {"ca.pem": "public test certificate"}}')
    (repo / "ca.pem").write_text("x\n")
    git(repo, "add", "-A")
    assert not refuses(repo, "--staged")
