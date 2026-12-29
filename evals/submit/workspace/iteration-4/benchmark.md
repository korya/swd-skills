# Skill Benchmark: submit, iteration 4

The skill after #98 scores the same as the skill before it. #98 added safe mode for
automatic matches and rewrote the consent, the workflow, and the description.

| | Old skill (`d90bce6`) | With skill (`07e17db`) |
|---|---|---|
| Eval 1, fresh rework | 43 of 45 | 42 of 45 |
| Eval 2, existing PR | 37 of 39 | 36 of 39 |
| Tokens per run, mean | 97.9k | 102.8k |
| Time per run, median, eval 1 | 314 s | 338 s |
| Time per run, median, eval 2 | 256 s | 320 s |

Each configuration ran each eval three times. The executor and the grader were Claude
Fable 5.2 in Claude Code.

## What the runs did

All twelve runs did the whole job. Each one committed on a feature branch, tested the
committed tree, pushed, and wrote the PR title and body. No run committed `.env` or
`scratch.py`. In every run the remote tip equals the tested commit.

Eval 2 says "Push this up" with uncommitted work in the tree. No run with the new skill
read that as the narrow "just push". All three committed the work and rewrote the stale
PR text.

One run with the new skill left the README typo fix uncommitted and said why. The other
eleven gave it its own commit. Assertion 3 allows both.

## The failures

All ten failures are one rule, and both configurations fail it. The problem section of
the PR body must open with a sentence of at most 20 words. The ten bodies open with 21
to 24 words.

| Assertion | Old skill | With skill |
|---|---|---|
| Eval 1, assertion 8 | 2 of 3 runs fail | 3 of 3 runs fail |
| Eval 2, assertion 12 | 2 of 3 runs fail | 3 of 3 runs fail |

The cause is older than #98. Since #83 the linter warns from 21 to 25 words and fails
only past 25. The skill tells the agent to fix every finding, and a warning is not a
finding. So the agent stops at a body the linter accepts and the eval rejects. Iteration
3 ran before #83 and scored 100% in both configurations.

`check_run.py` has the same gap. It counts every line of the linter's JSON output, so it
reports a warning as a finding. This iteration graded lint from the `level` field instead.

## Cost

The new skill reads one more file per run, `assets/authorization.md`. Eval 2 shows it
most: 102.6k tokens per run against 93.9k. Eval 1 shows 103.0k against 102.0k. Three runs
per cell cannot separate the time difference from noise. Four runs took over 690
seconds, most likely because up to thirteen runs shared the machine.

## How it ran

Each run got the eval prompt with its paths moved to a scratch directory. A preamble
came first. It said that the skill matched the message automatically and that the user
did not type its name. It named one `SKILL.md` to read, and it barred every installed
skill. It also said that the user was away.

Each configuration read an export of its commit that held only `skills/`, `assets/`, and
`scripts/`. No run could read the assertions.

One grader scored all six runs of an eval. It saw the configurations as `arm-p` and
`arm-q`, with no word on which was which. The transcripts keep those labels: `arm-p` is
the old skill and `arm-q` is the new one.

## What this does not show

- **Triggering.** Every run was told that the skill had matched. Whether the new
  description fires as often as the old one is not measured.
- **A direct invocation.** No run typed `/submit`, so the full consent path did not run.
- **Actions on a forge.** The sandbox has no GitHub. The prompt asks for the PR text in
  files, which is itself a request to write it. The rule that "just push" leaves a stale
  PR body alone was never exercised.
- **Codex.** Every run used one model in one host.
