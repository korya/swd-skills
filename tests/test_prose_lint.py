"""Rule-by-rule tests for scripts/prose-lint.py.

Stdlib only, like the linter. Each test feeds a small Markdown fragment and asserts which
rules fire, so a change to the Markdown handling cannot silently mute a rule.
"""

from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path

LINT = Path(__file__).resolve().parents[1] / "scripts" / "prose-lint.py"
spec = importlib.util.spec_from_file_location("prose_lint", LINT)
prose_lint = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(prose_lint)


def words(n: int) -> str:
    return " ".join(f"w{i}" for i in range(n))


def rules(text: str) -> list[str]:
    return [f["rule"] for f in prose_lint.lint(text, "t.md")]


def levels(text: str) -> list[tuple[str, str]]:
    return [(f["rule"], f["level"]) for f in prose_lint.lint(text, "t.md")]


class SentenceRules(unittest.TestCase):
    def test_clean_text_passes(self):
        self.assertEqual(rules("Short claim. Then a detail.\n\nAnother paragraph."), [])

    def test_long_sentence_fires_past_cap(self):
        text = f"Lead here. {words(prose_lint.MAX_SENTENCE + 1)}."
        self.assertEqual(rules(text), ["long-sentence"])

    def test_sentence_at_cap_passes(self):
        text = f"Lead here. {words(prose_lint.MAX_SENTENCE)}."
        self.assertEqual(rules(text), [])

    def test_long_lead_fires_on_first_sentence_only(self):
        text = f"{words(prose_lint.MAX_LEAD + 1)}. Short detail."
        self.assertEqual(rules(text), ["long-lead"])

    def test_lead_between_caps_is_lead_not_sentence(self):
        text = f"{words(prose_lint.MAX_SENTENCE)}. Detail."
        self.assertEqual(rules(text), ["long-lead"])

    def test_wrapped_sentence_counts_once(self):
        text = "This sentence wraps across\nthree source lines but is\nstill one sentence."
        self.assertEqual(rules(text), [])

    def test_long_paragraph(self):
        text = " ".join("Short one." for _ in range(prose_lint.MAX_PARAGRAPH + 1))
        self.assertEqual(rules(text), ["long-paragraph"])

    def test_abbreviation_does_not_end_sentence(self):
        text = f"Use git vs. {words(prose_lint.MAX_LEAD - 3)} fine."
        self.assertEqual(rules(text), ["long-lead"])  # one sentence, not two short ones


class TeaserLead(unittest.TestCase):
    def test_count_of_unnamed_things_is_flagged(self):
        for lead in ("Two things went wrong.", "Two designs caused this.",
                     "Two principles drive the design.", "Several factors compound here."):
            self.assertEqual(rules(lead + " Detail follows."), ["teaser-lead"], lead)

    def test_claim_with_a_count_passes(self):
        self.assertEqual(rules("Three staging tenants burst 100 sends per second. Detail."), [])
        self.assertEqual(rules("Two retries at one second apart were not enough. Detail."), [])

    def test_only_the_lead_is_checked(self):
        self.assertEqual(rules("The sender lost messages. Two things went wrong."), [])

    def test_lead_ending_on_unnamed_count_is_flagged(self):
        for lead in ("The plan stands on two facts.", "The goal has two parts.",
                     "I tried to disprove the root cause with three questions."):
            self.assertEqual(rules(lead + " Detail follows."), ["teaser-lead"], lead)
        caption = "The requested patch has three problems:\n\n- one\n- two\n- three"
        self.assertEqual(rules(caption), ["teaser-lead"])

    def test_method_without_result_is_flagged(self):
        self.assertEqual(rules("I tried to falsify the root cause. Detail."), ["teaser-lead"])

    def test_method_with_result_passes(self):
        self.assertEqual(rules("I tried to disprove the root cause, and it held. Detail."), [])
        self.assertEqual(rules("We tried three fixes and all failed. Detail."), [])

    def test_pointer_is_flagged(self):
        for lead in ("The table shows the staging load test.",
                     "The alternatives considered were the following."):
            self.assertEqual(rules(lead + " Detail follows."), ["teaser-lead"], lead)

    def test_count_inside_a_claim_passes(self):
        for lead in ("The second commit adds two tests.",
                     "The plan stands on two facts, and experiments confirmed both.",
                     "A fix at link 5 prevents every sibling below.",
                     "The API changes like this:"):
            self.assertEqual(rules(lead + " Detail follows."), [], lead)


