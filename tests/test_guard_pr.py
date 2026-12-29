"""Tests for hooks/guard-pr.py, the guard that refuses a bare `gh pr create`.

Each test builds throwaway repositories and runs the hook as Claude Code does: the
tool call as JSON on stdin, the decision as JSON on stdout. The worktree and
second-repository cases are the ones the guard got wrong up to 1.5.0.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

HOOK = Path(__file__).resolve().parents[1] / "hooks" / "guard-pr.py"

GIT_ENV = {
    **os.environ,
    "GIT_AUTHOR_NAME": "t",
    "GIT_AUTHOR_EMAIL": "t@example.com",
    "GIT_COMMITTER_NAME": "t",
    "GIT_COMMITTER_EMAIL": "t@example.com",
    "GIT_CONFIG_GLOBAL": os.devnull,
    "GIT_CONFIG_SYSTEM": os.devnull,
}


def git(cwd: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-C", str(cwd), *args], capture_output=True, text=True, check=True, env=GIT_ENV
    ).stdout.strip()


def make_repo(path: Path) -> Path:
    path.mkdir(parents=True)
    git(path, "init", "-q", "-b", "master")
    git(path, "commit", "-q", "--allow-empty", "-m", "root")
    return path


def skill_touch(directory: Path) -> Path:
    """Set the marker the way /submit phase 0 does, from `directory`."""
    common = git(directory, "rev-parse", "--git-common-dir")
    marker = (directory / common).resolve() / "swd-submit"
    marker.touch()
    return marker


def run_hook(command: str, cwd: Path, home: Path | None = None) -> bool:
    """True when the hook denies the command."""
    env = dict(GIT_ENV)
    if home is not None:
        env["HOME"] = str(home)
    out = subprocess.run(
        [sys.executable, str(HOOK)],
        input=json.dumps({"tool_input": {"command": command}, "cwd": str(cwd)}),
        capture_output=True,
        text=True,
        check=True,
        env=env,
    ).stdout
    if not out.strip():
        return False
    decision = json.loads(out)["hookSpecificOutput"]
    assert decision["hookEventName"] == "PreToolUse"
    return decision["permissionDecision"] == "deny"


class GuardCase(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.repo = make_repo(self.root / "repo")
        self.other = make_repo(self.root / "other")
        self.worktree = self.root / "repo-wt"
        git(self.repo, "worktree", "add", "-q", "-b", "feature", str(self.worktree))

    # --- commands the guard ignores ---------------------------------------

    def test_other_commands_pass(self) -> None:
        self.assertFalse(run_hook("git status && gh pr view 3", self.repo))
        self.assertFalse(run_hook("echo gh pr created", self.repo))

    def test_outside_a_repository_passes(self) -> None:
        self.assertFalse(run_hook("gh pr create --draft", self.root))

    def test_bypass_prefix_passes(self) -> None:
        self.assertFalse(run_hook("SWD_SUBMIT_BYPASS=1 gh pr create --draft", self.repo))

    def test_heredoc_body_is_not_a_command(self) -> None:
        # A file written through a heredoc may quote the command. Writing it opens no PR.
        for opener in ("<<'EOF'", "<<EOF", '<<"EOF"', "<<-EOF"):
            command = f"cat > notes.md {opener}\nRun gh pr create --draft later.\nEOF\nls"
            self.assertFalse(run_hook(command, self.repo), opener)

    def test_create_after_a_heredoc_is_still_guarded(self) -> None:
        command = "cat > body.md <<'EOF'\nSome text.\nEOF\ngh pr create --draft --body-file body.md"
        self.assertTrue(run_hook(command, self.repo))
        skill_touch(self.repo)
        self.assertFalse(run_hook(command, self.repo))

    def test_heredoc_fed_to_a_shell_is_still_guarded(self) -> None:
        for shell in ("bash", "sh -e", "zsh"):
            command = f"{shell} <<'EOF'\ngh pr create --draft\nEOF"
            self.assertTrue(run_hook(command, self.repo), shell)

    def test_here_string_swallows_nothing(self) -> None:
        self.assertTrue(run_hook('cat <<<"note"\ngh pr create --draft', self.repo))

    # --- the plain checkout -----------------------------------------------

    def test_no_marker_is_denied(self) -> None:
        self.assertTrue(run_hook("gh pr create --draft", self.repo))
        self.assertTrue(run_hook("git push -u origin x && gh pr create --draft", self.repo))

    def test_fresh_marker_passes(self) -> None:
        skill_touch(self.repo)
        self.assertFalse(run_hook("gh pr create --draft", self.repo))

    def test_stale_marker_is_denied(self) -> None:
        marker = skill_touch(self.repo)
        old = time.time() - 5 * 3600
        os.utime(marker, (old, old))
        self.assertTrue(run_hook("gh pr create --draft", self.repo))

    # --- worktrees of one repository ----------------------------------------

    def test_marker_set_in_worktree_passes_from_main_checkout(self) -> None:
        # The session sits in the main checkout. /submit and the PR run in the worktree.
        skill_touch(self.worktree)
        self.assertFalse(run_hook(f"cd {self.worktree} && gh pr create --draft", self.repo))

    def test_marker_set_in_worktree_passes_from_the_worktree(self) -> None:
        skill_touch(self.worktree)
        self.assertFalse(run_hook("gh pr create --draft", self.worktree))

    def test_marker_set_in_main_checkout_passes_from_worktree(self) -> None:
        skill_touch(self.repo)
        self.assertFalse(run_hook("gh pr create --draft", self.worktree))

    def test_legacy_marker_in_worktree_git_dir_passes(self) -> None:
        # Versions up to 1.5.0 wrote `$(git rev-parse --git-dir)/swd-submit`.
        legacy = Path(git(self.worktree, "rev-parse", "--absolute-git-dir")) / "swd-submit"
        legacy.touch()
        self.assertFalse(run_hook(f"cd {self.worktree} && gh pr create --draft", self.repo))

    # --- a second repository ------------------------------------------------

    def test_marker_in_the_target_repository_passes(self) -> None:
        skill_touch(self.other)
        self.assertFalse(run_hook(f'cd "{self.other}" && gh pr create --draft', self.repo))

    def test_marker_in_the_session_repository_does_not_cover_another(self) -> None:
        skill_touch(self.repo)
        self.assertTrue(run_hook(f"cd {self.other} && gh pr create --draft", self.repo))

    def test_no_marker_in_target_is_denied(self) -> None:
        self.assertTrue(run_hook(f"cd {self.other}; gh pr create --draft", self.repo))

    # --- how the directory is read --------------------------------------------

    def test_relative_and_chained_cd(self) -> None:
        skill_touch(self.other)
        self.assertFalse(run_hook("cd .. && cd other && gh pr create --draft", self.repo))
        self.assertFalse(run_hook("cd ../other\ngh pr create --draft", self.repo))

    def test_home_is_expanded(self) -> None:
        skill_touch(self.other)
        for command in ("cd ~/other && gh pr create", 'cd "$HOME/other" && gh pr create'):
            self.assertFalse(run_hook(command, self.repo, home=self.root), command)

    def test_cd_after_the_create_is_ignored(self) -> None:
        skill_touch(self.other)
        self.assertTrue(run_hook(f"gh pr create --draft && cd {self.other}", self.repo))

    def test_unreadable_cd_falls_back_to_the_session_directory(self) -> None:
        skill_touch(self.other)
        self.assertTrue(run_hook('cd "$W" && gh pr create --draft', self.repo))
        skill_touch(self.repo)
        self.assertFalse(run_hook('cd "$W" && gh pr create --draft', self.repo))

    def test_cd_outside_any_repository_does_not_lift_the_guard(self) -> None:
        self.assertTrue(run_hook(f"cd {self.root} && gh pr create -R o/r --draft", self.repo))


if __name__ == "__main__":
    unittest.main()
