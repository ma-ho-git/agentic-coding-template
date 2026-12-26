"""Find the troubleshooting notes that match an error text.

Exact text, no index and no similarity score: every note names the strings it is
recognised by (frontmatter `error_text`). Decision: ADR-0014.
"""
from __future__ import annotations

import json
import os
import re

NOTES = os.path.join("knowledge", "30-troubleshooting")
MIN_LENGTH = 10          # shorter strings match half of all output
MAX_NOTES = 2
MAX_SOLUTION = 700
MAX_OUTPUT = 200_000     # tail only: the error sits at the end
WILDCARD = "*"           # "<<*failed": "<<" in the command or output, later "failed"


def frontmatter(text):
    """The frontmatter block, empty when absent."""
    match = re.match(r"---\n(.*?)\n---", text, re.S)
    return match.group(1) if match else ""


def error_texts(text):
    """Strings this note is recognised by; None when the field is missing or broken."""
    match = re.search(r"^error_text:\s*(.*)$", frontmatter(text), re.M)
    if not match:
        return None
    try:
        entries = json.loads(match.group(1))
    except json.JSONDecodeError:
        return None
    usable = isinstance(entries, list) and all(
        isinstance(entry, str) and len(entry.split(WILDCARD)[-1]) >= MIN_LENGTH
        for entry in entries)
    return entries if usable else None


def matches(entry, command, output):
    """True when the parts of entry occur in order, the last one in the output.

    Earlier parts may sit in the command: the same message can mean different
    things depending on what was run. The last part may not - searching for a
    message is not suffering it.
    """
    *conditions, message = entry.split(WILDCARD)
    text = command + "\n" + output
    position = 0
    for part in conditions:
        found = text.find(part, position)
        if found < 0:
            return False
        position = found + len(part)
    return text.find(message, max(position, len(command) + 1)) >= 0


def read_notes(root):
    """(file name, text) of every readable troubleshooting note."""
    folder = os.path.join(root, NOTES)
    notes = []
    for name in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
        if not name.endswith(".md"):
            continue
        try:
            with open(os.path.join(folder, name), encoding="utf-8", errors="replace") as handle:
                notes.append((name, handle.read()))
        except OSError:
            continue  # one unreadable note must not hide the others
    return notes


def solution(text):
    """The note's solution section, cut to a readable length."""
    match = re.search(r"^## Lösung\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    found = match.group(1).strip() if match else ""
    return found if len(found) <= MAX_SOLUTION else found[:MAX_SOLUTION] + " [...]"


def describe(name, text):
    """One note as the agent sees it: title, path, solution."""
    path = NOTES.replace(os.sep, "/") + "/" + name
    return "Note: {0} ({1})\n{2}".format(name[:-len(".md")], path, solution(text))


def is_quoted(name, output):
    """True when the output shows the note itself - reading is not failing."""
    return "error_text:" in output or name[:-len(".md")] in output


def find_solutions(root, command, output):
    """Up to MAX_NOTES descriptions of notes that recognise this failure."""
    output = output[-MAX_OUTPUT:]
    found = []
    for name, text in read_notes(root):
        if re.search(r"^status:\s*deprecated", frontmatter(text), re.M):
            continue
        hit = any(matches(entry, command, output) for entry in error_texts(text) or [])
        if hit and not is_quoted(name, output):
            found.append(describe(name, text))
    return found[:MAX_NOTES]
