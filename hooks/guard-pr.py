#!/usr/bin/env python3
"""PreToolUse guard: a pull request is opened through /submit, never by hand.

The skill's description says the same thing, and an agent that knows the
`gh pr create` pattern will skip it anyway — six PRs in a row, once. This is
the boundary the description cannot be: the skill leaves a marker in the
repository at phase 0 and removes it at phase 6, and a bare `gh pr create`
without a fresh marker is refused with the instruction to invoke the skill.
Nothing else is touched.

Where the marker lives. The skill writes it to the repository's common git
directory (`git rev-parse --git-common-dir`), which every worktree of that
repository shares. The guard looks in the repository the command runs in:
the directory of a literal `cd <dir>` that precedes `gh pr create`, else the
session's directory. An agent in one checkout that opens the PR from a
worktree, or from a second repository, is therefore not refused. The guard
also accepts a marker in the worktree's own git directory, where versions up
to 1.5.0 wrote it.

A `cd` whose target the guard cannot read, such as `cd "$W"`, falls back to
the session's directory. The refusal says so.

Escape hatch for a human who means it: prefix the command with
`SWD_SUBMIT_BYPASS=1`. It is a token in the command text, so it shows in the
transcript.

Python rather than bash+jq: python3 is on every machine this plugin installs
on, jq is not. The hook's JSON arrives on stdin; the deny decision leaves on
stdout (exit 0 with hookSpecificOutput, per the hooks reference).
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time

FRESH_SECONDS = 4 * 3600
MARKER = "swd-submit"

REASON = (
    "Pull requests are opened through the /submit skill (swd:submit), never with "
    "`gh pr create` by hand: the skill owns the PR body, the mandatory screenshots "
    "for anything rendered, and the CI gate. Invoke /submit now — its phase 0 sets "
    "the marker this guard checks. The guard reads the marker from the repository "
    "the command runs in: the directory of a literal `cd <dir> &&` before "
    "`gh pr create`, else the session's directory. If /submit is already running, "
    "name that directory literally instead of through a variable. A human who means "
    "to bypass it prefixes the command with SWD_SUBMIT_BYPASS=1."
)

PR_CREATE = re.compile(r"(^|[;&|\s])gh\s+pr\s+create\b")
BYPASS = re.compile(r"(^|[;&|\s])SWD_SUBMIT_BYPASS=1\s")
# A `cd` at the start of a command, after `;`, `&&`, `||`, `|`, `(` or a newline.
CD = re.compile(r"""(?:^|[;&|(\n])\s*cd\s+(?:--\s+)?(?:"([^"]*)"|'([^']*)'|([^\s;&|)]+))""")


# `<<EOF`, `<<-EOF`, `<<'EOF'`, `<<"EOF"`. Not the here-string `<<<`.
HEREDOC = re.compile(r"(?<!<)<<(?!<)-?\s*(['\"]?)([A-Za-z_][A-Za-z0-9_]*)\1")
# A heredoc fed to a shell is a script, so its body stays in view.
SHELL_STDIN = re.compile(r"(^|[;&|(\s])(?:ba|z|da|k)?sh\b[^|;&]*$")


def strip_heredocs(cmd: str) -> str:
    """Drop heredoc bodies: text written to a file is not a command.

    A test file or a note that quotes `gh pr create` must not trip the guard. The
    line that opens the heredoc stays, so a real command on it is still seen. A body
    fed to a shell (`bash <<EOF`) is kept, because the shell runs it.
    """
    kept = []
    closer = None
    for line in cmd.split("\n"):
        if closer is not None:
            if line.strip() == closer:
                closer = None
            continue
        kept.append(line)
        opener = HEREDOC.search(line)
        if opener and not SHELL_STDIN.search(line[: opener.start()]):
            closer = opener.group(2)
    return "\n".join(kept)


def effective_dir(cmd_before: str, cwd: str) -> str:
    """The directory `gh pr create` runs in, following each literal `cd` before it.

    A target the guard cannot read (a shell variable other than $HOME, a command
    substitution) resets the answer to `cwd`: a guess would point at the wrong repo.
    """
    current = cwd
    for match in CD.finditer(cmd_before):
        double, single, bare = match.groups()
        target = double if double is not None else single if single is not None else bare
        if single is None:
            target = target.replace("${HOME}", "~").replace("$HOME", "~")
        if target == "~" or target.startswith("~/"):
            target = os.path.expanduser(target)
        if not target or (single is None and re.search(r"[$`]", target)) or target == "-":
            current = cwd
            continue
        current = os.path.normpath(os.path.join(current, target))
    return current


def git_dirs(directory: str) -> list[str]:
    """The common git dir of `directory`'s repository, then its own git dir."""
    found = []
    for flag in ("--git-common-dir", "--absolute-git-dir"):
        try:
            out = subprocess.run(
                ["git", "-C", directory, "rev-parse", flag],
                capture_output=True,
                text=True,
                check=True,
            ).stdout.strip()
        except Exception:
            continue
        path = os.path.normpath(os.path.join(directory, out))
        if path not in found:
            found.append(path)
    return found


def fresh_marker(git_dir: str) -> bool:
    try:
        return (time.time() - os.stat(os.path.join(git_dir, MARKER)).st_mtime) < FRESH_SECONDS
    except OSError:
        return False


def main() -> int:
    try:
        data = json.load(sys.stdin)
    except Exception:
        return 0

    cmd = strip_heredocs(str((data.get("tool_input") or {}).get("command") or ""))
    create = PR_CREATE.search(cmd)
    if not create:
        return 0
    if BYPASS.search(cmd):
        return 0

    cwd = data.get("cwd") or os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()
    # A target outside any repository (`cd /tmp && gh pr create -R ...`) does not lift
    # the guard: fall back to the session's repository.
    dirs = git_dirs(effective_dir(cmd[: create.start() + 1], cwd)) or git_dirs(cwd)
    if not dirs:
        # Not a git repo, or no git: nothing to guard.
        return 0
    if any(fresh_marker(d) for d in dirs):
        return 0

    print(
        json.dumps(
            {
                "hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "permissionDecision": "deny",
                    "permissionDecisionReason": REASON,
                }
            }
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
