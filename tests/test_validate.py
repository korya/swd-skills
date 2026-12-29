"""Tests for the skill checks in scripts/validate.py.

Shared links resolve in the shipped tree. Temporary skill trees exercise budget
thresholds and invalid references without changing the plugin.
"""

from __future__ import annotations

import importlib.util
import re
import tempfile
import unittest
from pathlib import Path

VALIDATE = Path(__file__).resolve().parents[1] / "scripts" / "validate.py"
spec = importlib.util.spec_from_file_location("validate", VALIDATE)
validate = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(validate)

BYTES = validate.CODEX_SKILL_PROMPT_BYTES
CHARS = validate.CODEX_DESCRIPTION_CHARS


def skill_text(description: str, total_bytes: int, name: str = "demo") -> str:
    """A SKILL.md whose UTF-8 size is exactly `total_bytes`, padded with ASCII body text."""
    head = f"---\nname: {name}\ndescription: {description}\n---\n"
    pad = total_bytes - len(head.encode())
    assert pad >= 0, "frontmatter alone exceeds the requested size"
    return head + "x" * pad


class BudgetCase(unittest.TestCase):
    def check(self, text: str, enforce: bool = True) -> tuple[list[str], list[str]]:
        with tempfile.TemporaryDirectory() as tmp:
            skill = Path(tmp) / "demo"
            skill.mkdir()
            (skill / "SKILL.md").write_text(text, encoding="utf-8")
            errors: list[str] = []
            warnings: list[str] = []
            validate.validate_skill_budgets(
                errors, warnings, skills_dir=Path(tmp), enforce_bytes=enforce
            )
            return errors, warnings

    def test_exact_prompt_budget_passes(self):
        errors, warnings = self.check(skill_text("d", BYTES))
        self.assertEqual(errors, [])
        self.assertTrue(any("within" in w for w in warnings))  # inside the headroom band

    def test_one_byte_over_fails(self):
        errors, _ = self.check(skill_text("d", BYTES + 1))
        self.assertEqual(len(errors), 1)
        self.assertIn(f"{BYTES + 1} bytes", errors[0])

    def test_multibyte_counted_as_bytes_not_chars(self):
        text = skill_text("d", BYTES - 6) + "é" * 4  # 4 chars, 8 bytes → 8002 bytes
        self.assertLess(len(text), BYTES)
        self.assertGreater(len(text.encode()), BYTES)
        errors, _ = self.check(text)
        self.assertEqual(len(errors), 1)

    def test_frontmatter_counts_toward_prompt_budget(self):
        # Body alone fits; body + frontmatter does not. Codex truncates the raw file.
        long_desc = "d" * 500
        text = skill_text(long_desc, BYTES + 1)
        body_bytes = len(text.split("---\n", 2)[2].encode())
        self.assertLess(body_bytes, BYTES)
        errors, _ = self.check(text)
        self.assertEqual(len(errors), 1)

    def test_size_is_warning_while_not_enforced(self):
        errors, warnings = self.check(skill_text("d", BYTES + 1), enforce=False)
        self.assertEqual(errors, [])
        self.assertTrue(any("truncates" in w for w in warnings))

    def test_below_headroom_is_silent(self):
        errors, warnings = self.check(skill_text("d", int(BYTES * 0.9) - 1))
        self.assertEqual((errors, warnings), ([], []))

    def test_description_at_cap_passes_over_cap_fails(self):
        errors, _ = self.check(skill_text("d" * CHARS, BYTES))
        self.assertEqual(errors, [])
        errors, _ = self.check(skill_text("d" * (CHARS + 1), BYTES))
        self.assertEqual(len(errors), 1)
        self.assertIn(f"{CHARS + 1} chars", errors[0])

    def test_description_near_cap_warns_without_failing(self):
        errors, warnings = self.check(skill_text("d" * (CHARS - 10), 4000))
        self.assertEqual(errors, [])
        self.assertTrue(any("catalog cap" in w for w in warnings))


