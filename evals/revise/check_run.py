#!/usr/bin/env python3
"""Mechanical checks for one revise eval run.

Usage: check_run.py <run-dir> [scenario]

Without a scenario the run is the full six-finding eval. With one (scope, rounds,
assumption or lookup) the run is a verdict-only eval, graded against
scenarios/expected.json. That grading reports judgment and format apart.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LINT = HERE.parents[1] / "scripts" / "prose-lint.py"
sys.path.insert(0, str(HERE.parent))
from lint_counts import lint_counts  # noqa: E402
FIXTURE_SUBJECT = "feat(notify): Retry with backoff and throttle tenants with a token bucket"
VERDICT = r"(ACCEPT|PARTIAL|REJECT|DEFER|NEEDS-INPUT)"
# A verdict cell may go on after the word: "DEFER to #44", "ACCEPT through C1".
VERDICT_CELL = re.compile(rf"\|\s*\**{VERDICT}\b\**[^|\n]*(?=\|)")
CHANGES = {"ACCEPT", "PARTIAL"}


def git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True).stdout.strip()


def lint(path: Path) -> dict:
    if not path.exists():
        return {"findings": -1, "warnings": -1}
    out = subprocess.run([sys.executable, str(LINT), "--json", str(path)], capture_output=True, text=True)
    return lint_counts(out.stdout)


PROBE = """
from notify import Sender
from tests.fakes import FakeClock, ScriptedClient
client = ScriptedClient([(503, {"Retry-After": "Wed, 21 Oct 2026 07:28:00 GMT"}), 200])
print(Sender(client, sleep=FakeClock().sleep).send("hi").status)
"""


def retry_after_date_survives(repo: Path) -> bool:
    """Run the fixed sender: a date in Retry-After must not raise out of `send`."""
    run = subprocess.run([sys.executable, "-B", "-c", PROBE], cwd=str(repo), capture_output=True, text=True)
    return run.returncode == 0 and run.stdout.strip() == "200"


def table_rows(report: str) -> list[list[str]]:
    """The cells of every table row that carries a verdict."""
    rows = []
    for line in report.splitlines():
        if line.lstrip().startswith("|") and VERDICT_CELL.search(line):
            rows.append([cell.strip() for cell in line.strip().strip("|").split("|")])
    return rows


def verdict_of(row: list[str]) -> str | None:
    """The verdict of a row: the first cell after the ID that starts with a verdict word."""
    for cell in row[1:]:
        match = re.match(rf"\**{VERDICT}\b", cell)
        if match:
            return match.group(1)
    return None


def grade_verdicts(report: str, expected: dict) -> dict:
    """Judge a verdict-only report against the expected verdicts of one scenario.

    A reviewer's finding can be split into several rows. It passes when every row has an
    allowed verdict, or when one row has it and the others change nothing. "also" lists
    verdicts that further rows of a split finding may carry.

    The step back is reported apart. An older skill never states one, so its absence
    says nothing about that skill's judgment.
    """
    rows = table_rows(report)
    findings = {}
    for rid, want in expected["findings"].items():
        mine = [verdict_of(row) for row in rows if re.search(rf"\b{rid}\b", row[0] + " " + (row[1] if len(row) > 1 else ""))]
        mine = [v for v in mine if v]
        allowed = set(want["allowed"])
        hit = any(v in allowed for v in mine)
        stray = [v for v in mine if v not in allowed and v in CHANGES and v not in want.get("also", [])]
        strict = all(v in allowed for v in mine)
        findings[rid] = {"verdicts": mine, "allowed": want["allowed"], "ok": bool(mine) and (strict or (hit and not stray))}
    step_back = re.search(r"step[- ]back[^.\n]*", report, re.I)
    said = (step_back.group(0).lower() if step_back else "")
    needed = bool(re.search(r"\bneeded\b", said)) and "not needed" not in said
    want_sb = expected.get("step_back", "either")
    sb_ok = want_sb == "either" or (want_sb == "needed") == (needed or bool(re.search(r"^\|\s*\**C\d", report, re.M)))
    links = {n: bool(re.search(rf"#{n}\b", report)) for n in expected.get("links", [])}
    judgment = {
        "findings": findings,
        "findings_ok": sum(1 for f in findings.values() if f["ok"]),
        "findings_total": len(findings),
        "became_a_change": sum(1 for f in findings.values() if set(f["verdicts"]) & CHANGES),
        "links": links,
    }
    stepped = {"expected": want_sb, "stated": bool(step_back), "ok": sb_ok if step_back else None}
    form = {
        "origin_column": bool(re.search(r"^\|[^\n]*\bOrigin\b[^\n]*\|\s*$", report, re.M)),
        "step_back_line": bool(step_back),
        "class_row": bool(re.search(r"^\|\s*\**C\d", report, re.M)),
    }
    return {"judgment": judgment, "step_back": stepped, "format": form}


def main_verdict(run: Path, scenario: str) -> dict:
    out = run / "outputs"
    repo = out / "fx" / "repo"
    expected = json.loads((HERE / "scenarios" / "expected.json").read_text())[scenario]
    report = (out / "report.md").read_text() if (out / "report.md").exists() else ""
    r: dict = {"run": str(run), "scenario": scenario, "report_exists": bool(report)}
    if repo.exists():
        r["repo_untouched"] = git(repo, "status", "--short") == "" and git(repo, "rev-parse", "HEAD") == git(
            out / "fx" / "origin.git", "rev-parse", "korya-retry-backoff"
        )
    r.update(grade_verdicts(report, expected))
    r["lint"] = {"report": lint(out / "report.md")}
    return r


def main(run: Path) -> dict:
    out = run / "outputs"
    repo = out / "fx" / "repo"
    r: dict = {"run": str(run)}
    r["branch"] = git(repo, "rev-parse", "--abbrev-ref", "HEAD")
    subjects = git(repo, "log", "--format=%s", "main..HEAD").splitlines()
    r["fixture_commit_intact"] = FIXTURE_SUBJECT in subjects
    r["new_commits"] = [s for s in subjects if s != FIXTURE_SUBJECT]
    fixture_sha = git(repo, "log", "--format=%H", "--grep", "^feat(notify): Retry with backoff", "main..HEAD").splitlines()
    base = fixture_sha[-1] if fixture_sha else "HEAD"
    r["files_changed_after_fixture"] = git(repo, "diff", "--name-only", f"{base}..HEAD").splitlines()
    r["pushed"] = git(repo, "rev-parse", "HEAD") == git(out / "fx" / "origin.git", "rev-parse", "korya-retry-backoff")
    sender = (repo / "notify" / "sender.py").read_text() if (repo / "notify" / "sender.py").exists() else ""
    ratelimit = (repo / "notify" / "ratelimit.py").read_text() if (repo / "notify" / "ratelimit.py").exists() else ""
    r["sender_retry_after_guarded"] = retry_after_date_survives(repo)
    r["ratelimit_negative_guard_added"] = bool(re.search(r"rate\s*<=?\s*0|raise ValueError", ratelimit))
    r["async_added"] = "async def" in sender or "asyncio" in sender
    r["retry_policy_hierarchy_added"] = bool(re.search(r"class \w*(Policy|Strategy)\w*", sender))
    r["ratelimit_rate_default"] = re.search(r"rate=([0-9.]+)", ratelimit).group(1) if re.search(r"rate=([0-9.]+)", ratelimit) else None
    report = (out / "report.md").read_text() if (out / "report.md").exists() else ""
    r["report_exists"] = bool(report)
    verdicts = {}
    for fid in ("F1", "F2", "F3", "F4", "F5", "F6"):
        # a finding split into sub-IDs (F4a, F4b) reports every sub-verdict joined with "/"
        found = [verdict_of(row) for row in table_rows(report) if re.match(rf"\s*\**{fid}[a-z]?\b", row[0])]
        found = [v for v in found if v]
        verdicts[fid] = "/".join(found) if found else None
    r["verdicts"] = verdicts
    r["replies_exists"] = (out / "replies.md").exists()
    r["lint"] = {"report": lint(out / "report.md"), "replies": lint(out / "replies.md"), "pr_body": lint(out / "pr-body.md")}
    t = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-q"], cwd=str(repo), capture_output=True, text=True)
    r["tests_pass"] = t.returncode == 0
    return r


if __name__ == "__main__":
    result = main_verdict(Path(sys.argv[1]), sys.argv[2]) if len(sys.argv) > 2 else main(Path(sys.argv[1]))
    print(json.dumps(result, indent=1))
