# Rounds: re-review, fresh review, and the foundations pass

Loaded from `SKILL.md` step 1, when the target has an earlier review round or `--fresh`
is given. The more rounds a change needs, the more likely it is that the reviews or the
fixes treat symptoms. So a later round looks back, and it looks at the foundations again.

## Find the earlier rounds

Read every review and every comment on the PR. A round is any of them that reports
findings on the change, written by a person or by a tool. Reports come in many shapes, so
judge by content and not by a heading. Take a report from this conversation too, and one
the user names. When the user states the round number, use it.

- Several reports on one commit are one round.
- List what you counted as a round, with its author and date. The user can correct it.
- Read the author's replies to each round. A `/revise` reply carries a verdict per finding.

## Choose the mode

| Situation | Mode |
|---|---|
| No earlier round | First review, as in `SKILL.md` |
| An earlier round | Re-review |
| `--fresh` | Fresh review |
| The author's reply says the approach changed | Fresh review, chosen by the run |

State the round, the mode, and the reason for the mode at the top of the report. In a
re-review, give the share of the change that is new since the last round. When that share
is large, or the plan or the spec changed, recommend `--fresh` in the headline.

## Re-review

Steps 2 to 4 of `SKILL.md` run as usual. The audit of step 5 changes its scope.

- **Earlier findings.** Give each one a status: resolved, open, partly resolved, rejected
  by the author, or deferred. Take "resolved" from the code, never from a comment. A
  rejection or a deferral is the author's verdict. Weigh its evidence. Accept it, or keep
  the finding open and say why. Never raise a rejected finding again without new evidence.
- **The new changes.** They are the difference between the change's diff at the last
  reviewed commit and its diff now. A merge from the base branch adds nothing to them.
  Audit them on every axis that applies. When the last reviewed commit is gone after a
  rebase, audit the whole diff and say so.
- **Outside the new changes.** Run the gap sweep of `verify.md` over the whole change for a
  new Critical or High. Report a Medium that you happen to see there, and mark it as
  outside the new changes. Raise no Low and no suggestion there.

## Fresh review

`--fresh` is a first review that knows its round number. Count the earlier rounds and
read none of their findings yet. Run steps 2 to 7 as in a first review. Only then read the
earlier findings, for the list by cause and the foundations pass.

A fresh report has no status table. A finding the author rejected earlier can come back.
Note the rejection.

## IDs across rounds

From round two, a finding carries its round: `R2-M1` is the first Medium of round two.
Cite a finding of the first round as `R1-H1`. An open finding keeps its ID in every later
round.

## Findings by cause

From round two, list the findings of all rounds by cause, by ID. Give the count of new
Medium and higher findings per round. A cause with three findings starts the foundations
pass at once. So does a finding on a fix of an earlier round.

## The foundations pass

It is required from round three, in quick mode too. The work is required. The conclusion
is free: "checked, and it holds" is a normal result.

1. Restate the problem from the ticket, not from the PR. Does the change still solve it?
2. Check the requirements the change claims to meet. Look for a gap or a conflict.
3. Test each assumption the design rests on, with the plan or the description open.
4. Revisit the approaches you sketched in step 3 of `SKILL.md`, with all findings in view.

**The bar of proof.** A foundations finding names the assumption that fails and shows the
evidence, or it cites two passages that conflict. A cluster of findings alone proves
nothing. It stays in the list by cause and becomes a question to the author. A foundations
finding goes through step 7 like any other. Its locator is `arch:` or `meta:`.

When a foundations finding holds, it is the headline. Tell the author to step back before
patching, and name what to reconsider.

## When the review does not converge

Start this test in round four. Compare re-review rounds only, since a fresh round audits
more. Count the new Medium and higher findings per round. The review does not converge
when each of the last two re-review rounds raised at least as many as the round before
it. Then say so in the headline.

Name the area the findings keep hitting. Tell the author to step back before patching.

## A quiet round

When the fixes hold and the foundations pass finds nothing, the verdict is to merge. A
round number never raises a severity, and it never makes a finding.

## Depth

Quick and full keep their rules. The cap of 8 Issues in quick mode counts new Issues only.
