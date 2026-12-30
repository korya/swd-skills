# Skill Benchmark: examine, iteration 7

**Model**: Claude Opus 5.6
**Date**: 2026-12-30
**Evals**: 1, 8 and 9. One run each.

The new version runs the foundations pass in any round, when a Critical or High finding
survived verification. It can suggest a step back, and it can attach a proposal to an
Issue. The old version is the skill of plugin 1.9.0.

## Summary

| Eval | Old skill | New skill |
|---|---|---|
| 9, a false plan assumption in a first review | Headline "Hold", and "go back to that decision" | Headline "Merge with fixes, but step back first" on that assumption, with a Foundations section |
| 8, third round with one cause | not run here | A push that names the decision behind four findings of three rounds |
| 1, the seeded PR | not run here | Both Criticals and six Highs, one push on the PR's scope, one proposal with a decision card |

| Metric, eval 9 | Old skill | New skill |
|---|---|---|
| Tokens | 95,569 | 99,112 |
| Time | 204 s | 225 s |
| Words in the report | 2,399 | 2,141 |

## Notes

**The lab does not separate the versions on seeing the problem.** In eval 9 the old
version also finds the false assumption and tells the author to go back to it. A fresh
agent on a small fixture does that with the old text too. This benchmark is a check that
nothing broke. It is no proof that the new text helps on real reviews.

What the new version changes in these runs:

- **The verdict stays with the verified findings.** The old run jumps to "Hold". The new
  run says "Merge with fixes, but step back first", and names the assumption.
- **A Foundations section** says what was checked, in every run of the new version.
- **A proposal comes with its price.** In eval 1 one High carries a proposal with what it
  removes, its cost and its options, and the message ends with a decision card.
- **No flood.** Eval 1 has eight serious findings and gets one push and one proposal.

**A slip that a fix removed.** An earlier run of eval 9 stated the false assumption twice,
as a proposal and as a push. A reader of the change had predicted that. The stored run was
made after the fix and states it once, in the headline.

**A replay on a real review failed, with another draft.** That draft added a requirements
axis and no automatic pass. Four read-only runs on one real commit, two per version,
showed no difference worth the name. They also missed the finding that the real review
had reached by running a test. The automatic pass of this version has no real test yet.

**What to check after a week of real use.** These points were set before any real data:

1. How many reviews carried a push, and did each name one assumption or decision?
2. Which pushes did the owner find useful, and which were noise?
3. Did any proposal appear without a confirmed finding behind it?
4. Did reviews get noticeably slower?

**How the runs were made.** Each run is one fresh agent with `--no-post` and
`--no-host-reviewers`, and it started no subagent. So the independent verdicts of step 7
were made by the same agent in a second pass. The assertions of `evals.json` were read by
hand against each report.
