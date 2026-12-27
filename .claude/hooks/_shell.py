"""Split a shell command into simple commands and their words, without running anything.

Quotes, substitutions, redirects, comments and heredocs, one pass from left to right.
Not a full shell grammar: variables, aliases and brace expansion stay unexpanded.
"""
from __future__ import annotations

import re
from collections import namedtuple

# start, end: where the word stands in the scanned text
Word = namedtuple("Word", "text start end")
# words: the command reading it; is_last: no pipe or further command on that line;
# outer: the quoted word the command stands in, or None; literal: nothing is expanded
Heredoc = namedtuple("Heredoc", "body start words is_last outer literal")
# words: the command it belongs to; previous: the word in front; beginning: its first part
Outer = namedtuple("Outer", "words previous beginning")

SUBSTITUTED = "\0"      # unknown output of a substitution; one character, so words only shrink
OUTSIDE = re.compile(r"""
    (?P<blank>[^\S\n]+)
  | (?P<newline>\n)
  | (?P<ansi>\$'(?:\\.|[^'\\])*')
  | (?P<single>'[^']*')
  | (?P<expansion>\$\{[^}'"`\n]{0,200}\})
  | (?P<quote>\$?")
  | (?P<opening>[$<>]?\()
  | (?P<closing>\))
  | (?P<tick>`)
  | (?P<heredoc>\d*<<-?(?!<)[ \t]*(?P<ending>(?:'[^'\n]*'|"[^"\n]*"|\\.|[^\s;|&()<>'"\\`])+))
  | (?P<herestring><<<)
  | (?P<redirect>(?:\d+|&)?[<>]+[&|]?)
  | (?P<separator>[;|&]+)
  | (?P<escape>\\.)
  | (?P<comment>\#)
  | (?P<plain>[^\s;|&()<>'"\\`$\#]+|.)
""", re.X | re.S)
INSIDE = re.compile(r"""
    (?P<escape>\\.)
  | (?P<quote>")
  | (?P<opening>\$\()
  | (?P<tick>`)
  | (?P<plain>[^"\\`$]+|.)
""", re.X | re.S)


class Frame:
    """One nesting level: the script itself, a substitution, or a double-quoted text."""

    def __init__(self, kind, opened=0):
        self.kind = kind            # closing character, empty for the script
        self.opened = opened        # where the opening token starts
        self.words = []
        self.parts = []             # pieces of the word being read
        self.start = 0
        self.skips_word = False     # the next word is the target of a redirect
        self.pending = []           # heredocs announced on this line
        self.finished = 0


class Scanner:
    """Collects `commands` (lists of Word) and `heredocs` of one text."""

    def __init__(self, text, has_heredocs=True):
        self.text = text
        self.has_heredocs = has_heredocs
        self.position = 0
        self.before = 0             # start of the token being read
        self.frames = [Frame("")]
        self.commands = []
        self.heredocs = []

    def scan(self):
        while self.position < len(self.text):
            pattern = INSIDE if self.frame.kind == '"' else OUTSIDE
            match = pattern.match(self.text, self.position)
            self.before, self.position = match.start(), match.end()
            getattr(self, "read_" + match.lastgroup)(match.group())
        self.before = len(self.text)
        while len(self.frames) > 1:
            self.close_frame()
        self.end_command()
        return self

    @property
    def frame(self):
        return self.frames[-1]

    # --- words and commands ---

    def add_text(self, text):
        if not self.frame.parts:
            self.frame.start = self.before
        self.frame.parts.append(text)

    def end_word(self):
        """Called on the token behind the word, so that token starts where the word ends."""
        frame = self.frame
        if frame.parts and not frame.skips_word:
            frame.words.append(Word("".join(frame.parts), frame.start, self.before))
        if frame.parts:
            frame.skips_word = False
        frame.parts = []

    def end_command(self):
        self.end_word()
        if self.frame.words:
            self.commands.append(self.frame.words)
        self.frame.words = []
        self.frame.finished += 1

    def close_frame(self):
        """Leave a level; an unterminated one closes at the end of the text."""
        if self.frame.kind != '"':
            self.end_command()
        closed = self.frames.pop()
        text = "".join(closed.parts) if closed.kind == '"' else SUBSTITUTED
        self.before, position = closed.opened, self.before
        self.add_text(text)
        self.before = position

    # --- one method per token, named after its group ---

    def read_plain(self, token):
        self.add_text(token)

    def read_blank(self, _token):
        self.end_word()

    def read_single(self, token):
        self.add_text(token[1:-1])

    def read_ansi(self, token):
        """$'...': the only single quotes in which a backslash counts."""
        self.add_text(re.sub(r"\\(.)", r"\1", token[2:-1], flags=re.S))

    def read_expansion(self, token):
        """${name...} as one piece: a hash in it starts no comment."""
        self.add_text(token)

    def read_escape(self, token):
        """Inside double quotes a backslash only counts before these characters."""
        if token[1] == "\n":
            return  # the line goes on, the word too
        is_kept = self.frame.kind == '"' and token[1] not in '"\\$`'
        self.add_text(token if is_kept else token[1])

    def read_quote(self, _token):
        if self.frame.kind == '"':
            self.close_frame()
        else:
            self.frames.append(Frame('"', self.before))

    def read_opening(self, _token):
        self.frames.append(Frame(")", self.before))

    def read_closing(self, _token):
        if self.frame.kind == ")":
            self.close_frame()
        else:
            self.end_word()

    def read_tick(self, _token):
        if self.frame.kind == "`":
            self.close_frame()
        else:
            self.frames.append(Frame("`", self.before))

    def read_separator(self, _token):
        self.end_command()

    def read_herestring(self, _token):
        self.end_word()

    def read_redirect(self, _token):
        self.end_word()
        self.frame.skips_word = True

    def read_comment(self, token):
        """A hash starts a comment only at the beginning of a word.

        It ends with the line, inside backticks already with the closing one.
        """
        if self.frame.parts:
            self.add_text(token)
            return
        ending = re.compile("[\n`]" if self.frame.kind == "`" else "\n")
        match = ending.search(self.text, self.position)
        self.position = match.start() if match else len(self.text)

    def read_heredoc(self, token):
        self.end_word()
        if not self.has_heredocs:
            return
        name = OUTSIDE.match(token).group("ending")
        self.frame.pending.append((name, self.frame.words, self.frame.finished))

    def read_newline(self, _token):
        pending, self.frame.pending = self.frame.pending, []
        for name, words, finished in pending:
            start = self.position
            body, is_literal = self.take_body(name)
            self.heredocs.append(Heredoc(body, start, words, finished == self.frame.finished,
                                         self.outer_word(), is_literal))
        self.end_command()

    def take_body(self, name):
        """Heredoc body and whether it is plain text; without its end line it is not.

        In $( ) bash also ends it at a line that starts with the end word and holds a ).
        """
        bare = re.sub(r"['\"\\]", "", name)
        rest = r"(?:[ \t\r]*$|(?=[^\n]*\)))" if self.frame.kind == ")" else r"[ \t\r]*$"
        ending = re.compile(r"^[ \t]*" + re.escape(bare) + rest, re.M)
        match = ending.search(self.text, self.position)
        body = self.text[self.position:match.start() if match else len(self.text)]
        self.position = match.end() if match else len(self.text)
        return body, bool(match) and name != bare

    def outer_word(self):
        if len(self.frames) < 3 or self.frames[-2].kind != '"':
            return None
        owner = self.frames[-3]
        previous = owner.words[-1].text if owner.words else ""
        return Outer(owner.words, previous, owner.parts[0] if owner.parts else "")
