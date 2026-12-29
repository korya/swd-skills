#!/usr/bin/env python3
"""Print every place in a repository that a document cites, in one pass.

A cold reader opens each file a plan or a spec cites, one read at a time. This script does
those reads at once: it finds each `path:line` or `path:line-line` in the document and
prints those lines with a little context. A cited file that does not exist, or a line past
the end of its file, is reported as such, which is a finding by itself.

Usage:
    cite-dump.py DOCUMENT REPOSITORY

Stdlib only. Heuristics, not a parser: a citation is a path with a file extension that is
followed by a colon and a line number. Paths without a line number are listed at the end
as present or missing. A document often shortens a path after its first mention. A short
path that matches exactly one file in the repository is resolved to that file.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

CONTEXT = 2
MAX_SPAN = 60
CITE = re.compile(r"(?<![\w/.-])((?:[\w.-]+/)*[\w.-]+\.[A-Za-z]{1,6}):(\d+)(?:\s*[-–]\s*(\d+))?")
BARE = re.compile(r"`((?:[\w.-]+/)+[\w.-]+\.[A-Za-z]{1,6}|[\w-]+\.(?:md|py|toml|json|ya?ml|cfg|txt|sh))`")


def resolve(repo: Path, path: str, files: list[str]) -> tuple[Path | None, str]:
    """The file a cited path means, and a note when the path was shortened or ambiguous."""
    if (repo / path).is_file():
        return repo / path, ""
    matches = [f for f in files if f == path or f.endswith("/" + path)]
    if len(matches) == 1:
        return repo / matches[0], f"    (resolved to {matches[0]})"
    if matches:
        return None, "    AMBIGUOUS: " + ", ".join(matches)
    return None, "    MISSING: no such file in the repository"


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__.split("\n\n")[0], file=sys.stderr)
        print("usage: cite-dump.py DOCUMENT REPOSITORY", file=sys.stderr)
        return 2
    document, repo = Path(argv[0]), Path(argv[1])
    text = document.read_text(encoding="utf-8")

    cites: dict[tuple[str, int, int], list[int]] = {}
    for lineno, line in enumerate(text.splitlines(), start=1):
        for match in CITE.finditer(line):
            path, first, last = match.group(1), int(match.group(2)), match.group(3)
            end = int(last) if last else first
            if end < first:
                first, end = end, first
            cites.setdefault((path, first, end), []).append(lineno)

    files = sorted(
        str(p.relative_to(repo)) for p in repo.rglob("*")
        if p.is_file() and ".git" not in p.relative_to(repo).parts
    )
    cited_paths = {path for path, _, _ in cites}
    for (path, first, end), where in sorted(cites.items()):
        doc_lines = ", ".join(str(n) for n in where)
        print(f"=== {path}:{first}" + (f"-{end}" if end != first else "")
              + f"   (cited at document line {doc_lines})")
        target, note = resolve(repo, path, files)
        if note:
            print(note)
        if target is None:
            continue
        lines = target.read_text(encoding="utf-8", errors="replace").splitlines()
        if first > len(lines):
            print(f"    OUT OF RANGE: the file has {len(lines)} lines")
            continue
        lo = max(1, first - CONTEXT)
        hi = min(len(lines), min(end, first + MAX_SPAN) + CONTEXT)
        for n in range(lo, hi + 1):
            mark = ">" if first <= n <= end else " "
            print(f"  {mark} {n:4d}  {lines[n - 1]}")
        if end > len(lines):
            print(f"    NOTE: the citation ends at line {end}, and the file has {len(lines)}")

    bare = sorted({m.group(1) for m in BARE.finditer(text)} - cited_paths)
    if bare:
        print("=== files named without a line")
        for path in bare:
            target, note = resolve(repo, path, files)
            state = "MISSING" if target is None and "MISSING" in note else (
                "AMBIGUOUS" if target is None else "present")
            print(f"    {state:9s} {path}" + (f"  {note.strip()}" if target is not None and note else ""))
    print(f"{len(cites)} citations with a line, {len(bare)} files named without one")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
