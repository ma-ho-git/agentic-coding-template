#!/usr/bin/env python3
"""Deny shell commands that could destroy work or history. Runs before Bash."""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import deny, fail_closed, parse_event, project_dir  # noqa: E402

DENIED = [
    (r"\bgit\s+push\b[^|;&]*\s(?:--force\b|-f\b)",
     "force-push rewrites published history"),
    (r"\bgit\s+push\b[^|;&]*\s--mirror\b",
     "mirror-push can delete remote branches"),
    (r"\bgit\s+push\b[^|;&]*\s+\S+\s+(?:HEAD:)?(?:main|master)\b",
     "direct push to the default branch"),
    (r"\bgit\s+reset\s+--hard\b",
     "discards uncommitted work irreversibly"),
    (r"\bgit\s+clean\b[^|;&]*-\w*[fx]",
     "deletes untracked and ignored files irreversibly"),
    (r"\bgit\s+filter-branch\b|\bgit\s+filter-repo\b",
     "rewrites history"),
    (r"\bgit\s+branch\s+(?:-D|--delete\s+--force)\b",
     "force-deletes a branch with unmerged work"),
    (r"\brm\s+-[a-zA-Z]*r[a-zA-Z]*f?\s+(?:/|~|\$HOME|\.\.)",
     "recursive delete outside the project"),
    (r"\bgit\s+checkout\s+--\s+\.$|\bgit\s+restore\s+\.$",
     "discards all uncommitted changes in the tree"),
    (r"\bgit\s+commit\b[^|;&]*\s(?:--no-verify|-n)\b",
     "skips the pre-commit checks; the guardrails run there"),
    (r"\bgit\b[^|;&]*\bcore\.hooksPath\b",
     "redirects git hooks away from the installed checks"),
]


REFUSED = "git_guard refused: "  # apart from the message, so this source never matches
LOOKUP_SECONDS = 3       # well below the hook timeout, past which the command would run
HEREDOC = re.compile(r"(?<!<)<<-?[ \t]*(['\"])(\w+)\1")
SHELL = re.compile(r"\b(?:ba|da|z|k|s)?sh\b|\beval\b")


def find_violation(command):
    for pattern, reason in DENIED:
        if re.search(pattern, command):
            return reason
    return None


def executed_part(command):
    """The command without quoted heredoc bodies, unless a shell reads them.

    Line by line instead of one pattern: backtracking over a long command would
    outlast the hook timeout, and then the refusal is never printed.
    """
    kept, end = [], None
    for line in command.split("\n"):
        if end is not None:
            end = None if line.strip() == end else end
            continue
        kept.append(line)
        opener = HEREDOC.search(line)
        if opener and SHELL.search(line):
            return command
        end = opener.group(2) if opener else None
    return "\n".join(kept) if end is None else command


def is_mention(command):
    """True when the forbidden text only sits in a heredoc body no shell reads.

    Anything else counts as use: the note explains how to split the text, which
    would be a bypass manual for a command that is really meant to run.
    """
    return find_violation(executed_part(command)) is None


def known_solution(message, command):
    """Matching troubleshooting note, empty when there is none.

    A refused command fires no PostToolUse event, so known_errors.py never sees it.
    Runs in a child process: a hanging read must not outlive the hook timeout,
    because then the refusal is never printed.
    """
    if not is_mention(command):
        return ""
    script = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_recall.py")
    try:
        answer = subprocess.run([sys.executable, script, project_dir()],
                                input=json.dumps([command, REFUSED + message]), capture_output=True,
                                text=True, timeout=LOOKUP_SECONDS, check=True)
        found = json.loads(answer.stdout)
    except Exception:  # comfort feature: whatever breaks here must not lift the refusal
        return ""
    if not found:
        return ""
    return "\n\nOnly if the text is merely mentioned, not run:\n" + "\n\n".join(found)


def main():
    event = parse_event()
    command = (event.get("tool_input") or {}).get("command") or ""
    reason = find_violation(command)
    if reason:
        message = "Blocked by .claude/rules/agent-conduct.md: {0}.".format(reason)
        deny("{0}\n"
             "Command: {1}\n"
             "If this really is needed, explain why and let the user run it.{2}"
             .format(message, command.strip()[:200], known_solution(message, command)))
    sys.exit(0)


if __name__ == "__main__":
    fail_closed(main)