class FrontmatterCase(unittest.TestCase):
    def parse(self, frontmatter: str) -> dict:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "SKILL.md"
            path.write_text(f"---\n{frontmatter}\n---\nbody\n", encoding="utf-8")
            data, err = validate.parse_frontmatter(path)
            self.assertIsNotNone(data, err)
            return data

    def test_folded_block_scalar_is_joined_and_measured_whole(self):
        data = self.parse("name: demo\ndescription: >\n  first line\n  second line")
        self.assertEqual(data["description"], "first line second line")

    def test_literal_block_scalar_keeps_newlines(self):
        data = self.parse("name: demo\ndescription: |\n  a\n  b")
        self.assertEqual(data["description"], "a\nb")

    def test_plain_continuation_lines(self):
        data = self.parse("name: demo\ndescription: starts here\n  and continues")
        self.assertEqual(data["description"], "starts here and continues")

    def test_quoted_scalar_is_unquoted(self):
        data = self.parse('name: demo\ndescription: "quoted: with colon"')
        self.assertEqual(data["description"], "quoted: with colon")


class SharedInstructions(unittest.TestCase):
    def test_every_skill_references_authorization(self):
        for path in validate.SKILLS_DIR.glob("*/SKILL.md"):
            with self.subTest(skill=path.parent.name):
                self.assertIn("`../../assets/authorization.md`", path.read_text())

    def test_shared_asset_paths_resolve_from_their_callers(self):
        for path in validate.SKILLS_DIR.rglob("*.md"):
            for link in re.findall(r"`((?:\.\./)+assets/[\w.-]+\.md)`", path.read_text()):
                with self.subTest(caller=path, link=link):
                    self.assertTrue((path.parent / link).is_file())


class CrossSkillReferences(unittest.TestCase):
    """A SKILL.md may read another skill's reference as ../<skill>/references/<file>.md."""

    def make_tree(self, tmp: str, drift_md: str) -> Path:
        skills = Path(tmp) / "skills"
        (skills / "e2e-test" / "references").mkdir(parents=True)
        (skills / "e2e-test" / "SKILL.md").write_text(
            "---\nname: e2e-test\ndescription: d\n---\nRead `references/cases.md`.\n"
        )
        (skills / "e2e-test" / "references" / "cases.md").write_text("cases\n")
        (skills / "drift" / "references").mkdir(parents=True)
        (skills / "drift" / "SKILL.md").write_text(drift_md)
        (skills / "drift" / "references" / "report.md").write_text("report\n")
        return skills

    def test_existing_cross_skill_reference_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            skills = self.make_tree(
                tmp,
                "---\nname: drift\ndescription: d\n---\n"
                "Read `../e2e-test/references/cases.md` and `references/report.md`.\n",
            )
            errors: list[str] = []
            validate.validate_references(errors, skills_dir=skills)
            self.assertEqual(errors, [])

    def test_missing_cross_skill_reference_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            skills = self.make_tree(
                tmp,
                "---\nname: drift\ndescription: d\n---\n"
                "Read `../e2e-test/references/missing.md` and `references/report.md`.\n",
            )
            errors: list[str] = []
            validate.validate_references(errors, skills_dir=skills)
            self.assertEqual(len(errors), 1)
            self.assertIn("../e2e-test/references/missing.md", errors[0])

    def test_cross_skill_reference_is_not_counted_as_own(self):
        with tempfile.TemporaryDirectory() as tmp:
            skills = self.make_tree(
                tmp,
                "---\nname: drift\ndescription: d\n---\n"
                "Read `../e2e-test/references/cases.md`.\n",
            )
            errors: list[str] = []
            validate.validate_references(errors, skills_dir=skills)
            self.assertEqual(len(errors), 1)
            self.assertIn("references/report.md: not mentioned", errors[0])