class PunctuationRules(unittest.TestCase):
    def test_semicolon(self):
        self.assertEqual(rules("One clause; another."), ["semicolon"])

    def test_em_dash_and_spaced_double_hyphen(self):
        self.assertEqual(rules("A thing — another.\n\nA thing -- another."), ["dash", "dash"])

    def test_spaced_en_dash_only(self):
        self.assertEqual(rules("Pages 3–4 are fine.\n\nBut this – is not."), ["dash"])

    def test_hyphen_in_word_is_fine(self):
        self.assertEqual(rules("A well-known case-insensitive match."), [])


class MarkdownSkips(unittest.TestCase):
    def test_fenced_code_is_skipped(self):
        text = "```\nfoo; bar — baz " + words(40) + "\n```\n"
        self.assertEqual(rules(text), [])

    def test_inline_code_is_masked(self):
        self.assertEqual(rules("Run `a; b — c`. Done."), [])

    def test_link_at_sentence_end_keeps_the_boundary(self):
        text = ("The catalog cap is tracked in issue ([#10](https://x.y/issues/10)). "
                "This second sentence is long enough to push the pair over twenty-five words combined.")
        self.assertNotIn("long-sentence", rules(text))

    def test_url_is_masked(self):
        self.assertEqual(rules("See https://example.test/a;b—c for it."), [])

    def test_headings_tables_quotes_html_are_skipped(self):
        text = (
            "# Heading; with — dash\n\n"
            "| a; b | c — d |\n|---|---|\n| e; f | g |\n\n"
            "> quoted; text — here\n\n"
            "<div>html; — </div>\n"
        )
        self.assertEqual(rules(text), [])

    def test_front_matter_is_skipped(self):
        text = "---\nname: x\ndescription: a; b — c\n---\n\nBody is fine."
        self.assertEqual(rules(text), [])

    def test_list_items_get_sentence_rule_not_lead_rule(self):
        item = f"- {words(prose_lint.MAX_LEAD + 1)}.\n"
        self.assertEqual(rules(item), [])
        item = f"- {words(prose_lint.MAX_SENTENCE + 1)}.\n"
        self.assertEqual(rules(item), ["long-sentence"])

    def test_list_item_continuation_joins(self):
        text = "- This item wraps\n  onto a second line.\n- Next item."
        self.assertEqual(rules(text), [])

    def test_image_line_is_skipped(self):
        self.assertEqual(rules("![alt; text — here](x.png)\n"), [])


class CommitMode(unittest.TestCase):
    def commit(self, text: str) -> list[str]:
        return [f["rule"] for f in prose_lint.lint_commit(text, "msg")]

    def test_good_message_passes(self):
        msg = "feat(auth): Redirect to login on 401\n\nPreviously X. Now Y.\n\nCo-Authored-By: Bot <b@x.test>\n"
        self.assertEqual(self.commit(msg), [])

    def test_subject_too_long(self):
        msg = "feat(auth): " + "A" + "x" * 70 + "\n\nBody."
        self.assertEqual(self.commit(msg), ["subject-length"])

    def test_subject_format_and_period(self):
        self.assertEqual(self.commit("added stuff.\n\nBody."), ["subject-format", "subject-period"])
        self.assertEqual(self.commit("feat: lowercase subject\n"), ["subject-format"])
        self.assertEqual(self.commit("feat(api)!: Breaking change\n"), [])

    def test_missing_blank_line(self):
        self.assertEqual(self.commit("fix: Thing\nBody right away."), ["subject-blank-line"])

    def test_body_prose_is_linted_with_offset(self):
        found = prose_lint.lint_commit("fix: Thing\n\nFine lead.\n\nOne; two.", "msg")
        self.assertEqual([(f["line"], f["rule"]) for f in found], [(5, "semicolon")])

    def test_trailers_are_skipped(self):
        msg = "fix: Thing\n\nFine.\n\nSigned-off-by: Someone; Else <x@y.test>\nCo-Authored-By: A — B <a@b.test>\n"
        self.assertEqual(self.commit(msg), [])


class Reporting(unittest.TestCase):
    def test_line_numbers_point_at_sentence_start(self):
        text = "Fine lead.\n\nFine lead. " + words(30) + "."
        found = prose_lint.lint(text, "t.md")
        self.assertEqual([(f["line"], f["rule"]) for f in found], [(3, "long-sentence")])

