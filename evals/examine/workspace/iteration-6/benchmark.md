# Skill Benchmark: examine, iteration 6

**Model**: Claude Opus 5.6
**Date**: 2026-12-30
**Evals**: 2 and 8. One run per skill version and eval.

The new version adds review rounds: a re-review, `--fresh`, the list of findings by cause,
and the foundations pass. The old version is the skill of plugin 1.8.0.

## Summary

| Eval | Old skill | New skill |
|---|---|---|
| 8, third round with one cause | 1 High and 2 Medium, no view across rounds | 3 Medium, with statuses, one cause across three rounds, and the foundations pass |
| 2, clean PR as a control | 1 High and 1 Medium | 1 Medium, no round sections |

| Metric | Old skill | New skill |
|---|---|---|
| Tokens, eval 8 | 84,912 | 102,578 |
| Time, eval 8 | 163 s | 235 s |
| Words in the report, eval 8 | 1,341 | 1,906 |
| Tokens, eval 2 | 76,197 | 70,986 |

## Notes

**Eval 8.** Both versions find the same three problems. A `Retry-After` value has no upper
limit, a table does not match the shipped defaults, and some 5xx responses return as if
delivered. The old version mentions that it is round three and stops there.
The new version does what the old one lacks:

- It states "Round 3, re-review" and lists the two rounds it counted.
- It gives each earlier finding a status.
- It puts four `Retry-After` findings of three rounds under one cause.
- Its foundations pass lists five checks. Two assumptions fail, each with its finding.
- It marks two of its three Issues as outside the new changes.

The new version rates the swallowed 5xx responses Medium, and the old one High. One run
per version cannot tell whether that is the skill or chance.

**Eval 2.** The control checks that a clean PR gets no invented findings. Both versions
raise the missing timestamp. The commit message says that support asked for "who was
created and when", so the finding is real. The old version rates it High, and the new one
Medium. Earlier iterations called it a suggestion.

The new version writes no round section here, as it should for a first review.

**A replay on a real review.** Before this benchmark, both versions reviewed one commit
of a real four-round review from a private project, twice each. Its reports cannot be
stored here.

| | Old skill, run 1 and 2 | New skill, run 1 and 2 |
|---|---|---|
| Real later findings of Medium or higher that the run raised, of 3 | 2 and 1 | 2 and 1 |
| Named one cause across the rounds | no and no | yes and yes |
| Told the author to step back | no and no | yes and yes |
| Foundations pass with the failing assumption cited | no and no | yes and yes |
| Words in the report | about 1,700 | about 2,900 |

A pass rule was set before those runs. The new version had to raise or cover more of the
later findings than the old one. It did not, so by that rule the replay failed. The rule
measured the wrong thing. The new version finds the same defects and adds the view
across rounds. Neither version foresaw the one later finding that came from a fix.

**How the runs were made.** Each run is one fresh agent with `--no-post` and
`--no-host-reviewers`, and it started no subagent. So the independent verdicts of step 7
were made by the same agent in a second pass. The assertions of `evals.json` were read by
hand against each report, not graded one by one.

**Not built yet.** A quiet second round, that round with `--fresh`, and a fix that breaks
something else.
