#!/usr/bin/env python3
"""Lint Markdown prose against the structural rules in assets/writing.md.

The skills run it on every text a person will read before that text leaves the skill:
commit bodies, PR descriptions, reports, specs. CI runs it on the skills' own files.

Rules. A finding fails the run (exit 1). A warning is printed and does not.

  long-sentence   a sentence over MAX_SENTENCE words warns, over HARD_SENTENCE fails
  long-lead       the first sentence of a paragraph: over MAX_LEAD words warns, over
                  HARD_LEAD fails
  long-paragraph  a paragraph over MAX_PARAGRAPH sentences warns, over HARD_PARAGRAPH fails
  teaser-lead     a paragraph lead that announces content instead of stating it: a count of
                  unnamed things, a method without its result, or a pointer to a table
  semicolon       any semicolon outside code
  dash            an em dash, a spaced en dash, or a spaced double hyphen outside code

The length rules have two tiers because a hard target costs more than it buys. In six weeks
of use, 45% of the length failures were over the target by one or two words, and each one
cost a rewrite and a second run. The target stays the rule the author aims at. The limit is
where the linter stops the text.

Every finding and warning prints the text it is about on the next line, so the author can
fix it without opening the file. --strict turns warnings into findings. CI uses it on the
skills' own text.

With --commit the input is a git commit message: the first line must be a Conventional
Commits subject of at most 72 characters (type(scope): Subject, capitalized, no trailing
period), the second line must be blank, and the rest is linted as prose. Trailer lines
such as Co-Authored-By are skipped.

What it skips: fenced code, inline code, URLs, headings, YAML front matter, HTML lines,
table rows, and blockquotes (quoted material is someone else's prose). List items are
linted for sentence length but not for the lead rule: an item is a line, not a paragraph.

Heuristics, not a parser. The Markdown handling follows the approach of
danyuchn/asd-ste100-skill's ste-lint.py (MIT).

Usage:
    prose-lint.py FILE [FILE ...]     exit 1 when any rule fires
    echo "text" | prose-lint.py       lint stdin
    prose-lint.py --json FILE         one JSON object per finding or warning
    prose-lint.py --strict FILE       warnings fail the run too
    prose-lint.py --commit MSGFILE    lint a commit message (subject rules + body prose)
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

# The target the author aims at, and the limit where the run fails. Between the two the
# linter warns.
MAX_SENTENCE, HARD_SENTENCE = 25, 30
MAX_LEAD, HARD_LEAD = 20, 25
MAX_PARAGRAPH, HARD_PARAGRAPH = 6, 8

CODE_FENCE = re.compile(r"^ {0,3}(```|~~~)")
INLINE_CODE = re.compile(r"`[^`\n]*`")
URL = re.compile(r"https?://[^\s)]+|www\.[^\s)]+")
HEADING = re.compile(r"^ {0,3}#{1,6}(\s|$)")
RULE_LINE = re.compile(r"^ {0,3}(?:[-*_] *){3,}$")
HTML_LINE = re.compile(r"^ {0,3}<")
TABLE_ROW = re.compile(r"^ {0,3}\|.*\|\s*$|^ {0,3}[^|\n]+\|[^|\n]+")
BLOCKQUOTE = re.compile(r"^ {0,3}>")
LIST_ITEM = re.compile(r"^(?P<indent> *)(?P<marker>[-*+]|\d+[.)])\s+")
FOOTNOTE_OR_REF = re.compile(r"^ {0,3}\[[^\]]+\]:\s")
IMAGE_ONLY = re.compile(r"^\s*!\[[^\]]*\]\([^)]*\)\s*$")

MAX_SUBJECT = 72
SUBJECT = re.compile(r"^(?:feat|fix|chore|refactor|test|docs|perf|build|ci|style|revert)(?:\([^)]+\))?!?: [A-Z]")
TRAILER = re.compile(r"^[A-Za-z-]+: \S")

# A paragraph lead that announces content instead of stating it. Tuned on the leads of every
# skill and eval output in the repo: each pattern matched only teasers there.
COUNT = r"(?:two|three|four|five|six|seven|eight|nine|ten|several|a few|a couple of|multiple|many|some)"
VAGUE_NOUN = (
    r"(?:things|designs|principles|reasons|factors|causes|changes|points|problems|issues|"
    r"parts|decisions|behaviou?rs|rules|forces|ideas|effects|concerns|aspects|observations|"
    r"facts|questions|checks|steps|ways|assumptions|findings|options|gaps|risks|lessons|"
    r"layers|pieces|areas|phases|angles|caveats|categories|kinds|outcomes|trade-?offs)")
TEASERS = [
    # "Two things went wrong."
    (re.compile(rf"^{COUNT}\s+{VAGUE_NOUN}\b[^.!?]{{0,60}}[.!?]$", re.I),
     "Lead announces a count of things without naming them. State the claim instead."),
    # "The plan stands on two facts." "The goal has two parts."
    (re.compile(rf"\b(?:has|have|had|with|on|into|takes|needs|involves)\s+(?:these\s+)?{COUNT}\s+"
                rf"(?:\w+\s+)?{VAGUE_NOUN}[.:!?]$", re.I),
     "Lead ends on a count of unnamed things. Name them, or state what they show."),
    # "I tried to disprove the root cause." A clause with the result passes.
    (re.compile(r"^(?:I|We)\s+(?:tried|attempted|set out|wanted)\s+to\b"
                r"(?![^.!?:]*\b(?:and|but|which|so)\b)", re.I),
     "Lead announces a method without its result. State what it showed."),
    # "The table shows the load test." "The alternatives were the following."
    (re.compile(r"^(?:The|This|These)\s+(?:table|list|diagram|chart|section|bullets|steps)\s+"
                r"(?:below\s+|above\s+)?(?:shows?|lists?|gives?|summari[sz]es?|describes?|compares?)\b"
                r"|\b(?:as follows|the following)\.$", re.I),
     "Lead points at content instead of stating it. Say what the content shows."),
]

SEMICOLON = re.compile(r";")
DASH = re.compile(r"—|(?<=\s)–(?=\s)|(?<=\s)--(?=\s)")

WORD = re.compile(r"[^\W_]")
SENTENCE_END = re.compile(r"[.!?][\"'”’)\]*_]*$")
OPENERS = "\"'“‘([*_"
ABBREVIATIONS = {
    "vs.", "cf.", "approx.", "etc.", "mr.", "mrs.", "ms.", "dr.", "fig.",
}
DOTTED = re.compile(r"(?:[a-z]\.){2,}", re.I)


def count_words(text: str) -> int:
    return sum(1 for tok in text.split() if WORD.search(tok))


def mask(text: str) -> str:
    """Blank inline code and URLs with spaces so columns stay true."""
    text = INLINE_CODE.sub(lambda m: " " * len(m.group(0)), text)
    return URL.sub(lambda m: "x" * len(m.group(0)), text)


def sentences(text: str) -> list[tuple[int, int]]:
    """Return (start, end) offsets of each sentence in text."""
    words = list(re.finditer(r"\S+", text))
    if not words:
        return []
    starts = [words[0].start()]
    for word, nxt in zip(words, words[1:]):
        end = SENTENCE_END.search(word.group())
        if not end:
            continue
        core = word.group()[: end.start() + 1].lstrip(OPENERS)
        if core.lower() in ABBREVIATIONS:
            continue
        if DOTTED.fullmatch(core) and not nxt.group().lstrip(OPENERS)[:1].isupper():
            continue
        starts.append(nxt.start())
    ends = starts[1:] + [len(text)]
    return list(zip(starts, ends))


class Block:
    """Consecutive prose lines that form one paragraph or one list item."""

    def __init__(self, kind: str) -> None:
        self.kind = kind  # "paragraph" or "item"
        self.pieces: list[tuple[int, str, str]] = []  # (lineno, masked text, raw text)

    def add(self, lineno: int, text: str, raw: str) -> None:
        """Add one source line. `text` is `raw` after mask(), so the two align by offset."""
        if not text.strip():
            return
        left = len(raw) - len(raw.lstrip())
        right = len(raw.rstrip())
        self.pieces.append((lineno, text[left:right], raw[left:right]))

    def findings(self, filename: str) -> list[dict]:
        if not self.pieces:
            return []
        offsets, pos = [], 0
        for _, text, _ in self.pieces:
            offsets.append(pos)
            pos += len(text) + 1
        joined = " ".join(text for _, text, _ in self.pieces)
        shown = " ".join(raw for _, _, raw in self.pieces)
        spans = sentences(joined)
        out = []

        def line_of(offset: int) -> int:
            idx = max(i for i, o in enumerate(offsets) if o <= offset)
            return self.pieces[idx][0]

        def sized(n: int, unit: str, target: int, limit: int, what: str,
                  advice: str) -> tuple[str, str]:
            """Level and message for a count over its target: a warning up to the limit."""
            if n > limit:
                return "error", f"{what} has {n} {unit} (max {limit}). {advice}"
            return "warning", f"{what} has {n} {unit} (target {target}, max {limit})."

        def quote(span: tuple[int, int]) -> str:
            return " ".join(shown[span[0]:span[1]].split())

        for i, (start, end) in enumerate(spans):
            n = count_words(joined[start:end])
            text = quote((start, end))
            if i == 0 and self.kind == "paragraph":
                lead = joined[start:end].strip()
                message = next((m for p, m in TEASERS if p.search(lead)), None)
                if message:
                    out.append(finding(filename, line_of(start), "teaser-lead", message, text))
            if i == 0 and self.kind == "paragraph" and n > MAX_LEAD:
                level, message = sized(n, "words", MAX_LEAD, HARD_LEAD, "Paragraph lead",
                                       "State the claim first, unfold it after.")
                out.append(finding(filename, line_of(start), "long-lead", message, text, level))
            elif n > MAX_SENTENCE:
                level, message = sized(n, "words", MAX_SENTENCE, HARD_SENTENCE, "Sentence",
                                       "Split it.")
                out.append(finding(filename, line_of(start), "long-sentence", message, text,
                                   level))
        if self.kind == "paragraph" and len(spans) > MAX_PARAGRAPH:
            level, message = sized(len(spans), "sentences", MAX_PARAGRAPH, HARD_PARAGRAPH,
                                   "Paragraph", "One topic per paragraph.")
            out.append(finding(filename, self.pieces[0][0], "long-paragraph", message,
                               quote(spans[0]), level))
        return out


def finding(filename: str, line: int, rule: str, message: str, text: str = "",
            level: str = "error") -> dict:
    """One result. `level` is "error" for a finding that fails the run, else "warning"."""
    return {"file": filename, "line": line, "rule": rule, "level": level,
            "message": message, "text": text}


def lint(text: str, filename: str = "<stdin>") -> list[dict]:
    out: list[dict] = []
    lines = text.splitlines()
    in_fence = False
    fence_mark = ""
    block: Block | None = None
    start = 0

    # YAML front matter
    if lines and lines[0].strip() == "---":
        for i in range(1, len(lines)):
            if lines[i].strip() in ("---", "..."):
                start = i + 1
                break

    def flush() -> None:
        nonlocal block
        if block is not None:
            out.extend(block.findings(filename))
        block = None

    for lineno in range(start + 1, len(lines) + 1):
        raw = lines[lineno - 1]
        fence = CODE_FENCE.match(raw)
        if fence and (not in_fence or raw.strip().startswith(fence_mark)):
            if not in_fence:
                fence_mark = fence.group(1)
            in_fence = not in_fence
            flush()
            continue
        if in_fence:
            continue

        stripped = raw.strip()
        if (not stripped or HEADING.match(raw) or RULE_LINE.match(raw) or HTML_LINE.match(raw)
                or TABLE_ROW.match(raw) or BLOCKQUOTE.match(raw) or FOOTNOTE_OR_REF.match(raw)
                or IMAGE_ONLY.match(raw)):
            flush()
            continue

        line = mask(raw)
        for m in SEMICOLON.finditer(line):
            out.append(finding(filename, lineno, "semicolon",
                               "Semicolon. Split into two sentences.", stripped))
        for m in DASH.finditer(line):
            out.append(finding(filename, lineno, "dash",
                               "Dash used to join clauses. Split the sentence or use a comma.",
                               stripped))

        item = LIST_ITEM.match(line)
        if item:
            flush()
            block = Block("item")
            block.add(lineno, line[item.end():], raw[item.end():])
            continue
        if block is None:
            block = Block("paragraph")
        block.add(lineno, line, raw)
    flush()
    out.sort(key=lambda f: (f["line"], f["rule"]))
    return out


def lint_commit(text: str, filename: str = "<stdin>") -> list[dict]:
    """Subject-line rules for a commit message, then the body as prose."""
    lines = text.splitlines()
    out: list[dict] = []
    subject = lines[0] if lines else ""
    if not SUBJECT.match(subject):
        out.append(finding(filename, 1, "subject-format",
                           "Subject is not `type(scope): Subject` with a capitalized subject."))
    if len(subject) > MAX_SUBJECT:
        out.append(finding(filename, 1, "subject-length",
                           f"Subject has {len(subject)} characters (max {MAX_SUBJECT})."))
    if subject.rstrip().endswith("."):
        out.append(finding(filename, 1, "subject-period", "Subject ends with a period."))
    if len(lines) > 1 and lines[1].strip():
        out.append(finding(filename, 2, "subject-blank-line",
                           "Second line must be blank to separate subject and body."))
    body = [("" if TRAILER.match(l) else l) for l in lines[2:]]
    for f in lint("\n".join(body), filename):
        f["line"] += 2
        out.append(f)
    out.sort(key=lambda f: (f["line"], f["rule"]))
    return out


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("files", nargs="*", help="Markdown files; stdin when omitted")
    parser.add_argument("--json", action="store_true",
                        help="emit one JSON object per finding or warning")
    parser.add_argument("--strict", action="store_true",
                        help="treat warnings as findings: the targets become the limits")
    parser.add_argument("--commit", action="store_true",
                        help="treat each input as a git commit message")
    args = parser.parse_args(argv)

    sources: list[tuple[str, str]] = []
    if args.files:
        for name in args.files:
            path = Path(name)
            if path.is_dir():
                for p in sorted(path.rglob("*.md")):
                    sources.append((str(p), p.read_text(encoding="utf-8")))
            else:
                sources.append((name, path.read_text(encoding="utf-8")))
    else:
        sources.append(("<stdin>", sys.stdin.read()))

    findings: list[dict] = []
    for name, text in sources:
        findings.extend(lint_commit(text, name) if args.commit else lint(text, name))

    if args.strict:
        for f in findings:
            f["level"] = "error"
    errors = sum(1 for f in findings if f["level"] == "error")
    warnings = len(findings) - errors

    for f in findings:
        if args.json:
            print(json.dumps(f))
            continue
        tag = "warning: " if f["level"] == "warning" else ""
        print(f"{f['file']}:{f['line']}: {tag}{f['rule']}: {f['message']}")
        if f["text"]:
            print(f"    | {f['text']}")
    if not args.json:
        def plural(n: int, word: str) -> str:
            return f"{n} {word}{'' if n == 1 else 's'}"
        summary = plural(errors, "finding")
        if warnings:
            summary += f", {plural(warnings, 'warning')}"
        print(f"{summary} in {plural(len(sources), 'file')}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