class Tiers(unittest.TestCase):
    """Between the target and the limit a length rule warns. Past the limit it fails."""

    def test_sentence_tiers(self):
        over_target = f"Lead here. {words(prose_lint.MAX_SENTENCE + 1)}."
        at_limit = f"Lead here. {words(prose_lint.HARD_SENTENCE)}."
        over_limit = f"Lead here. {words(prose_lint.HARD_SENTENCE + 1)}."
        self.assertEqual(levels(over_target), [("long-sentence", "warning")])
        self.assertEqual(levels(at_limit), [("long-sentence", "warning")])
        self.assertEqual(levels(over_limit), [("long-sentence", "error")])

    def test_lead_tiers(self):
        self.assertEqual(levels(f"{words(prose_lint.MAX_LEAD + 1)}. Detail."),
                         [("long-lead", "warning")])
        self.assertEqual(levels(f"{words(prose_lint.HARD_LEAD)}. Detail."),
                         [("long-lead", "warning")])
        self.assertEqual(levels(f"{words(prose_lint.HARD_LEAD + 1)}. Detail."),
                         [("long-lead", "error")])

    def test_paragraph_tiers(self):
        def paragraph(n):
            return " ".join("Short one." for _ in range(n))
        self.assertEqual(levels(paragraph(prose_lint.MAX_PARAGRAPH + 1)),
                         [("long-paragraph", "warning")])
        self.assertEqual(levels(paragraph(prose_lint.HARD_PARAGRAPH)),
                         [("long-paragraph", "warning")])
        self.assertEqual(levels(paragraph(prose_lint.HARD_PARAGRAPH + 1)),
                         [("long-paragraph", "error")])

    def test_other_rules_have_no_warning_tier(self):
        self.assertEqual(levels("One clause; another clause."), [("semicolon", "error")])
        self.assertEqual(levels("One clause \u2014 another clause."), [("dash", "error")])
        self.assertEqual(levels("Two things went wrong."), [("teaser-lead", "error")])

    def test_messages_name_the_target_and_the_limit(self):
        (warned,) = prose_lint.lint(f"Lead here. {words(27)}.", "t.md")
        self.assertEqual(warned["message"], "Sentence has 27 words (target 25, max 30).")
        (failed,) = prose_lint.lint(f"Lead here. {words(31)}.", "t.md")
        self.assertEqual(failed["message"], "Sentence has 31 words (max 30). Split it.")


class QuotedText(unittest.TestCase):
    """Each result carries the text it is about, so the author need not open the file."""

    def test_sentence_is_quoted_whole_with_its_code_spans(self):
        text = f"Lead here. Run `git status` then {words(30)}\nand stop."
        (f,) = prose_lint.lint(text, "t.md")
        self.assertTrue(f["text"].startswith("Run `git status` then w0 "))
        self.assertTrue(f["text"].endswith("w29 and stop."))

    def test_paragraph_is_quoted_by_its_lead(self):
        text = "The lead claim. " + " ".join("Short one." for _ in range(9))
        (f,) = prose_lint.lint(text, "t.md")
        self.assertEqual((f["rule"], f["text"]), ("long-paragraph", "The lead claim."))

    def test_semicolon_and_dash_quote_the_line(self):
        (f,) = prose_lint.lint("Fine line.\nOne clause; another clause.", "t.md")
        self.assertEqual(f["text"], "One clause; another clause.")

    def test_list_item_is_quoted_without_its_marker(self):
        (f,) = prose_lint.lint(f"- {words(31)}.\n", "t.md")
        self.assertEqual(f["text"], words(31) + ".")


class ExitCodes(unittest.TestCase):
    def run_main(self, text: str, *flags: str) -> tuple[int, str]:
        import contextlib
        import io
        import tempfile
        with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False) as fh:
            fh.write(text)
        self.addCleanup(Path(fh.name).unlink)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = prose_lint.main([*flags, fh.name])
        return code, out.getvalue()

    def test_warnings_alone_pass(self):
        code, out = self.run_main(f"Lead here. {words(27)}.")
        self.assertEqual(code, 0)
        self.assertIn(": warning: long-sentence: ", out)
        self.assertIn("\n    | w0 w1 ", out)
        self.assertTrue(out.rstrip().endswith("0 findings, 1 warning in 1 file"))

    def test_a_finding_fails(self):
        code, out = self.run_main(f"Lead here. {words(31)}.")
        self.assertEqual(code, 1)
        self.assertNotIn("warning", out)
        self.assertTrue(out.rstrip().endswith("1 finding in 1 file"))

    def test_strict_fails_on_a_warning(self):
        code, out = self.run_main(f"Lead here. {words(27)}.", "--strict")
        self.assertEqual(code, 1)
        self.assertNotIn("warning", out)

    def test_clean_text_reports_no_warnings(self):
        code, out = self.run_main("Short claim. Then a detail.")
        self.assertEqual((code, out.strip()), (0, "0 findings in 1 file"))

    def test_json_carries_level_and_text(self):
        import json
        code, out = self.run_main(f"Lead here. {words(27)}.", "--json")
        (row,) = [json.loads(line) for line in out.splitlines()]
        self.assertEqual((code, row["level"], row["rule"]), (0, "warning", "long-sentence"))
        self.assertTrue(row["text"].startswith("w0 w1"))


if __name__ == "__main__":
    unittest.main()
