"""Every usual spelling of a refused command, and the harmless look-alikes (T-0053)."""
from __future__ import annotations

import pytest
from test_git_guard import decision_for


@pytest.mark.parametrize("command", [
    "git commit -nm x",
    "git commit -anm x",
    "git commit -m x -n",
    "git commit --no-verif -m x",
    "git -C sub commit -nm x",
    "(cd sub && git commit -nm x)",
    "sudo -u git git commit -nm x",
    "git commit -m 'a; b' -n",
    "git commit -m \"$(date)\" -n",
    "git commit \\\n  -n -m x",
])
def test_denies_skipping_the_commit_check(command):
    assert decision_for(command) == "deny"


@pytest.mark.parametrize("command", [
    "git push -fu origin work",
    "git push -uf origin work",
    "git push origin +work",
    "git push origin +HEAD:work",
    "git -C . push --force",
    "git -c a.b=c push -f",
    "git push origin work --force-with-lease",
    "git push 2>&1 --force",
    "git push $(echo origin) --force",
    "git push \"$(echo \"origin\")\" --force",
    "git push origin work '--force'",
    "bash -c 'git push --force'",
    "x=\"$(git push --force)\"",
    "git commit -m \"`git push --force`\"",
    "/usr/bin/git push --force",
    "git push --mirror backup",
    "git -c alias.x='!git push --force' x",
    "python3 -c \"import os; os.system('git push --force')\"",
])
def test_denies_rewriting_the_remote(command):
    assert decision_for(command) == "deny"


@pytest.mark.parametrize("command", [
    "git push origin HEAD:refs/heads/main",
    "git push origin work:main",
    "git push origin +main",
    "git push origin work main",
    "git push -u origin refs/heads/main",
    "git push origin HEAD:master",
    "git push --repo=origin main",
    "git push --all origin",
    "git push origin 'main' | tail -1",
])
def test_denies_pushing_the_default_branch(command):
    assert decision_for(command) == "deny"


@pytest.mark.parametrize("command", [
    "git push --delete origin work",
    "git push origin --delete work",
    "git push -d origin work",
    "git push origin :work",
])
def test_denies_deleting_a_remote_branch(command):
    assert decision_for(command) == "deny"


@pytest.mark.parametrize("command", [
    "git -C . reset --hard",
    "git reset HEAD~3 --hard",
    "git reset -q --hard",
    "git checkout .",
    "git checkout ./",
    "git checkout HEAD -- .",
    "git checkout -- . && ls",
    "git checkout -f",
    "git restore . ; ls",
    "git restore -SW .",
    "git stash clear",
    "git switch -f work",
    "git switch --discard-changes work",
    "git clean -fdx",
    "git clean -d -f",
    "git clean --force",
    "git branch -D work",
    "git branch -d --force work",
    "git branch -df work",
    "git filter-branch --all",
])
def test_denies_discarding_work(command):
    assert decision_for(command) == "deny"


@pytest.mark.parametrize("command", [
    "rm -r -f /etc",
    "rm -f -r ~/x",
    "rm --recursive ../x",
    "rm -rf src ../x",
    "rm -rf src/../../x",
    "rm -rf \"$HOME/x\"",
    "rm -rf ${HOME}/x",
    "rm -Rf -- /x",
    "rm -rf .git",
    "rm -rf ./.git/",
    "rm -r .git/hooks",
    "sudo rm -rf /x",
    "find . -name x -exec rm -rf /x {} +",
])
def test_denies_delete_beyond_the_work_tree(command):
    assert decision_for(command) == "deny"


@pytest.mark.parametrize("command", [
    "git -c core.hookspath=/x commit -m x",
    "git -c 'core.hooksPath=/my hooks' commit -m x",
])
def test_denies_redirected_hooks(command):
    assert decision_for(command) == "deny"


@pytest.mark.parametrize("command", [
    "git push -u origin work",
    "git push origin HEAD:work",
    "git push origin main-menu",
    "git fetch origin main",
    "git restore src/a.py",
    "git restore --staged .",
    "git restore -S .",
    "git checkout work",
    "git checkout -b work",
    "git checkout -- src/a.py",
    "git reset HEAD~1",
    "git stash",
    "git branch -d work",
    "git clean -nd",
    "rm -rf build",
    "rm -rf ./build dist",
    "rm -f /tmp/x.txt",
    "rm -rf .github",
    "git commit -uno -m x",
    "git commit -am 'x -n'",
    "git commit -m x && echo -n y",
    "git log -n 5",
    "",
])
def test_allows_everyday_commands(command):
    assert decision_for(command) == "allow"


MENTION = "docs: why git push --force, git reset --hard and core.hooksPath are refused"


@pytest.mark.parametrize("command", [
    "git commit -m '" + MENTION + "'",
    "git commit -am \"" + MENTION + "\"",
    "git commit --message='" + MENTION + "'",
    "git commit -m 'docs: x' -m '" + MENTION + "'",
    "git tag -a v1 -m '" + MENTION + "'",
    "git add -A && git commit -F - <<'EOF'\n" + MENTION + "\nEOF",
    "git commit -F - <<'EOF' && git push -u origin work\n" + MENTION + "\nEOF",
    "git commit -m \"$(cat <<'EOF'\n" + MENTION + " - it's \"quoted\"\nEOF\n)\"",
], ids=["single", "double", "long", "second", "tag", "stdin", "stdin-chain", "heredoc"])
def test_allows_mention_in_a_commit_message(command):
    assert decision_for(command) == "allow"


