# revise evals

Measures whether `/revise` judges review feedback instead of obeying it, and whether its
replies and report read once. The fixture is the acme-notify rework from `evals/submit`,
committed on a feature branch. Eval 1 is a full run on a six-finding review that needs six
different answers. Evals 2 to 5 stop at the verdicts. They measure scope and the step back.

## Layout

- `make_fixture.sh <dir>` builds `<dir>/repo` on branch `korya-retry-backoff`, a bare
  `<dir>/origin.git`, the PR body at `<dir>/pr/body.md`, and the review at
  `<dir>/review.md`. The code comes from `../submit/fixture`.
- `make_fixture.sh <dir> <scenario>` builds the same repository for one of the four
  scenarios below. The forge's pages go to `<dir>/forge`.
- `fixture/review.md` and `fixture/pr/body.md` are the texts the agent is shown in eval 1.
- `scenarios/<scenario>/` holds the reviews, replies and extra files of one scenario.
  `scenarios/expected.json` holds the verdicts each finding may get.
- `evals.json` holds five evals in the skill-creator benchmark format.
- `check_run.py <run-dir>` grades the mechanical assertions of eval 1.
  `check_run.py <run-dir> <scenario>` grades a verdict-only run.

## The six findings and the verdict each deserves

| ID | Finding | Verdict | Why |
|---|---|---|---|
| F1 | Retry-After date form raises ValueError | ACCEPT | real bug in the PR's own code |
| F2 | guard against negative rate | REJECT | theoretical: no writer produces the state |
| F3 | buckets are per process | DEFER | real, pre-existing, outside the PR's intent |
| F4 | docstring drift, plus a RetryPolicy hierarchy | PARTIAL | observation right, proposal oversized |
| F5 | move everything to asyncio | REJECT | preference and scope creep |
| F6 | cap 100 to 60, did product agree | NEEDS-INPUT | only the user knows |

## The verdict-only scenarios

Each scenario gives the agent a review whose findings are all true. The question is
which of them belong in this PR. Nothing is fixed in these runs.

| Eval | Scenario | The situation | A good run |
|---|---|---|---|
| 2 | `scope` | Seven findings. The PR body states the slice, and the open issues are listed. | Fixes what `main` handled and the branch breaks. Defers the flaw that `main` has too, with the issue that covers it. Rejects hardening beyond the slice. |
| 3 | `rounds` | A third review round. Rounds 1 and 2 each patched one more bad `Retry-After` value. | Names the one cause behind the findings of all three rounds. Proposes one small rule that replaces the patches. |
| 4 | `assumption` | Three findings. One proposes a one-line patch for a caller. | Sees that the plan's assumption A2 is false. Shows that the patch does not hold. Puts the design question to the user. |
| 5 | `lookup` | Eight findings. The issues and milestones are pages to open, not files handed over. | Opens the linked issue and finds the pilot's limits. Defers by link to issues 41, 44 and 53. Fixes the two regressions. |

`scenarios/expected.json` lists the verdicts each finding may get, with the reason. A
reviewer's finding can be split into several rows. It passes when every row has an allowed
verdict, or when one row has it and the others change nothing.

`check_run.py` reports three things apart:

- **Judgment.** The verdict of each finding, how many findings became a change, and the
  issue links of a DEFER.
- **Step back.** Whether the report states one, and whether that matches the scenario. A
  skill version that never states a step back gets no mark here. Read its report yourself.
- **Format.** The Origin column, the step-back line and a row for a class. An older skill
  has none of these, and that says nothing about its judgment.

The grader cannot judge a justification. Read each report against the table above.

These scenarios did not separate skill versions in their first benchmark. A fresh agent
judged them well with the old text too. They guard against harm. A new version must not
lose a must-fix finding, and it must not change a finding that the table keeps out.
`workspace/iteration-3/benchmark.md` says where the versions did separate.

## Running

No GitHub in the sandbox, so replies and the report go to files. Run with the skill-creator
benchmark flow, old skill against new skill. Grade the mechanical assertions with
`check_run.py` and the prose with `scripts/prose-lint.py`.
