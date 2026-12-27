"""Shared helpers for the repository hooks.

Hooks are tooling, not project source: they are exempt from the contract rule.
"""
from __future__ import annotations

import json
import os
import re
import sys

CODE_EXTENSIONS = {
    ".py", ".pyi", ".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs",
    ".go", ".rs", ".java", ".kt", ".rb", ".php", ".cs", ".swift",
    ".c", ".h", ".cpp", ".hpp", ".scala", ".ex", ".exs", ".sh",
}


def parse_event():
    """The hook payload from stdin, empty when absent; ValueError when malformed.

    Bytes, not text: the payload is UTF-8 whatever the locale says.
    """
    return json.loads(sys.stdin.buffer.read() or b"{}")


def read_event():
    """Like parse_event, but a malformed payload counts as empty - for hooks that only advise."""
    try:
        return parse_event()
    except ValueError:
        return {}


def required_input(event, field):
    """The tool input a PreToolUse hook has to judge; ValueError when it is missing.

    Without it there is nothing to check, and "nothing found" would read as approval.
    """
    value = (event.get("tool_input") or {}).get(field)
    if value is None:
        raise ValueError("the payload has no tool_input.{0}".format(field))
    return value


def project_dir():
    return os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()


def load_config():
    path = os.path.join(project_dir(), ".claude", "hooks", "config.json")
    try:
        with open(path, encoding="utf-8") as handle:
            return json.load(handle)
    except (OSError, json.JSONDecodeError):
        return {}


def target_path(event):
    """Absolute path of the file the tool touched, or None."""
    raw = (event.get("tool_input") or {}).get("file_path")
    if not raw:
        return None
    return raw if os.path.isabs(raw) else os.path.join(project_dir(), raw)


def relative(path):
    try:
        return os.path.relpath(path, project_dir())
    except ValueError:
        return path


# longest first: '**/' must win over '**', which must win over '*'
GLOB_TOKENS = (
    ("**/", "(?:[^/]+/)*"),   # zero or more whole segments, so '**/a' also matches 'a'
    ("**", ".*"),
    ("*", "[^/]*"),
    ("?", "[^/]"),
)


def next_token(pattern, index):
    """Wildcard at index with its regex, else the literal char there."""
    for token, regex in GLOB_TOKENS:
        if pattern.startswith(token, index):
            return token, regex
    return pattern[index], re.escape(pattern[index])


def glob_regex(pattern):
    """Glob -> regex source. '/' is a real boundary, unlike fnmatch."""
    parts = []
    index = 0
    while index < len(pattern):
        token, regex = next_token(pattern, index)
        parts.append(regex)
        index += len(token)
    return "".join(parts)


def matches_any(rel_path, globs):
    """True when rel_path matches a glob. Paths outside the root never match."""
    posix = rel_path.replace(os.sep, "/")
    return any(re.match(glob_regex(pattern) + r"\Z", posix) for pattern in globs)


def is_code(path):
    return os.path.splitext(path)[1].lower() in CODE_EXTENSIONS


# Guardrail classes, see .claude/rules/guardrails.md. The label travels with the
# message: a reader who cannot tell a wall from a hint treats both as noise.
RIGID = "[RIGID]"
FLEXIBLE = "[FLEXIBLE]"
FLEXIBLE_NOTE = ("\nFlexible guardrail: you may exceed it when the case warrants, "
                 "but write the justification into the code.")


def block(message):
    """Reject with exit code 2: PostToolUse reports it, PreToolUse stops the call."""
    print("{0} {1}".format(RIGID, message), file=sys.stderr)
    sys.exit(2)


def deny(message):
    """Refuse a tool call before it runs. Rigid guardrail, PreToolUse."""
    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": "{0} {1}".format(RIGID, message),
        }
    }))
    sys.exit(0)


def fail_closed(main):
    """Run a PreToolUse hook; whatever breaks in it refuses the call.

    Works on every version of Claude Code and names the cause. A hook that never
    starts or never ends is beyond its own reach: `onFailure` in settings.json.
    """
    try:
        main()
    except Exception as error:  # noqa: BLE001 - any crash means the call was not judged
        block("This guardrail crashed, so the call was not checked and is refused.\n"
              "Cause: {0}: {1}\n"
              "Tell the user; repairing or disabling a hook is their decision."
              .format(type(error).__name__, error))


def advise(message):
    """Let the action stand but put the finding into the agent's context."""
    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "PostToolUse",
            "additionalContext": "{0} {1}{2}".format(FLEXIBLE, message, FLEXIBLE_NOTE),
        }
    }))
    sys.exit(0)


def inform(event_name, message):
    """Offer knowledge, not a finding: nothing was exceeded, nothing needs justifying."""
    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": event_name,
            "additionalContext": "{0} {1}".format(FLEXIBLE, message),
        }
    }))
    sys.exit(0)
