"""Split a shell command into simple commands and their words, without running anything.

Quotes, substitutions, redirects, comments and heredocs, one pass from left to right.
Not a full shell grammar: variables, aliases and brace expansion stay unexpanded.
"""
from __future__ import annotations

import re
from collections import namedtuple

# quoted: some part of the word stood in quotes, so blanks in it are text, not separators
Word = namedtuple("Word", "text quoted")
# words: the command reading it; is_last: no pipe or further command on that line;
# outer: words up to the quoted one the command stands in; literal: nothing is expanded
Heredoc = namedtuple("Heredoc", "body words is_last outer literal")

SUBSTITUTED = "$()"     # stands in for the unknown output of a substitution
OUTSIDE = re.compile(r"""
    (?P<blank>[^\S\n]+)
  | (?P<newline>\n)
  | (?P<single>\$?'[^']*')
  | (?P<quote>\$?")
  | (?P<opening>\$?\()
  | (?P<closing>\))
  | (?P<tick>`)
  | (?P<heredoc><<-?(?!<)[ \t]*(?:'[^'\n]*'|"[^"\n]*"|\\?[\w.-]+))
  | (?P<herestring><<<)
  | (?P<redirect>&?[<>]+[&|]?)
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

    def __init__(self, kind):
        self.kind = kind            # closing character, empty for the script
        self.words = []
        self.parts = []             # pieces of the word being read
        self.is_quoted = False
        self.skips_word = False     # the next word is the target of a redirect
        self.pending = []           # heredocs announced on this line
        self.finished = 0


class Scanner:
    """Collects `commands` (lists of Word) and `heredocs` of one text."""

    def __init__(self, text, has_heredocs=True):
        self.text = text
        self.has_heredocs = has_heredocs
        self.position = 0
        self.frames = [Frame("")]
        self.commands = []
        self.heredocs = []

    def scan(self):
        while self.position < len(self.text):
            pattern = INSIDE if self.frame.kind == '"' else OUTSIDE
            match = pattern.match(self.text, self.position)
            self.position = match.end()
            getattr(self, "read_" + match.lastgroup)(match.group())
        while len(self.frames) > 1:
            self.close_frame()
        self.end_command()
        return self

    @property
    def frame(self):
        return self.frames[-1]

    # --- words and commands ---

    def add_text(self, text, is_quoted=False):
        self.frame.parts.append(text)
        self.frame.is_quoted = self.frame.is_quoted or is_quoted

    def end_word(self):
        frame = self.frame
        if frame.parts and not frame.skips_word:
            frame.words.append(Word("".join(frame.parts), frame.is_quoted))
        if frame.parts:
            frame.skips_word = False
        frame.parts, frame.is_quoted = [], False

    def end_command(self):
        self.end_word()
        if self.frame.words:
            self.commands.append(self.frame.words)
        self.frame.words = []
        self.frame.finished += 1

    def close_frame(self):
        """Leave a level; an unterminated one closes at the end of the text."""
        if self.frame.kind == '"':
            text = "".join(self.frames.pop().parts)
            self.add_text(text, is_quoted=True)
            return
        self.end_command()
        self.frames.pop()
        self.add_text(SUBSTITUTED)

    # --- one method per token, named after its group ---

    def read_plain(self, token):
        self.add_text(token)

    def read_blank(self, _token):
        self.end_word()

    def read_single(self, token):
        self.add_text(token[token.index("'") + 1:-1], is_quoted=True)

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
            self.frames.append(Frame('"'))

    def read_opening(self, _token):
        self.frames.append(Frame(")"))

    def read_closing(self, _token):
        if self.frame.kind == ")":
            self.close_frame()
        else:
            self.end_word()

    def read_tick(self, _token):
        if self.frame.kind == "`":
            self.close_frame()
        else:
            self.frames.append(Frame("`"))

    def read_separator(self, _token):
        self.end_command()

    def read_herestring(self, _token):
        self.end_word()

    def read_redirect(self, _token):
        self.end_word()
        self.frame.skips_word = True

    def read_comment(self, token):
        """A hash starts a comment only at the beginning of a word."""
        if self.frame.parts:
            self.add_text(token)
            return
        end = self.text.find("\n", self.position)
        self.position = len(self.text) if end < 0 else end

    def read_heredoc(self, token):
        self.end_word()
        if not self.has_heredocs:
            return
        name = token.lstrip("<").lstrip("-").strip()
        self.frame.pending.append((name, self.frame.words, self.frame.finished))

    def read_newline(self, _token):
        pending, self.frame.pending = self.frame.pending, []
        for name, words, finished in pending:
            body, is_literal = self.take_body(name)
            self.heredocs.append(Heredoc(body, words, finished == self.frame.finished,
                                         self.outer_words(), is_literal))
        self.end_command()

    def take_body(self, name):
        """Heredoc body and whether it is plain text; without its end line it is not."""
        bare = name.strip("'\"\\")
        ending = re.compile(r"^[ \t]*" + re.escape(bare) + r"[ \t\r]*$", re.M)
        match = ending.search(self.text, self.position)
        body = self.text[self.position:match.start() if match else len(self.text)]
        self.position = match.end() if match else len(self.text)
        return body, bool(match) and name != bare

    def outer_words(self):
        """Words up to the quoted one this command stands in, empty when it stands in none."""
        if len(self.frames) < 3 or self.frames[-2].kind != '"':
            return []
        owner = self.frames[-3]
        return owner.words + [Word("".join(owner.parts), True)]