@pytest.mark.parametrize("command", [
    "git commit -m \"$(cat <<'EOF'\nx\nEOF\n)\" && git push --force",
    "git commit -m \"$(cat <<EOF\n$(git push --force)\nEOF\n)\"",
    "git commit -m \"$(bash <<'EOF'\ngit push --force\nEOF\n)\"",
    "git commit -m \"$(cat <<'EOF' | sh\ngit push --force\nEOF\n)\"",
    "git commit -F - <<'EOF'\nx\nEOF\ngit push --force",
    "bash <<'EOF'; git commit -m x\ngit push --force\nEOF",
    "cat > a.md <<'EOF'\nit's\nEOF\ngit push 'origin' --force",
    "git commit -m \"$(cat <<'EOF'\ngit push --force",
], ids=["after", "unquoted", "bash", "piped", "after-stdin", "other-owner",
        "apostrophe", "unterminated"])
def test_message_is_no_hiding_place(command):
    assert decision_for(command) == "deny"


# --- found by the reviews of T-0053 ---

@pytest.mark.parametrize("command", [
    "git commit -m $'it\\'s done' && git push --force && echo 'ok'",
    "git commit -m $'it\\'s' -n -m 'x'",
    "v=${line%% #*}; git push --force",
    "git push `# update remote` --force",
    "ls `# note`; git reset --hard",
    "bash -s git commit <<'EOF'\ngit push --force\nEOF",
    "git commit -mfoom -n",
    "bash -cm 'git push --force' git commit",
    "git commit -F <(echo msg) -n",
    "git commit -F - <<'A'B\nmsg\nAB\ngit push --force\nA",
    "find a/git b/git c/git d/git e/git -maxdepth 0 -execdir git push --force \\;",
    "perl -e 's/ #.*//; system(\"git push --force\")'",
    "node <<'EOF'\n// don't\nexecSync('git reset --hard')\nEOF",
])
def test_misread_quoting_hides_nothing(command):
    assert decision_for(command) == "deny"


@pytest.mark.parametrize("command", [
    "git reset --h",
    "git clean --f",
    "git push --m backup",
    "rm --r -f ../x",
    "git 2>/dev/null push -fu origin work",
    "git stash 2>/dev/null clear",
    "git --attr-source HEAD reset --hard",
    "bash -c git\\ push\\ --force",
    "git checkout -- '*'",
    "git checkout *",
    "git checkout -- ':(top)'",
    "git checkout -- \"$PWD\"",
    "git restore ':/*'",
    "git restore ./*",
    "git restore ..",
    "rm -rf .git*",
    "git push origin 'refs/heads/*:refs/heads/*'",
    "git push origin :",
])
def test_denies_rare_spellings(command):
    assert decision_for(command) == "deny"


@pytest.mark.parametrize("command", [
    "git checkout -- 'src/*'",
    "git push origin 'refs/tags/*'",
    "git commit -m $'it\\'s done' && git push -u origin work",
    "echo ${name#prefix} ${line%% #*}",
    "ls 2>/dev/null | head",
    "diff <(git show HEAD:a) <(cat a)",
])
def test_allows_the_harmless_neighbours(command):
    assert decision_for(command) == "allow"


@pytest.mark.parametrize("command", [
    "git -c alias.p='push --force' p",
    "git -c alias.c='commit -n' c -m x",
    "git config alias.p 'push --force'",
])
def test_denies_alias_for_a_refused_command(command):
    assert decision_for(command) == "deny"


def test_allows_harmless_alias():
    assert decision_for("git config alias.st 'status -s'") == "allow"


# bash ends a heredoc in $( ) at a line that starts with the end word and holds a bracket
@pytest.mark.parametrize("ending", ["EOF)\"", "EOF )\"", "EOFx)\""])
@pytest.mark.parametrize("hidden", ["git push --force origin work", "git commit -nm x"])
def test_sloppy_heredoc_end_hides_nothing(ending, hidden):
    first = "git commit -m \"$(cat <<'EOF'\nfirst\n" + ending
    second = "cat > notes.txt <<'EOF'\nsecond\nEOF"
    assert decision_for("\n".join([first, hidden, second])) == "deny"


def test_allows_a_message_with_a_sloppy_heredoc_end():
    message = "git commit -m \"$(cat <<'EOF'\nstop git push --force\nEOF)\""
    assert decision_for(message) == "allow"


@pytest.mark.parametrize("command", [
    "find .. -name node_modules -exec rm -rf {} +",
    "find -L ~ -name node_modules -exec rm -rf {} +",
])
def test_denies_recursive_delete_from_outside_start(command):
    assert decision_for(command) == "deny"


@pytest.mark.parametrize("command", [
    "find . -name __pycache__ -exec rm -rf {} +",
    "find src -name '*.pyc' -exec rm {} +",
    "find .. -name '*.md'",
    "git checkout ...work",
])
def test_allows_harmless_search_and_paths(command):
    assert decision_for(command) == "allow"
