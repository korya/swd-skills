"""Tests for the lint counts that the eval graders report.

The linter passes a text that only has warnings. A grader that counts a warning as a
finding fails a run the linter accepted, so the count reads each result's level.
"""

from __future__ import annotations

import importlib.util
import subprocess
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
EVALS = REPO / "evals"
LINT = REPO / "scripts" / "prose-lint.py"

spec = importlib.util.spec_from_file_location("lint_counts", EVALS / "lint_counts.py")
lint_counts_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lint_counts_module)
lint_counts = lint_counts_module.lint_counts

# 22 words: over the target of 20 and inside the limit of 25.
WARNED_LEAD = (
    "The sender loses about nine percent of all messages under a flaky gateway, "
    "and one tenant can spend a whole quota at once.\n"
)
FINDING = "The cache is cold; the first call is slow.\n"


def lint_json(text: str) -> str:
    run = subprocess.run([sys.executable, str(LINT), "--json"], input=text, capture_output=True, text=True)
    return run.stdout


class LintCounts(unittest.TestCase):
    def test_clean_text_has_no_results(self):
        self.assertEqual(lint_counts(lint_json("The cache is cold.\n")), {"findings": 0, "warnings": 0})

    def test_warning_is_not_a_finding(self):
        self.assertEqual(lint_counts(lint_json(WARNED_LEAD)), {"findings": 0, "warnings": 1})

    def test_finding_and_warning_are_counted_apart(self):
        self.assertEqual(lint_counts(lint_json(WARNED_LEAD + "\n" + FINDING)), {"findings": 1, "warnings": 1})

    def test_empty_output(self):
        self.assertEqual(lint_counts(""), {"findings": 0, "warnings": 0})


class Graders(unittest.TestCase):
    def test_every_grader_counts_lint_results_by_level(self):
        graders = [p for p in sorted(EVALS.glob("*/check_run.py")) if "prose-lint.py" in p.read_text()]
        self.assertGreaterEqual(len(graders), 7)
        for path in graders:
            with self.subTest(grader=path.parent.name):
                text = path.read_text()
                self.assertIn("lint_counts(", text)
                self.assertNotIn("stdout.splitlines() if", text)


if __name__ == "__main__":
    unittest.main()
