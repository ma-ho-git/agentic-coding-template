# @contract
# provides:   push_range(before, branch, default) -> "A..B", "origin/<default>...HEAD"
#             or "--all"; main() prints it, CLI: <before> <branch> <default>
# depends-on: git; a checkout with full history and origin/<default>
# consumers:  .github/workflows/rules.yml
# invariants: read-only; never narrower than what the push brought - when the start
#             is unknown the answer grows up to --all, it never shrinks
# updated:    2026-12-27

#!/usr/bin/env python3
"""Which commits a push brought along, for tools/check_all.py in CI."""
from __future__ import annotations

import subprocess
import sys

USAGE = "usage: ci_range.py <before> <branch> <default branch>"


def git_succeeds(*arguments):
    return subprocess.run(["git", *arguments], capture_output=True, check=False).returncode == 0


def push_range(before, branch, default):
    """From the previous state; a new branch from where it left the default branch."""
    if before and git_succeeds("cat-file", "-e", before + "^{commit}"):
        return before + "..HEAD"
    base = "origin/" + default
    if branch != default and git_succeeds("merge-base", base, "HEAD"):
        return base + "...HEAD"
    return "--all"


def main():
    if len(sys.argv) != 4:
        print(USAGE, file=sys.stderr)
        sys.exit(2)
    print(push_range(*sys.argv[1:]))


if __name__ == "__main__":
    main()
