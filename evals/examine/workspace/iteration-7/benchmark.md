# Skill Benchmark: examine, iteration 7

**Model**: Claude Opus 5.6
**Date**: 2026-12-30
**Evals**: 1, 2, 8 and 9. One run each.

The new version starts the foundations pass on a signal, in any round. A signal is a
Critical or High finding, findings that share one cause, or the reviewer's own doubt. The
doubt must name an assumption or a decision. The pass can suggest a step back, and it can
attach a proposal to an Issue. The old version is the skill of plugin 1.9.0.

## Summary

| Eval | Old skill | New skill |
|---|---|---|
| 9, a false plan assumption in a first review | Headline "Hold", and "go back to that decision" | Headline "Merge with fixes, but step back on one assumption first", a Foundations table, and a proposal with a decision card |
| 2, the clean change | not run here | The reviewer's doubt started the pass. It found that the design holds, and wrote no push and no proposal. |
| 8, third round with one cause | not run here | A push that names the decision behind four findings of three rounds |
| 1, the seeded PR | not run here | Both Criticals and six Highs, one push on the PR's scope, one proposal with a decision card |

| Metric, eval 9 | Old skill | New skill |
|---|---|---|
| Tokens | 95,569 | 96,079 |
| Time | 204 s | 209 s |
| Words in the report | 2,399 | 2,748 |

## Notes

**The runs of evals 1 and 8 predate the last change.** They ran when only a Critical or
High finding, or the round, started the pass. Both had such a reason, so the later signals
would not have changed whether the pass ran. The runs of evals 2 and 9 used the final
text.

**The lab does not separate the versions on seeing the problem.** In eval 9 the old
version also finds the false assumption and tells the author to go back to it. A fresh
agent on a small fixture does that with the old text too. This benchmark is a check that
nothing broke. It is no proof that the new text helps on real reviews.

What the new version changes in these runs:

- **The verdict stays with the verified findings.** The old run jumps to "Hold". The new
  run says "Merge with fixes, but step back on one assumption first".
- **A Foundations section** says what started the pass and what was checked, in every run
  of the new version.
- **A proposal comes with its price.** In eval 9 the High carries a proposal with what it
  removes, its cost and its options, and the message ends with a decision card. The
  reviewer tried the proposed design in a scratch copy before it wrote the proposal.
- **No flood.** Eval 1 has eight serious findings and gets one push and one proposal.

**The doubt signal on a clean change.** Eval 2 has no serious finding. The reviewer doubted
that the log answers the support request, and that doubt started the pass. The pass found
an implementation gap and no hole in the design, and the report says so in six lines. It
has no push.

The Medium of that run is a real gap of the fixture, which earlier iterations found too.
One run cannot show how often such a doubt ends in a needless push.

**A slip that a fix removed.** An earlier run of eval 9 stated the false assumption twice,
as a proposal and as a push. A reader of the change had predicted that. The stored run
states it in the headline and in the proposal, with no push beside them.

**A replay on a real review failed, with another draft.** That draft added a requirements
axis and no automatic pass. Four read-only runs on one real commit, two per version,
showed no difference worth the name. They also missed the finding that the real review
had reached by running a test. The automatic pass of this version has no real test yet.

**What to check after a week of real use.** These points were set before any real data:

1. How many reviews carried a push, and did each name one assumption or decision?
2. Which pushes did the owner find useful, and which were noise?
3. Did any proposal appear without a confirmed finding behind it?
4. Did reviews get noticeably slower?
5. How often did the reviewer's own doubt start the pass, and what came of it?

**How the runs were made.** Each run is one fresh agent with `--no-post` and
`--no-host-reviewers`, and it started no subagent. So the independent verdicts of step 7
were made by the same agent in a second pass. The assertions of `evals.json` were read by
hand against each report.
