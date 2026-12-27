#!/usr/bin/env python3
"""Refuse files that hold secrets by their name. Runs before Write/Edit.

check_secrets.py reads the content and misses a password without a known pattern.
Here the name decides. tools/check_all.py asks the same question at commit and in CI.
"""
from __future__ import annotations

import os
import sys
from fnmatch import fnmatchcase

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import (
    deny,
    fail_closed,
    load_config,
    matches_any,
    parse_event,
    project_dir,
    relative,
    required_input,
    target_path,
)

SECRET_NAMES = (
    ".env", ".env.*", "id_rsa", "id_ed25519", "id_ecdsa",
    "*.pem", "*.key", "*.p12", "*.pfx", "*.jks", "*.keystore",
    "credentials.json", ".netrc", ".pypirc",
)
TEMPLATE_NAMES = (".env.example", ".env.sample", ".env.template")
WAY_FORWARD = (
    "The agent neither creates nor edits such a file, and nobody commits it: what is in\n"
    "the git history stays there (.claude/rules/security.md).\n\n"
    "Instead:\n"
    "  1. keep the variable names, without values, in .env.example\n"
    "  2. the user creates the real file on their machine, outside of git\n\n"
    "Already pushed? Then others may have it: replace the secret, deleting is not enough.\n"
    "If it holds no secret, like a public test certificate, the user can allow it:\n"
    'secret_file_exceptions in .claude/hooks/config.json, "path": "reason".'
)


def has_secret_name(path):
    """Judged by the last part; Windows drops trailing dots and blanks when writing."""
    name = os.path.basename(os.path.normpath(path)).lower().rstrip(". ")
    is_secret = any(fnmatchcase(name, pattern) for pattern in SECRET_NAMES)
    return is_secret and name not in TEMPLATE_NAMES


def excepted_globs():
    """Paths the user allowed. An entry without a reason does not count."""
    config = load_config()
    entries = config.get("secret_file_exceptions") if isinstance(config, dict) else None
    if not isinstance(entries, dict):
        return []
    return [glob for glob, reason in entries.items()
            if isinstance(reason, str) and reason.strip()]


def is_refused(rel_path):
    """True for a secret file by name; exceptions only reach inside the project."""
    if not has_secret_name(rel_path):
        return False
    posix = os.path.normpath(rel_path).replace(os.sep, "/")
    is_outside = posix.startswith("../") or os.path.isabs(posix)
    return is_outside or not matches_any(posix, excepted_globs())


def real_path(path):
    """Relative path of the file a write really changes, links in it resolved."""
    try:
        return os.path.relpath(os.path.realpath(path), os.path.realpath(project_dir()))
    except ValueError:      # another drive on Windows: no relative path, and outside anyway
        return os.path.realpath(path)


def main():
    event = parse_event()
    required_input(event, "file_path")
    path = target_path(event)
    touched = (relative(path), real_path(path)) if path else ()
    refused = list(filter(is_refused, touched))
    if refused:
        deny("SECRET FILE: {0} holds secrets, judging by its name.\n\n{1}"
             .format(refused[0].replace(os.sep, "/"), WAY_FORWARD))


if __name__ == "__main__":
    fail_closed(main)