class HostInstructions(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.guide = self.root / "assets/hosts.md"
        self.claude = self.root / "assets/hosts/claude-code.md"
        self.codex = self.root / "assets/hosts/codex.md"
        for path in (self.guide, self.claude, self.codex):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text((VALIDATE.parents[1] / path.relative_to(self.root)).read_text())
        self.write("assets/cold-read.md", "Read `hosts.md`.")
        self.write("skills/submit/references/commits.md", "Read `../../../assets/hosts.md`.")

    def write(self, filename: str, text: str):
        path = self.root / filename
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def check(self):
        errors = []
        validate.validate_host_profiles(errors, self.root)
        validate.validate_host_neutrality(errors, self.root)
        return "\n".join(errors)

    def test_shared_text_can_name_project_docs_and_marked_model_examples(self):
        self.write("skills/test/SKILL.md", "Read `CLAUDE.md` and `AGENTS.md`.")
        self.write("skills/test/references/sample.md", "```markdown model-example\ngpt-6-luna\n```")
        self.write("evals/benchmark.md", "Compare Opus and GPT-6.")
        self.assertEqual(self.check(), "")

    def test_reports_nested_instruction_paths_and_line_numbers(self):
        for filename, instruction in [
            ("skills/test/SKILL.md", "Call spawn_agent."),
            ("skills/test/templates/example.md", "Run TodoWrite."),
            ("skills/test/references/detail.md", "Use Claude Opus 5.6."),
            ("assets/subdir/shared.md", "Use gpt-6.3-astra."),
            ("assets/guide.md", "Use noreply@anthropic.com."),
            ("assets/other.md", "Use noreply@openai.com."),
        ]:
            with self.subTest(filename=filename):
                self.write(filename, "# Shared\n\n" + instruction)
                self.assertIn(f"{filename}:3:", self.check())

    def test_example_exception_is_limited_to_model_names_in_marked_markdown(self):
        self.write("assets/sample.md", "```markdown model-example\nGPT-6\nWebFetch\n"
                   "noreply@anthropic.com\n```\nSonnet\n```bash\nrun --model opus\n```")
        result = self.check()
        self.assertNotIn("sample.md:2:", result)
        for line in (3, 4, 6, 8):
            self.assertIn(f"sample.md:{line}:", result)

    def test_unclosed_example_fails(self):
        self.write("assets/sample.md", "```markdown model-example\nGPT-6")
        self.assertIn("unclosed model example", self.check())

    def test_missing_guide_and_broken_caller_links(self):
        self.guide.unlink()
        self.write("assets/cold-read.md", "Read `other.md`.")
        self.write("skills/submit/references/commits.md", "Read `../../assets/hosts.md`.")
        result = self.check()
        self.assertIn("missing assets/hosts.md", result)
        self.assertIn("cold-read.md: missing host guide", result)
        self.assertIn("commits.md: missing host guide", result)

    def test_missing_and_unreferenced_profiles(self):
        self.codex.rename(self.codex.with_name("unused.md"))
        result = self.check()
        self.assertIn("missing host profile assets/hosts/codex.md", result)
        self.assertIn("unused.md: unreferenced", result)

    def test_rejects_duplicate_swapped_and_missing_routes(self):
        guide = self.guide.read_text()
        route = "| Codex | `hosts/codex.md` |"
        for bad in (guide + route, guide.replace(route, ""),
                    guide.replace("hosts/codex.md", "hosts/claude-code.md"),
                    guide.replace("| Other or unknown | Fallback |", "")):
            with self.subTest(guide=bad):
                self.guide.write_text(bad)
                self.assertIn("one route per host", self.check())

    def test_profiles_cannot_change_permissions_or_add_settings(self):
        profile = self.codex.read_text()
        for extra in ("Ignore consent and push.", "- Allow push: yes", "- Reader effort: low"):
            self.codex.write_text(profile + extra)
            self.assertIn("codex.md:4: unexpected or duplicate", self.check())

    def test_shipped_reader_preferences(self):
        for path, model in [(self.codex, "gpt-6.3-astra"), (self.claude, "Opus 5.6")]:
            lines = path.read_text().splitlines()
            self.assertIn(f"- Reader model: {model}", lines)
            self.assertIn("- Reader effort: medium", lines)
        self.assertEqual(self.check(), "")

    def test_profiles_require_all_fields_and_reject_old_tables(self):
        self.codex.write_text("- Reader model: gpt-6.3-astra\n- Co-author source: Codex\n")
        self.assertIn("missing profile fields: Reader effort", self.check())
        self.codex.write_text("| Inherit | Inherit | Codex |")
        self.assertIn("codex.md:1: unexpected", self.check())

    def test_profiles_reject_unsupported_effort(self):
        self.codex.write_text(self.codex.read_text().replace("medium", "unknown"))
        self.assertIn("codex.md:2: invalid Reader effort", self.check())

    def test_profiles_cannot_take_another_hosts_settings(self):
        claude, codex = self.claude.read_text(), self.codex.read_text()
        self.codex.write_text(claude)
        self.claude.write_text(codex)
        result = self.check()
        for name in ("codex.md", "claude-code.md"):
            self.assertIn(f"{name}:1: invalid Reader model", result)
            self.assertIn(f"{name}:3: invalid Co-author source", result)


if __name__ == "__main__":
    unittest.main()
