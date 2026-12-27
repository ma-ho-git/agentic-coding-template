"""Which shell commands destroy work or history, whatever way they are spelled.

Strategy: one judge per git subcommand, each returning a reason or None. A quoted text
with blanks may be a script for another program, so it is judged like a command of its
own. Commit messages are the exception: they are only stored.
"""
from __future__ import annotations

import os
import re
from itertools import islice

from _shell import Scanner, Word

MAX_HEREDOC_DEPTH = 3       # deeper ones are read inline, so the work stays bounded
MAX_PROGRAMS = 5            # `sudo -u git git push`: the first match may be an argument
MIN_ABBREVIATION = 4        # git accepts unique prefixes of long options: --har
DEFAULT_BRANCHES = ("main", "master")
HOOKS_KEY = "core.hookspath"
GLOBAL_VALUES = ("-C", "-c", "--git-dir", "--work-tree", "--namespace", "--config-env")
MESSAGE_COMMANDS = ("commit", "tag", "merge", "notes", "stash")
MESSAGE_FLAG = re.compile(r"-[a-zA-Z]*m|--message")
ATTACHED_MESSAGE = re.compile(r"-[aeqsv]*m.|--message=", re.S)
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

BLANKED = Word("-mtext", False)          # carries its value, so it swallows no neighbour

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
    return any(os.path.normpath(path) == "." or path in (":/", ":/.") for path in paths)


def judge_refspec(refspec):
    source, colon, target = refspec.rpartition(":")
    if refspec.startswith("+"):
        return FORCE_PUSH
    if colon and target and not source:
        return "deletes a remote branch"
    branch = re.sub(r"^(?:refs/)?heads/", "", target)
    return DEFAULT_PUSH if branch in DEFAULT_BRANCHES else None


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
    """Subcommand and its arguments, past the global options: git -C dir push."""
    remaining = iter(arguments)
    for argument in remaining:
        if argument in GLOBAL_VALUES:
            next(remaining, None)
        elif not argument.startswith("-"):
            return argument, list(remaining)
    return "", []


def judge_delete(arguments):
    """Rm is recursive and leaves the project, or takes the repository itself."""
    options = Options("rm", arguments)
    if not options.has("rR", "--recursive"):
        return None
    for path in options.plain:
        clean = os.path.normpath(path)
        if path.startswith(("/", "~", "$HOME", "${HOME}")) or clean.split("/")[0] == "..":
            return "recursive delete outside the project"
        if clean.split("/")[0] == ".git":
            return "deletes the repository with its whole history"
    return None


def stores_text(words, names):
    """True when the words call git with one of these subcommands."""
    texts = [word.text for word in words]
    return any(split_subcommand(call)[0] in names for call in program_calls(texts, "git"))


def is_message(words, index):
    """True when the word sits where git expects a message."""
    is_flagged = index > 0 and MESSAGE_FLAG.fullmatch(words[index - 1].text)
    return bool(is_flagged or ATTACHED_MESSAGE.match(words[index].text))


def judge_words(words):
    """Reason to refuse one simple command, words that are messages left out."""
    texts = [word.text for word in words]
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
    is_printed = heredoc.is_last and [word.text for word in heredoc.words] == ["cat"]
    outer = heredoc.outer
    return (is_printed and bool(outer) and is_message(outer, len(outer) - 1)
            and stores_text(outer, MESSAGE_COMMANDS))


def without_messages(words):
    """The words git acts on; messages are only stored and lose their text."""
    if not stores_text(words, MESSAGE_COMMANDS):
        return words
    return [BLANKED if word.quoted and is_message(words, index) else word
            for index, word in enumerate(words)]


def find_violation(command):
    """Reason to refuse the command, None when nothing speaks against it."""
    waiting = [(command, 0)]
    while waiting:
        text, depth = waiting.pop()
        scanner = Scanner(text, has_heredocs=depth < MAX_HEREDOC_DEPTH).scan()
        for words in map(without_messages, scanner.commands):
            reason = judge_words(words)
            if reason:
                return reason
            waiting.extend((word.text, depth) for word in words
                           if word.quoted and re.search(r"\s", word.text))
        waiting.extend((heredoc.body, depth + 1) for heredoc in scanner.heredocs
                       if not is_stored(heredoc))
    return None
