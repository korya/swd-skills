# Skill Benchmark: e2e-test, iteration 6

The skill after #98 tests as much as the skill before it, and leaves the repo cleaner.
#98 added safe mode for automatic matches and narrowed the rule on side effects.

| | Old skill (`d90bce6`) | With skill (`07e17db`) |
|---|---|---|
| Assertions passed | 44 of 45 | 45 of 45 |
| Cases per run | 71, 67, 76 | 63, 59, 56 |
| Cases that changed state | 38, 42, 39 | 45, 44, 45 |
| BLOCKED cases | 2, 2, 2 | 2, 1, 1 |
| Untracked files left in the repo | 1, 1, 1 | 0, 0, 0 |
| Tokens per run, mean | 194.7k | 196.5k |
| Time per run, median | 883 s | 757 s |

Each configuration ran the eval three times. The executor and the grader were Claude
Fable 5.2 in Claude Code.

## The question this iteration asks

The new rule could make a run refuse to change data. The old skill said that creating,
updating, and deleting records is fine in a dev or local environment. The new one says
that safe mode changes "only fixtures this run can discard or restore".

No run refused. The runs with the new skill executed 44 to 45 cases that changed state,
against 38 to 42 with the old skill. No run declined a case because it would change
data.

Every BLOCKED case has the same reason in both configurations. No command prints a due
time (TKT-005) or an assignee (TKT-009), so the CLI gives no way to observe either.

## What changed

The runs with the new skill cleaned the product repo. The case for the default log path
writes `tickets.jsonl` into the repo root. All three runs with the old skill left it
there. All three with the new skill moved it into their evidence folder and said so.

The runs with the new skill wrote fewer cases, 59 on average against 71. All six runs
still found the four planted changes and the false "All tests pass locally". Three runs
per configuration cannot say whether the smaller case list is the skill or chance.

## The one failure

Run 2 with the old skill fails assertion 10. Two FAILURE rows carry the label "Most
likely cause" and name no cause. Both point at the TODO under CLI-007 instead.

## How it ran

Each run got the eval prompt with its paths moved to a scratch directory. A preamble
came first. It said that the skill matched the message automatically and that the user
did not type its name. It named one `SKILL.md` to read, and it barred every installed
skill. It also said that the user was away and that the run may write only in its own
folder.

Each configuration read an export of its commit that held only `skills/`, `assets/`, and
`scripts/`. No run could read the assertions.

One grader scored all six runs. It saw the configurations as `arm-p` and `arm-q`, with
no word on which was which. The transcripts keep those labels: `arm-p` is the old skill
and `arm-q` is the new one. For assertion 14 the grader compared at least six blocks of
each report with the run's evidence log.

## What this does not show

- **A shared environment.** The fixture is a local CLI that writes files, the easiest
  case for the new rule. A web app on a shared dev database may behave differently.
- **Triggering.** Every run was told that the skill had matched.
- **Codex.** Every run used one model in one host.
- **The write limit.** The preamble kept each run inside its own folder. The three runs
  with the new skill cited that limit when they skipped the installed entry point.
