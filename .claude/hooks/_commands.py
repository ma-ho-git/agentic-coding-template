"""Which shell commands destroy work or history, whatever way they are spelled.

Strategy: one judge per git subcommand, each returning a reason or None. A word with
blanks may be a script for another program, so it is judged like a command of its own.
Commit messages are the exception: git only stores them.
"""
from __future__ import annotations

import os
import re
from fnmatch import fnmatchcase
from itertools import dropwhile, islice

from _shell import SUBSTITUTED, Scanner

MAX_HEREDOC_DEPTH = 3       # deeper ones are read inline, so the work stays bounded
MAX_PROGRAMS = 5            # `sudo -u git git push`: the first match may be an argument
MIN_ABBREVIATION = 3        # git accepts unique prefixes of long options: --h
DEFAULT_BRANCHES = ("main", "master")
HOOKS_KEY = "core.hookspath"
GLOBAL_VALUES = ("-C", "-c", "--git-dir", "--work-tree", "--namespace", "--config-env",
                 "--attr-source")
MESSAGE_COMMANDS = ("commit", "tag", "merge", "notes", "stash")
MESSAGE_FLAG = re.compile(r"-[aeqsv]*m|--message")
ATTACHED_MESSAGE = re.compile(r"-[aeqsv]*m|--message=")
# per subcommand: short and long options followed by a value of their own
VALUE_OPTIONS = {
    "commit": ("mFcCt", ("--message", "--file", "--author", "--date", "--template",
                         "--fixup", "--squash", "--trailer", "--reuse-message")),
    "push": ("o", ("--push-option", "--receive-pack", "--exec", "--recurse-submodules")),
    "checkout": ("bB", ("--orphan", "--conflict")),
    "switch": ("cC", ("--create", "--force-create", "--orphan", "--conflict")),
    "restore": ("s", ("--source", "--conflict")),
    "clean": ("e", ("--exclude",)),
}
ATTACHED_VALUES = {"commit": "uS"}      # value only directly behind: -uno

ASSIGNMENT = re.compile(r"\w+\+?=")
WHOLE_TREE = re.compile(r"(?:\.|:/|:\(top\)|\$PWD|\$\{PWD\})?/*(?:\.\.?/*)*\**")
ALIAS = re.compile(r"alias\.[^=\s]+(?:=(.+))?", re.I | re.S)
STORED_TEXT = "-mtext"      # stands in for a message; carries its value, swallows no neighbour

FORCE_PUSH = "force-push rewrites published history"
DEFAULT_PUSH = "direct push to the default branch"
DISCARDS_ALL = "discards all uncommitted changes in the tree"


class Options:
    """Arguments of one command, sorted into switches and the rest."""

    def __init__(self, name, arguments):
        self.shorts = set()
        self.longs = []
        self.plain = []
        self.value_shorts, self.value_longs = VALUE_OPTIONS.get(name, ("", ()))
        self.attached = ATTACHED_VALUES.get(name, "")
        remaining = iter(arguments)
        for argument in remaining:
            self.add_argument(argument, remaining)

    def add_argument(self, argument, remaining):
        if argument == "--":
            self.plain.extend(remaining)
        elif argument.startswith("--"):
            self.add_long(argument, remaining)
        elif argument.startswith("-") and argument != "-":
            self.add_cluster(argument[1:], remaining)
        else:
            self.plain.append(argument)

    def add_long(self, argument, remaining):
        self.longs.append(argument.partition("=")[0])
        if argument in self.value_longs:
            next(remaining, None)

    def add_cluster(self, letters, remaining):
        """Bundled switches: -anm is -a -n -m, and what follows m is the message."""
        for index, letter in enumerate(letters):
            self.shorts.add(letter)
            if letter in self.value_shorts and index == len(letters) - 1:
                next(remaining, None)
            if letter in self.value_shorts + self.attached:
                return

    def has(self, letters, *names):
        """True for any of the letters or a long option, also shortened."""
        return bool(self.shorts & set(letters)) or any(
            name.startswith(given) and len(given) >= MIN_ABBREVIATION
            for given in self.longs for name in names)


def names_whole_tree(paths):
    return any(path and WHOLE_TREE.fullmatch(path) for path in paths)


def judge_refspec(refspec):
    source, colon, target = refspec.rpartition(":")
    if refspec.startswith("+"):
        return FORCE_PUSH
    if colon and target and not source:
        return "deletes a remote branch"
    branch = re.sub(r"^(?:refs/)?heads/", "", target)
    is_default = any(fnmatchcase(name, branch) for name in DEFAULT_BRANCHES)
    return DEFAULT_PUSH if is_default or refspec == ":" else None


def judge_push(options):
    if options.has("f", "--force") or any(name.startswith("--force") for name in options.longs):
        return FORCE_PUSH
    if options.has("", "--mirror"):
        return "mirror-push can delete remote branches"
    if options.has("d", "--delete"):
        return "deletes a remote branch"
    if options.has("", "--all", "--branches"):
        return DEFAULT_PUSH
    refspecs = options.plain if "--repo" in options.longs else options.plain[1:]
    return next(filter(None, map(judge_refspec, refspecs)), None)


def judge_commit(options):
    if options.has("n", "--no-verify"):
        return "skips the pre-commit checks; the guardrails run there"
    return None


def judge_reset(options):
    return "discards uncommitted work irreversibly" if options.has("", "--hard") else None


def judge_clean(options):
    if options.has("fxX", "--force"):
        return "deletes untracked and ignored files irreversibly"
    return None


def judge_branch(options):
    if options.has("D") or (options.has("d", "--delete") and options.has("f", "--force")):
        return "force-deletes a branch with unmerged work"
    return None


