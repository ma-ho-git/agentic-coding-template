#!/usr/bin/env python3
"""Hand the agent the matching troubleshooting note when a command fails.

Runs on both Bash events: a failure fires PostToolUseFailure, but a failure
behind a pipe exits 0 and fires PostToolUse. Refused commands fire neither;
git_guard.py carries the hint itself.
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import inform, project_dir, read_event  # noqa: E402
from _recall import NOTES, find_solutions  # noqa: E402

HEADLINE = "This error is already known. Read the note before trying something else.\n"


def output_text(event):
    """Everything the command printed, whichever event reported it."""
    response = event.get("tool_response")
    if isinstance(response, dict):
        response = "\n".join(str(response.get(key) or "") for key in ("stdout", "stderr"))
    return "\n".join(part for part in (event.get("error"), response) if isinstance(part, str))


def is_reading(event, command):
    """True when a successful command only looked at the notes."""
    return event.get("hook_event_name") == "PostToolUse" and os.path.basename(NOTES) in command


def main():
    event = read_event()
    command = (event.get("tool_input") or {}).get("command") or ""
    if is_reading(event, command):
        sys.exit(0)
    found = find_solutions(project_dir(), command, output_text(event))
    if found:
        inform(event.get("hook_event_name") or "PostToolUse", HEADLINE + "\n\n".join(found))
    sys.exit(0)


if __name__ == "__main__":
    main()
