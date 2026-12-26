# @contract
# provides:   find_context(root, task_id) -> [{title, path, reason}], strongest reason first;
#             raises LookupError when no such task exists;
#             common_files(root, task_id) -> {file: note count}, the files too common to list;
#             main() CLI: task_context.py T-XXXX - exit 0 found or none, 1 unknown, 2 usage
# depends-on: tools/check_vault.py#LINK and #note_names,
#             tools/check_traceability.py#wikilinks and #scalar,
#             knowledge/ (tasks, requirements, 20-knowledge, 30-troubleshooting, decisions)
# consumers:  .claude/skills/task-next/SKILL.md (step 5)
# invariants: read-only; at most LIMIT entries printed, the rest counted, never dropped
#             silently; an unreadable note raises - a gap must not look like "nothing known"
# updated:    2026-12-26

#!/usr/bin/env python3
"""List what the vault already knows about a task, and why each entry belongs.

Links, not topic tags: measured over 43 tasks, a shared tag matched a median of
18 of 28 notes, links matched 2. Decision: ADR-0014.

Run from the repository root: python3 tools/task_context.py T-0042
"""
from __future__ import annotations

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_traceability import scalar, wikilinks  # noqa: E402
from check_vault import LINK, note_names  # noqa: E402

LIMIT = 5
TASKS = os.path.join("knowledge", "10-pm", "tasks")
REQUIREMENTS = os.path.join("knowledge", "05-requirements")
SOURCES = (os.path.join("knowledge", "20-knowledge"),
           os.path.join("knowledge", "30-troubleshooting"),
           os.path.join("knowledge", "10-pm", "decisions"))
TASK_ID = re.compile(r"T-\d{4}")
FILE_NAME = re.compile(r"`((?:[\w.-]+/)*[\w-][\w.-]*\.[a-z]{2,5})`")


def read_folder(root, folder):
    """Repository-relative path -> text of every note in folder."""
    directory = os.path.join(root, folder)
    texts = {}
    for name in sorted(os.listdir(directory)) if os.path.isdir(directory) else []:
        if name.endswith(".md"):
            with open(os.path.join(directory, name), encoding="utf-8") as handle:
                texts[os.path.join(folder, name).replace(os.sep, "/")] = handle.read()
    return texts


def links(text):
    """Every wikilink target in the whole note, frontmatter included."""
    return {match.group(1).strip() for match in LINK.finditer(text)}


def task_text(root, task_id):
    """Text of the task file; LookupError when there is none."""
    for path, text in read_folder(root, TASKS).items():
        if os.path.basename(path).startswith(task_id + " "):
            return text
    raise LookupError("no task {0} in {1}".format(task_id, TASKS.replace(os.sep, "/")))


def requirement_links(root, names):
    """Everything the task's requirements link to."""
    texts = read_folder(root, REQUIREMENTS)
    return set().union(*(links(text) for path, text in texts.items()
                         if note_names(path, text) & names))


def same_file(one, other):
    """True when one path is the other, or its tail - a bare name fits any folder."""
    return ("/" + one).endswith("/" + other) or ("/" + other).endswith("/" + one)


def file_mentions(task, notes):
    """File the task names -> paths of the notes naming it too."""
    named = {path: FILE_NAME.findall(text) for path, text in notes.items()}
    return {name: {path for path, others in named.items()
                   if any(same_file(name, other) for other in others)}
            for name in set(FILE_NAME.findall(task))}


def shared_files(task, notes):
    """Notes naming a file the task names, unless too many do to mean anything."""
    return set().union(*(paths for paths in file_mentions(task, notes).values()
                         if len(paths) <= LIMIT))


def common_files(root, task_id):
    """File -> number of notes, for the files shared_files leaves out."""
    mentions = file_mentions(task_text(root, task_id), read_sources(root))
    return {name: len(paths) for name, paths in sorted(mentions.items()) if len(paths) > LIMIT}


def linked(notes, targets):
    """Notes reachable under any of the target names."""
    return {path for path, text in notes.items() if note_names(path, text) & targets}


def read_sources(root):
    """Every note and decision still valid: path -> text."""
    return {path: text for folder in SOURCES for path, text in read_folder(root, folder).items()
            if scalar(text, "status") != "deprecated"}


def find_context(root, task_id):
    """Notes and decisions belonging to the task, each under its strongest reason."""
    task = task_text(root, task_id)
    notes = read_sources(root)
    required = set(wikilinks(task, "implements"))
    ranked = (
        ("linked in the task", linked(notes, links(task))),
        ("linked in its requirement", linked(notes, requirement_links(root, required))),
        ("refers to its requirement",
         {path for path, text in notes.items() if links(text) & required}),
        ("names a file the task names", shared_files(task, notes)),
    )
    reasons = {}
    for reason, paths in ranked:
        for path in sorted(paths):
            reasons.setdefault(path, reason)
    return [{"title": scalar(notes[path], "title"), "path": path, "reason": reason}
            for path, reason in reasons.items()]


def report(task_id, entries):
    if not entries:
        print("No notes or decisions found for {0}.".format(task_id))
        return
    print("Already known about {0}:".format(task_id))
    for entry in entries[:LIMIT]:
        print("- {title} - {reason}\n  {path}".format(**entry))
    if len(entries) > LIMIT:
        print("... and {0} more with a weaker or equal reason.".format(len(entries) - LIMIT))


def main():
    if len(sys.argv) != 2 or not TASK_ID.fullmatch(sys.argv[1]):
        print("usage: task_context.py T-XXXX", file=sys.stderr)
        sys.exit(2)
    try:
        entries = find_context(os.getcwd(), sys.argv[1])
    except LookupError as error:
        print(error, file=sys.stderr)
        sys.exit(1)
    report(sys.argv[1], entries)
    for name, count in common_files(os.getcwd(), sys.argv[1]).items():
        print("Not listed: {0} is named in {1} notes, too many to mean anything here."
              .format(name, count))


if __name__ == "__main__":
    main()
