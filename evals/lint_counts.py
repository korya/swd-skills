"""Count the prose linter's results by level, for the eval graders.

`scripts/prose-lint.py --json` prints one JSON object per result. A result with the level
"warning" marks a text that is over a writing rule and still inside the linter's limit. The
linter passes such a text, so a grader must not count it as a finding. Stdlib only.
"""

from __future__ import annotations

import json


def lint_counts(stdout: str) -> dict:
    """Return the number of findings and of warnings in the linter's --json output."""
    rows = [json.loads(line) for line in stdout.splitlines() if line.strip()]
    warnings = sum(1 for row in rows if row.get("level") == "warning")
    return {"findings": len(rows) - warnings, "warnings": warnings}