def judge_checkout(options):
    if options.has("f", "--force", "--discard-changes") or names_whole_tree(options.plain):
        return DISCARDS_ALL
    return None


def judge_restore(options):
    """--staged alone only empties the index, the files stay as they are."""
    is_index_only = options.has("S", "--staged") and not options.has("W", "--worktree")
    return DISCARDS_ALL if names_whole_tree(options.plain) and not is_index_only else None


def judge_stash(options):
    return "deletes every stash irreversibly" if options.plain[:1] == ["clear"] else None


def judge_rewrite(_options):
    return "rewrites history"


JUDGES = {
    "push": judge_push, "commit": judge_commit, "reset": judge_reset, "clean": judge_clean,
    "branch": judge_branch, "checkout": judge_checkout, "switch": judge_checkout,
    "restore": judge_restore, "stash": judge_stash,
    "filter-branch": judge_rewrite, "filter-repo": judge_rewrite,
}


def program_calls(texts, name):
    """Arguments behind each place that may start the program, e.g. after sudo or xargs."""
    pattern = re.compile(r"(?:.*[^\w.-])?" + name + r"(?:\.exe)?", re.S)
    places = (index for index, text in enumerate(texts) if pattern.fullmatch(text))
    return [texts[index + 1:] for index in islice(places, MAX_PROGRAMS)]


def split_subcommand(arguments):
    """Subcommand and an iterator over its arguments, past the global options: git -C dir push."""
    remaining = iter(arguments)
    for argument in remaining:
        if argument in GLOBAL_VALUES:
            next(remaining, None)
        elif not argument.startswith("-"):
            return argument, remaining
    return "", remaining


def judge_delete(arguments):
    """Rm is recursive and leaves the project, or takes the repository itself."""
    options = Options("rm", arguments)
    if not options.has("rR", "--recursive"):
        return None
    for path in options.plain:
        clean = os.path.normpath(path)
        if path.startswith(("/", "~", "$HOME", "${HOME}")) or clean.split("/")[0] == "..":
            return "recursive delete outside the project"
        if clean.startswith(".") and fnmatchcase(".git", clean.split("/")[0]):
            return "deletes the repository with its whole history"
    return None


def stores_text(words, names):
    """True when git itself is the program and the subcommand is one of these."""
    texts = dropwhile(ASSIGNMENT.match, (word.text for word in words))
    return next(texts, "") == "git" and split_subcommand(texts)[0] in names


def is_message(previous, text):
    """True when the word sits where git expects a message."""
    return bool(MESSAGE_FLAG.fullmatch(previous) or ATTACHED_MESSAGE.match(text))


def judge_texts(texts):
    """Reason to refuse one simple command, given as the texts of its words."""
    for arguments in program_calls(texts, "git"):
        name, rest = split_subcommand(arguments)
        reason = JUDGES[name](Options(name, rest)) if name in JUDGES else None
        if reason:
            return reason
    if any(HOOKS_KEY in text.lower() for text in texts) and program_calls(texts, "git"):
        return "redirects git hooks away from the installed checks"
    return next(filter(None, map(judge_delete, program_calls(texts, "rm"))), None)


def is_stored(heredoc):
    """True when the body only becomes a commit message, by stdin or through cat."""
    if not heredoc.literal:
        return False
    if stores_text(heredoc.words, ("commit",)):
        return True
    words, outer = heredoc.words, heredoc.outer
    is_printed = heredoc.is_last and len(words) == 1 and words[0].text == "cat"
    return (is_printed and outer is not None and is_message(outer.previous, outer.beginning)
            and stores_text(outer.words, MESSAGE_COMMANDS))


def message_words(words):
    if not stores_text(words, MESSAGE_COMMANDS):
        return set()
    return {word for before, word in zip(words, words[1:]) if is_message(before.text, word.text)}


def alias_values(texts):
    """What a git alias stands for, written as the git command it becomes."""
    for index, text in enumerate(texts):
        match = ALIAS.fullmatch(text)
        if match:
            yield "git " + (match.group(1) or " ".join(texts[index + 1:index + 2]))


def judge_script(text, depth):
    """(reason, scripts inside it with their depth, spans of message text)."""
    scanner = Scanner(text, has_heredocs=depth < MAX_HEREDOC_DEPTH).scan()
    scripts, spans = [], []
    for words in scanner.commands:
        messages = message_words(words)
        texts = [STORED_TEXT if word in messages else word.text for word in words]
        reason = judge_texts(texts)
        if reason:
            return reason, [], []
        # shorter than its source, or it would be read again without end: ${a b}
        scripts += [(inner, depth) for inner in [*texts, *alias_values(texts)]
                    if len(inner) < len(text) and re.search(r"\s", inner)]
        spans += [(word.start, word.end) for word in messages if SUBSTITUTED not in word.text]
    for heredoc in scanner.heredocs:
        if is_stored(heredoc):
            spans.append((heredoc.start, heredoc.start + len(heredoc.body)))
        else:
            scripts.append((heredoc.body, depth + 1))
    return None, scripts, spans


def cut_spans(text, spans):
    kept, position = [], 0
    for start, end in sorted(spans):
        kept.append(text[position:start])
        position = max(position, end)
    return " ".join(kept + [text[position:]])


def judge_command(command):
    """(reason or None, the command without its commit messages)."""
    reason, waiting, spans = judge_script(command, 0)
    while waiting and not reason:
        reason, scripts, _spans = judge_script(*waiting.pop())
        waiting += scripts
    return reason, cut_spans(command, spans)
