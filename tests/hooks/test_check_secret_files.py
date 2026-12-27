"""Files that hold secrets by their name are refused before the write (T-0054).

The content scan misses a password without a known pattern. The name gives it away.
"""
from __future__ import annotations

import json
import os

import pytest
from hook_runner import REPO_ROOT, run_hook

SECRET_NAMES = [
    ".env", ".env.local", ".env.production", "id_rsa", "id_ed25519", "id_ecdsa",
    "server.pem", "server.key", "cert.p12", "cert.pfx", "store.jks", "app.keystore",
    "credentials.json", ".netrc", ".pypirc",
]
HARMLESS_NAMES = [
    ".env.example", ".env.sample", ".env.template", ".ENV.Example", "id_rsa.pub",
    "environment.py", "env", ".envrc.md", "keys.py", "monkey", "credentials.py",
    "docs/pem.md", ".env/lib/site.py", "my.env.md",
]


def verdict(path, project_dir):
    """Refusal text for a write to this path, empty when it may pass."""
    event = {"tool_input": {"file_path": path, "content": "x"}}
    code, out, err = run_hook("check_secret_files.py", event, project_dir=project_dir)
    assert code == 0, err
    return json.loads(out)["hookSpecificOutput"]["permissionDecisionReason"] if out else ""


def write_config(root, text):
    folder = root / ".claude" / "hooks"
    folder.mkdir(parents=True)
    (folder / "config.json").write_text(text, encoding="utf-8")


def except_files(root, exceptions):
    write_config(root, json.dumps({"secret_file_exceptions": exceptions}))


@pytest.mark.parametrize("name", SECRET_NAMES)
def test_refuses_secret_file(name, tmp_path):
    # Windows drops a trailing dot or blank when it creates the file
    for path in (name, "deploy/prod/" + name, name.upper(), str(tmp_path / name),
                 name + ".", name + " "):
        assert "[RIGID]" in verdict(path, tmp_path), path


@pytest.mark.parametrize("name", HARMLESS_NAMES)
def test_allows_harmless_file(name, tmp_path):
    assert verdict(name, tmp_path) == ""


def test_refuses_outside_the_project(tmp_path):
    assert verdict("/somewhere/else/.netrc", tmp_path)


def test_refuses_detour_in_the_path(tmp_path):
    assert verdict("docs/../.env", tmp_path)


def test_refuses_link_to_a_secret_file(tmp_path):
    """Writing through the link changes the file behind it."""
    os.symlink(tmp_path / ".env", tmp_path / "notes.txt")
    assert verdict("notes.txt", tmp_path)


def test_message_names_the_way_forward(tmp_path):
    text = verdict("app/.env", tmp_path)
    assert "app/.env" in text
    assert ".env.example" in text
    assert "user creates" in text
    assert "secret_file_exceptions" in text


def test_exception_with_reason_opens_only_its_path(tmp_path):
    except_files(tmp_path, {"tests/data/*.pem": "public test certificates"})
    assert verdict("tests/data/ca.pem", tmp_path) == ""
    assert verdict("ca.pem", tmp_path)
    assert verdict("tests/data/server.key", tmp_path)


@pytest.mark.parametrize("reason", ["", "   ", None, True, ["x"]])
def test_exception_without_reason_does_not_count(reason, tmp_path):
    except_files(tmp_path, {"ca.pem": reason})
    assert verdict("ca.pem", tmp_path)


def test_exception_never_reaches_outside_the_project(tmp_path):
    except_files(tmp_path, {"**": "everything", "**/*.pem": "certificates"})
    assert verdict("/somewhere/else/ca.pem", tmp_path)


def test_exception_for_a_link_does_not_cover_its_target(tmp_path):
    except_files(tmp_path, {"link.pem": "public certificate"})
    os.symlink(tmp_path / ".env", tmp_path / "link.pem")
    assert verdict("link.pem", tmp_path)


@pytest.mark.parametrize("text", [
    "{kaputt", "[]", '{"secret_file_exceptions": ["ca.pem"]}', '{"secret_file_exceptions": null}',
])
def test_unusable_config_opens_nothing_and_locks_nothing(text, tmp_path):
    """A broken config must stay repairable, so harmless files still pass."""
    write_config(tmp_path, text)
    assert verdict("ca.pem", tmp_path)
    assert verdict(".claude/hooks/config.json", tmp_path) == ""


def test_exception_does_not_follow_a_linked_folder_outside(tmp_path):
    root = tmp_path / "project"
    except_files(root, {"certs/**": "public test certificates"})
    (tmp_path / "elsewhere").mkdir()
    os.symlink(tmp_path / "elsewhere", root / "certs")
    assert verdict("certs/server.key", root)


def test_exception_holds_when_the_project_is_reached_through_a_link(tmp_path):
    root = tmp_path / "project"
    except_files(root, {"ca.pem": "public test certificate"})
    os.symlink(root, tmp_path / "link")
    assert verdict(str(tmp_path / "link" / "ca.pem"), tmp_path / "link") == ""


def test_template_ships_without_exceptions():
    """Only the template itself: a project made from it may add its own."""
    with open(os.path.join(REPO_ROOT, ".claude", "hooks", "config.json"), encoding="utf-8") as file:
        config = json.load(file)
    if config["handover_done"]:
        pytest.skip("not the template any more")
    assert config["secret_file_exceptions"] == {}


@pytest.mark.parametrize("name", ["guardrails.md", "security.md"])
def test_rules_name_the_refusal(name):
    with open(os.path.join(REPO_ROOT, ".claude", "rules", name), encoding="utf-8") as file:
        text = file.read()
    assert "`.env`" in text
    assert "check_secret_files.py" in text or "secret_file_exceptions" in text
