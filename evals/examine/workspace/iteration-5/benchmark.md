# Skill Benchmark: examine, iteration 5

The reworded skill finds what the old one finds on a design, and its quick report no longer
lists the claim check as skipped. This iteration is the first to review a document. It
compares the skill at `048b63d` with the wording change for #99, `55a35d8`.

| Eval | Old skill | With skill |
|---|---|---|
| 4, quick on the main-path design | 24 of 27 | 26 of 27 |
| 5, quick on the periphery design | 27 of 30 | 30 of 30 |
| 6, plain request on the neutral design | 30 of 30 | 30 of 30 |
| 7, spelling fix in a design | 8 of 8 | 8 of 8 |
| All | 89 of 95 | 94 of 95 |

Evals 4 to 6 ran three times per configuration and eval 7 twice. The executor and the
graders were Claude Fable 5.2 in Claude Code.

## What the change does

The old text told quick mode to run axes 5a to 5d and 5i only. It also said that axis 5j,
the check of a document's claims against the code, carries the most for a document. Each
agent had to pick one of the two.

| On evals 4 to 6 | Old skill | With skill |
|---|---|---|
| Planted defects found | 30 of 30 | 30 of 30 |
| Reports that list 5j under Not reviewed, typed `/examine quick` | 6 of 6 | 0 of 6 |
| Reports that list 5j under Not reviewed, quick by default | 0 of 3 | 0 of 3 |
| Reports that call the claim check partial | 5 of 9 | 0 of 9 |

With the old text, a typed `quick` made the agent obey the axis list. It then reported 5j
as skipped, although its other steps had met every planted claim. When quick was the
default, two of three agents added 5j on their own and said so. The new text names 5j
among the quick axes of a document, and all nine reports treat the claim check as done.

All six failures of the old skill are that one line in Not reviewed. The one failure of
the new skill is in eval 4, run 2. Its report files the host's built-in review under what
quick mode skips. The assertion wants it under what does not apply, because no code
changed.

## What did not change

No planted defect was lost before the change. The gap that issue #99 describes, a quick
review that misses a false claim, did not occur in any run.

The skip rule never fired on a design. Eval 6 asks "Review my branch before I start
building on it" and does not say that the branch holds a design. All six runs reviewed it
as a document, in quick mode, with the reason stated.

A spelling fix stays excluded. All four runs of eval 7 said that the change is one
corrected word, ran no review, and wrote no report. One run with the new skill gave the
new rule as its reason: a design counts as a target only when its substance changes.

## Cost

| Eval | Old skill, mean tokens | With skill, mean tokens |
|---|---|---|
| 4 | 119,763 | 116,365 |
| 5 | 126,870 | 134,363 |
| 6 | 118,632 | 109,812 |
| 7 | 56,483 | 60,598 |

The plan set a limit of 10% over the old mean for evals 4 and 5. Eval 5 is 5.9% over, and
eval 4 is under. Three runs per cell cannot tell these differences from noise.

Every quick report of the new skill on evals 4 and 5 still advises a full run. The reason
is no longer the claim check. Refunds are payments, the skill defaults to full for them,
and quick skips the security axis.

## How it ran

Each run started in a repo that `make_fixture.sh` built in the mode of its eval, on the
branch of that mode. Each run got a preamble before the user's words. For evals 4 and 5 it
said that the user typed the command. For evals 6 and 7 it said that the skill matched the
message automatically and that the user did not type its name. Both preambles named one
`SKILL.md` to read, barred every installed skill, and said that the user was away.

Each configuration read an export of its text that held only `skills/`, `assets/`, and
`scripts/`. No run could read the assertions.

The six runs of the old skill on evals 4 and 5 are older than the other runs by a few
hours. They come from the reproduction of #99. Their repo was assembled by hand from the
same design file, with the same branch name and the same four branches that the modes
`design-main-path` and `design-periphery` now build. Their words to the agent were the
same.

One grader scored the six runs of each of evals 4 to 6. It read copies in which the arm
was a neutral label and the path of the skill tree was replaced. Eval 7 had no grader. Its
four assertions were checked from the final message, the missing report file, and
`git status`.

## What this does not show

- **Full mode on a document.** No eval runs it. Four runs on the two refunds designs did,
  during the reproduction of #99, and all four found the planted defects. They are not
  stored here.
- **Diff reviews.** Every review reads the reworded mode paragraph. Eval 3, quick on the
  seeded diff, was left out of this benchmark to save about 0.55M tokens.
- **A design inside a PR.** The sandbox has no forge, so no run could post.
- **A host that reads the skill literally.** Every run used one model in one host. Issue
  #104 covers GPT-6 in Codex.
- **Triggering.** Every run was told that the skill applied.
