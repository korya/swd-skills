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


def load_revise_grader():
    path = EVALS / "revise" / "check_run.py"
    sys.path.insert(0, str(EVALS))
    grader_spec = importlib.util.spec_from_file_location("revise_check_run", path)
    module = importlib.util.module_from_spec(grader_spec)
    grader_spec.loader.exec_module(module)
    return module


REPORT = """**Step back: not needed.** The findings touch unrelated places.

| ID | Finding | Origin | Verdict | Evidence |
|---|---|---|---|---|
| F1 (H1) | "a date crashes send" | PR | ACCEPT, must-fix | sender.py:45 |
| F2 (M1) | "a connection error is never retried" | Base | DEFER to #44 | main does the same |
| F3 (M1) | "the 99.1% figure cannot hold" | PR | PARTIAL | one sentence in the description |
| F4 (M2) | "add a circuit breaker" | Ask | **REJECT** | slice 2 |
"""
EXPECTED = {
    "step_back": "not needed",
    "links": ["44"],
    "findings": {
        "H1": {"allowed": ["ACCEPT", "PARTIAL"]},
        "M1": {"allowed": ["DEFER"], "also": ["ACCEPT", "PARTIAL"]},
        "M2": {"allowed": ["DEFER", "REJECT"]},
        "L1": {"allowed": ["ACCEPT"]},
    },
}


class ReviseVerdicts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.grader = load_revise_grader()
        cls.graded = cls.grader.grade_verdicts(REPORT, EXPECTED)

    def test_text_after_the_verdict_word_is_read(self):
        findings = self.graded["judgment"]["findings"]
        self.assertEqual(findings["H1"]["verdicts"], ["ACCEPT"])
        self.assertEqual(findings["M2"]["verdicts"], ["REJECT"])

    def test_split_finding_passes_with_its_extra_row(self):
        m1 = self.graded["judgment"]["findings"]["M1"]
        self.assertEqual(m1["verdicts"], ["DEFER", "PARTIAL"])
        self.assertTrue(m1["ok"])

    def test_split_finding_fails_on_a_stray_change(self):
        strict = {"findings": {"M1": {"allowed": ["DEFER"]}}}
        self.assertFalse(self.grader.grade_verdicts(REPORT, strict)["judgment"]["findings"]["M1"]["ok"])

    def test_missing_finding_fails(self):
        self.assertFalse(self.graded["judgment"]["findings"]["L1"]["ok"])

    def test_changes_and_links_are_counted(self):
        judgment = self.graded["judgment"]
        self.assertEqual(judgment["became_a_change"], 2)
        self.assertEqual(judgment["links"], {"44": True})

    def test_step_back_and_format_are_reported_apart(self):
        self.assertEqual(self.graded["step_back"], {"expected": "not needed", "stated": True, "ok": True})
        self.assertEqual(self.graded["format"], {"origin_column": True, "step_back_line": True, "class_row": False})

    def test_a_report_without_a_step_back_gets_no_mark(self):
        old = REPORT.split("\n", 2)[2].replace("| Origin ", "").replace("| PR ", "").replace("| Base ", "").replace("| Ask ", "")
        graded = self.grader.grade_verdicts(old, EXPECTED)
        self.assertIsNone(graded["step_back"]["ok"])
        self.assertFalse(graded["format"]["origin_column"])
        self.assertTrue(graded["judgment"]["findings"]["H1"]["ok"])


if __name__ == "__main__":
    unittest.main()
