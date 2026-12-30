---
name: revise
description: Address PR review feedback without swallowing it whole — cross-validate every claim and assumption against the code, design, and specs; give each finding an explicit justified verdict (ACCEPT, PARTIAL, REJECT, DEFER); fix accepted items at the root; reply and re-submit on direct invocation. Assess pasted feedback locally by default. Use when the user says "/revise", "address the review", "here's feedback on your PR", "handle the review comments", "respond to the reviewer", or pastes a review from another agent or person.
---

# Revise: feedback is a claim, not a command

Every finding is a hypothesis to test, not an instruction to follow. Reviewers, human or
agent, often lack the project's context and this PR's priorities. A well-argued finding can
still be wrong. A true finding is still not always this PR's job. The goal is a right
PR, not a happy reviewer.

## Required references

Paths are relative to this file. `<plugin root>` is two directories above it. Read each
file at the step named.

| File | Read at | Holds |
|---|---|---|
| `../../assets/authorization.md` | first | scope and safe mode for automatic matches |
| `references/triage.md` | step 2 | cross-validation per claim, the scope fence: origin, must-fix, a home, the weighing |
| `references/step-back.md` | step 3 | the step-back question, its signals, the class, who decides |
| `../../assets/decisions.md` | step 4, when a finding is NEEDS-INPUT | the decision card: how to ask the user |
| `references/respond.md` | steps 4 and 6 | the decision table, per-thread replies, ticket drafts, the report |
| `../../assets/writing.md` | step 4, before the decision table | the writing rules for every text a person reads |
| `references/rationalizations.md` | when tempted to just accept, silently drop, or drive-by | why each shortcut fails |

## Verdicts

Every finding ends in exactly one verdict, with its validation evidence and a
justification. Silence is never one of them.

- **ACCEPT.** The claim is validated. It is must-fix, or it passes the weighing. Fix it
  at the root.
- **PARTIAL.** The observation is right, the proposed fix is wrong or oversized. Fix the
  observed problem the simplest way and say where you diverged and why.
- **REJECT.** Invalid, theoretical, or not worth it at this stage. Explicit, justified
  pushback.
- **DEFER.** Real but not this PR's job. Link the issue or milestone that covers it.
  Without one, draft a ticket, proposed and never filed without the user's say-so.

Must-fix means one of three things. Existing behaviour got worse than on the base
branch. Security or data integrity got weaker. Or the new behaviour fails on its main
path. Every other finding is weighed, and a cheap fix is no reason to accept one.

Unsure, or missing information the decision needs? That is **NEEDS-INPUT**. Ask the user
and hold that item. Never guess a verdict.

## Consent

A direct `/revise` authorizes validation, fixes, commits, replies on the original PR
and resubmission to that PR. Filing tickets, marking ready or force-pushing always
requires fresh, explicit consent.

In safe mode, assess pasted feedback or a request for an opinion through step 4.
`--verdict` and “don't change anything yet” also end there. For a request to fix
findings, make and check the requested local edits. Commit, reply or resubmit only
within the user's request.

## Workflow

1. **Gather.** Identify the PR or branch and its stated intent from the description, the
   linked issue, the spec, or the plan. Read the project's stage, what the PR declares
   out of scope, the open issues, and the roadmap. Collect the feedback: review threads
   and PR comments fetched from the forge, pasted text, or another agent's report. Read
   every earlier round on this PR and what it changed. Split the new feedback into
   findings with IDs (F1, F2, ...), each with the reviewer's words attached. A compound
   comment is several findings.
2. **Cross-validate.** Read `references/triage.md` now. Test each claim against the code on
   `HEAD`, the base branch, the design docs and specs, and the repo's conventions. Read
   the actual code, run the cheap experiment, and open the doc the finding appeals to.
   Cite what you find.
3. **Step back.** Read `references/step-back.md` now. Before any verdict, ask whether a
   finding, or several together, say the approach is wrong. Answer in every round.
4. **Verdict.** Read `references/respond.md` and `../../assets/writing.md`. Give each
   finding its origin and a verdict. Show the decision table locally before edits, with
   an Origin column and the step-back answer above it. Group NEEDS-INPUT questions as
   decision cards and wait for answers. For assessment alone, follow “Verdict only” and
   stop. Recheck any changed branch or feedback before resuming.
5. **Fix.** Apply authorized ACCEPT and PARTIAL fixes at the root. A class fix replaces
   its patches. Test them. For an authorized commit, use `/submit` phase 2.
6. **Respond.** Draft replies and ticket proposals per `references/respond.md`. Run
   `<plugin root>/scripts/prose-lint.py` on replies and the report before sharing.
   Correct any findings. Send only authorized replies to the original threads.
7. **Re-submit.** For authorized publication, follow `/submit` within the same scope.
   Check the commits, push, revalidate the PR and check CI as applicable.
8. **Report.** Write it per `references/respond.md`, the step-back answer and the
   decision table first.

## Definition of done

- [ ] Every finding inventoried with an ID. None dropped, merged away, or answered with
  silence.
- [ ] Every verdict carries cross-validation evidence, not just reasoning.
- [ ] Every finding has an origin. No Base finding became a change.
- [ ] The report answers the step-back question with a reason. From round three, the
  answer cites the earlier rounds.
- [ ] A class fix at design level waited for the user's decision.
- [ ] No change made that lacks an ACCEPT or PARTIAL verdict behind it.
- [ ] Uncertain items asked as NEEDS-INPUT, not guessed either way.
- [ ] Assessment alone ends with the local table. No edit, push or post.
- [ ] Authorized replies went to the original discussion. Other replies stayed local.
- [ ] Every reply and the report pass `prose-lint.py` with no findings.
- [ ] In a full run, each deferred item has a link or a ticket draft. None filed without
  consent.
- [ ] For a full resubmission, checks passed, the description is current and CI is green.
