# Skill Benchmark: revise, iteration 3

**Model**: Claude Opus 5.6
**Date**: 2026-12-30
**Evals**: 5. One run per skill version for evals 2 to 5, and one run of the new version for eval 1.

The new version adds the scope fence with origin, the must-fix rule, the weighing, and
the step back. The old version is the skill of plugin 1.7.1.

## Summary

| Eval | Scenario | Old skill | New skill |
|---|---|---|---|
| 1 | Six findings, full run | not run here, 14 of 14 in iteration 2 | every mechanical check passes |
| 2 | Scope stated | 7 of 7 findings right, 4 become a change | 7 of 7 right, 4 become a change |
| 3 | Third round, one cause | 5 of 5 right, 2 become a change | 5 of 5 right, 3 become a change |
| 4 | One finding breaks a plan assumption | 3 of 3 right, 3 become a change | 3 of 3 right, 1 becomes a change, 1 design question |
| 5 | Borderline findings, issues looked up | 8 of 8 right, 4 become a change | 8 of 8 right, 3 become a change |

| Metric, evals 2 to 5 | Old skill | New skill |
|---|---|---|
| Tokens per run | 72,569 to 82,585 | 75,611 to 85,783 |
| Time per run | 112 s to 159 s | 125 s to 161 s |

"Right" means that the verdict of a finding is one that `scenarios/expected.json` allows.

## Notes

**These scenarios do not separate the two versions on judgment.** A fresh agent judges
them well with the old text too. One run per version is also too few to read a difference
of one finding. The scenarios guard against harm, and both versions pass.

What the new version changes in these runs is the form of the report, and one decision:

- **Origin and step back.** Every report of the new version has the Origin column and
  states the step back with its reason. The old version has neither.
- **Eval 3.** Both versions close the class with one small rule in `_delay`. The old
  version does it without naming a class. The new version names the class, cites rounds 1
  and 2, and declines the date parser that the reviewer asked for.
- **Eval 4.** The old version picks a new `Sender` setting itself and writes "No decision
  is needed from you". The new version names the false plan assumption and asks the
  design question as a decision card with three options.
- **Eval 5.** Both versions defer by link to issues 41, 44 and 53.
- **Eval 1.** The new version fixes the date form through a class of five bad header
  values, with one rule. It changes `notify/sender.py` and its tests only.

**Where the versions did separate.** A replay of two real reviews from private projects
ran before this benchmark. It used fresh agents, verdict-only, two runs per version and
review. Its reports cannot be stored here.

| Real review | Old skill, run 1 and 2 | New skill, run 1 and 2 |
|---|---|---|
| 7 findings | 6 and 6 become a change | 4 and 3, each with 1 question to the user |
| 22 to 24 findings | 19 and 18 | 11 and 15, each with 1 design question |

The new version kept every finding that the must-fix rule covers. One report of the old
version says why it accepts: "I still accept most of them, because each is true and the
fix is small."

**How the runs were made.** Each run is one fresh subagent. Evals 2 to 5 used a prompt
that differs in wording from `evals.json`: it names the skill's path and says that the
developer typed `/revise --verdict the PR`. The fixtures are the ones `make_fixture.sh`
builds. `check_run.json` in each run holds the grader's output. The assertions of
`evals.json` were read by hand against each report, not graded one by one.

**Grader.** The check for the fix of the date form now runs the fixed sender. The old
check searched the source text and missed a fix that uses `str.isdecimal`.
