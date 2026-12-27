"""Switches of git and rm, read the way the programs read them themselves."""
from __future__ import annotations

MIN_ABBREVIATION = 3        # git accepts unique prefixes of long options: --h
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
