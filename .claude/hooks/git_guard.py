#!/usr/bin/env python3
"""Deny shell commands that could destroy work or history. Runs before Bash."""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import deny, fail_closed, parse_event, project_dir, required_input

# Second net below _commands.py, which reads a command like the shell does: these look at
# the raw text and also catch what sits in other languages or in quoting it misreads.
# An option counts only inside the same shell command as its opening.
SEPARATOR = re.compile(r"[|;&]")
DENIED_OPTIONS = [
    (r"\bgit\s+push\b", r"\s(?:--force\b|-f\b)",
     "force-push rewrites published history"),
    (r"\bgit\s+push\b", r"\s--mirror\b",
     "mirror-push can delete remote branches"),
    (r"\bgit\s+push\b", r"\s\S+\s+(?:HEAD:)?(?:main|master)(?![\w/-])",
     "direct push to the default branch"),
    (r"\bgit\s+clean\b", r"-\w*[fx]",
     "deletes untracked and ignored files irreversibly"),
    (r"\bgit\s+commit\b", r"\s(?:--no-verify|-n)\b",
     "skips the pre-commit checks; the guardrails run there"),
    (r"\bgit\b", r"\bcore\.hooksPath\b",
     "redirects git hooks away from the installed checks"),
]
DENIED = [
    (r"\bgit\s+reset\s+--hard\b",
     "discards uncommitted work irreversibly"),
    (r"\bgit\s+filter-branch\b|\bgit\s+filter-repo\b",
     "rewrites history"),
    (r"\bgit\s+branch\s+(?:-D|--delete\s+--force)\b",
     "force-deletes a branch with unmerged work"),
    (r"\brm\s+-[a-zA-Z]*r[a-zA-Z]*f?\s+(?:/|~|\$HOME|\.\.)",
     "recursive delete outside the project"),
    (r"\bgit\s+checkout\s+--\s+\.$|\bgit\s+restore\s+\.$",
     "discards all uncommitted changes in the tree"),
]


REFUSED = "git_guard refused: "  # apart from the message, so this source never matches
LOOKUP_SECONDS = 3       # well below the hook timeout, past which the command would run
HEREDOC = re.compile(r"(?<!<)<<-?[ \t]*(['\"])(\w+)\1")
SHELL = re.compile(r"\b(?:ba|da|z|k|s)?sh\b|\beval\b")


def has_option(command, opening, option):
    """True when the option follows the opening with no separator in between.

    Two linear searches instead of one pattern: joined, every opening scans to the
    end, and a long harmless command outlasts the hook timeout and is refused.
    """
    option, found, barrier = re.compile(option), None, -1
    for start in re.finditer(opening, command):
        if start.end() <= barrier:
            continue
        if found is None or found.start() < start.end():
            found = option.search(command, start.end())
        if not found:
            return False
        between = SEPARATOR.search(command, start.end(), found.start())
        if not between:
            return True
        barrier = between.start()
    return False


def match_pattern(command):
    for opening, option, reason in DENIED_OPTIONS:
        if has_option(command, opening, option):
            return reason
    for pattern, reason in DENIED:
        if re.search(pattern, command):
            return reason
    return None


def find_violation(command):
    """Reason to refuse the command, None when nothing speaks against it.

    Loaded here, inside fail_closed: a broken rule file must refuse, not end early.
    """
    from _commands import judge_command
    reason, unstored = judge_command(command)
    return reason or match_pattern(unstored)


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
    except Exception:  # noqa: BLE001 - comfort feature, its failure must not lift the refusal
        return ""
    if not found:
        return ""
    return "\n\nOnly if the text is merely mentioned, not run:\n" + "\n\n".join(found)


def main():
    event = parse_event()
    command = required_input(event, "command")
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
