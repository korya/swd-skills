"""Run the Git examples from the skills against a temporary file-only remote."""

import os
from pathlib import Path
import re
import subprocess
import tempfile
import unittest


SKILLS = Path(__file__).resolve().parents[1] / "skills"


def commands(path):
    return re.findall(r"^```bash\n(.*?)^```", (SKILLS / path).read_text(), re.M | re.S)


class WorkflowGit(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name)
        self.env = dict(
            PATH=os.environ["PATH"], HOME=tmp.name, LC_ALL="C", GIT_ALLOW_PROTOCOL="file",
            GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
            GIT_AUTHOR_NAME="Test", GIT_COMMITTER_NAME="Test",
            GIT_AUTHOR_EMAIL="test@example.invalid", GIT_COMMITTER_EMAIL="test@example.invalid",
            REMOTE="origin", REF="refs/heads/topic",
        )
        self.git("init", "-b", "topic")
        self.git("init", "--bare", "remote.git")
        self.git("remote", "add", "origin", str(self.repo / "remote.git"))
        self.git("commit", "--allow-empty", "-m", "original")
        self.git("push", "-u", "origin", "topic")
        self.old = self.tip()
        self.capture, self.push, self.undo = commands("rebase/references/push.md")

    def run_command(self, *args, reject=False):
        p = subprocess.run(args, env=self.env, cwd=self.repo, text=True,
                           capture_output=True, stdin=subprocess.DEVNULL)
        if reject:
            self.assertNotEqual(p.returncode, 0, args)
            self.assertIn("stale info", p.stderr)
        else:
            self.assertEqual(p.returncode, 0, p.stderr)
        return p.stdout.strip()

    def git(self, *args):
        return self.run_command("git", *args)

    def tip(self):
        return self.git("--git-dir=remote.git", "rev-parse", "refs/heads/topic")

    def advance_remote(self):
        # A peer updates the branch and an editor refreshes our remote-tracking ref.
        remote = ("--git-dir=remote.git",)
        peer = self.git(*remote, "commit-tree", "topic^{tree}", "-p", "topic", "-m", "peer")
        self.git(*remote, "update-ref", "refs/heads/topic", peer)
        self.git("fetch", "origin")
        return peer

    def rewrite(self):
        self.env["OLD"] = self.run_command("bash", "-ec", self.capture + 'echo "$OLD"')
        self.assertEqual(self.env["OLD"], self.old)
        self.git("commit", "--amend", "--allow-empty", "-m", "rewritten")
        self.env["NEW"] = self.git("rev-parse", "HEAD")

    def test_preflight_rejects_remote_work_missing_from_branch(self):
        peer = self.advance_remote()
        result = subprocess.run(["bash", "-ec", self.capture], cwd=self.repo,
                                env=self.env, capture_output=True)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(self.tip(), peer)

    def test_push_preserves_new_remote_commit_after_fetch(self):
        self.rewrite()
        peer = self.advance_remote()
        self.run_command("bash", "-ec", self.push, reject=True)
        self.assertEqual(self.tip(), peer)

    def test_missing_push_source_cannot_delete_the_branch(self):
        self.env.update(OLD=self.old, NEW="")
        result = subprocess.run(["bash", "-ec", self.push], cwd=self.repo,
                                env=self.env, capture_output=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.tip(), self.old)

    def test_rollback_requires_the_published_commit(self):
        self.rewrite()
        self.run_command("bash", "-ec", self.push)
        self.assertEqual(self.tip(), self.env["NEW"])
        self.run_command("bash", "-ec", self.undo)
        self.assertEqual(self.tip(), self.old)
        self.run_command("bash", "-ec", self.push)
        peer = self.advance_remote()
        self.run_command("bash", "-ec", self.undo, reject=True)
        self.assertEqual(self.tip(), peer)

    def test_cleanup_only_deletes_the_merged_head(self):
        delete, = commands("next/references/inventory.md")
        self.env["MERGED"] = self.old
        self.run_command("bash", "-ec", delete)
        self.assertEqual(self.git("ls-remote", "--heads", "origin", "refs/heads/topic"), "")

    def test_cleanup_preserves_reused_branch(self):
        delete, = commands("next/references/inventory.md")
        self.env["MERGED"] = self.old
        peer = self.advance_remote()
        self.run_command("bash", "-ec", delete, reject=True)
        self.assertEqual(self.tip(), peer)
