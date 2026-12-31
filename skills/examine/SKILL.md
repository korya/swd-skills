---
name: examine
description: >-
  Review a code change rigorously — a PR, branch, commit range, or the working tree. Confirm the
  problem is real, sketch the obvious solutions before reading the diff, then audit it for
  correctness, completeness, architecture, conventions, security, privacy, testing, reversibility,
  and dependencies, judge whether it is right-sized, and verify every significant finding
  independently. Returns a six-signal report: done well, gaps, issues rated Critical to Low with a
  separate confidence verdict, questions, suggestions, known limitations. A direct invocation posts on the PR
  unless `--no-post` is given. An automatic review stays local unless asked to post. Use when the user says
  "/examine", "examine this PR", "review this PR", "review pr #N", "review my branch", "look over
  my pull request", "check my PR before merge", or asks for a deep code review. Holistic where the
  host's built-in review is defect-first.
---

# Examine: production-risk-first code review

Find what would break in production. Verify the change's claims instead of trusting them.
Judge whether the solution is right-sized. Skip this skill for a typo fix or a routine
documentation edit. A plan or a design with new or changed substance is a target, never a
routine edit.

## Required references

Paths are relative to this file. `<plugin root>` is two directories above it.

| File | Read at | Holds |
|---|---|---|
| `../../assets/authorization.md` | first | scope and safe mode for automatic matches |
| `references/rounds.md` | step 1, with an earlier round or `--fresh` | re-review, fresh review, rounds |
| `references/audit.md` | step 5 | the audit axes, the Occam pass, the foundations pass, document targets |
| `references/verify.md` | step 7 | the verdict rubric and the gap sweep |
| `../../assets/writing.md` | step 8 | the writing rules for the report |
| `references/report.md` | step 8 | severities, locators, the template, the definition of done |
| `../../assets/decisions.md` | step 9, with a proposal | the decision card |
| `references/rationalizations.md` | when tempted to skip a step | why each shortcut fails |

## Principles

- **Trust nothing.** The description, the diff, green tests, and your own candidates are
  claims. They become findings only after step 7.
- **Judge against the project's rules, not generic practice.** A finding cites its rule.
- **Local experiments.** Work in a detached worktree or outside the repo. Never push,
  edit the PR, trigger CI or contact anyone without a specific request.
- **Posting.** A direct `/examine` on a PR authorizes one review comment. In safe mode,
  post only if the user requested it. `--no-post` and non-PR targets stay local.

## Target and mode

- **PR:** `gh pr view <N>`, `gh pr diff <N>`, and `gh pr checks <N>`.
- **Branch or no argument:** diff from the merge-base with the upstream, else with the local
  base branch. Add `git diff HEAD` when the tree is dirty.
- **Range or path:** exactly that. Read pre-change code with `git show <merge-base>:<path>`.
- **Document:** a plan, a design brief, an artifact link, or a summary of a change. The
  steps stay the same. `references/audit.md` § Document targets says what changes. A
  branch or a PR that only adds or rewrites such a file gets the same checks.
- Record the branch, `HEAD`, and `git status --porcelain`. The end check compares them.

`/examine [quick|full] [--fresh] [--no-post] <target>`. Name the target before the mode. Default to
**full** for migrations, auth, payments, personal data, dependencies, infra, or more than
about 15 files. A document takes its default from what it proposes to change. Otherwise
use **quick**. State the mode and why.

Quick runs steps 1 to 5 with axes 5a to 5d and 5i only, then steps 7 to 9. For a document,
the axes are 5a, 5b, 5i, and 5j, with the document checks of `audit.md`. Quick skips host
reviewers and the Occam pass, lists skipped axes under Not reviewed, and reports at most 8
Issues. Never pad toward the cap.

## Workflow

Delegate independent passes to read-only subagents when the host has them. You own severity
and synthesis.

1. **Intent.** Extract the problem, approach, constraints, and non-obvious decisions from
   the description, else from the commits. Read any linked ticket. A missing description is
   finding #1 (`scope: PR`). Mark inferred intent as inferred. Look for earlier review
   rounds of the target. With one, or with `--fresh`, read `references/rounds.md` now.
   State the round, the mode, and the reason.
2. **Rulebook.** Read every agent instruction file that governs a changed file. Read in full
   the project docs the diff makes load-bearing: invariants, security, privacy, the touched
   spec, testing. Skim the rest.
3. **Baseline, before opening the diff.** Confirm the problem exists in the base snapshot.
   If it does not, or an existing utility already solves it, that is finding #1. Sketch two
   or three obvious approaches, one sentence each.
4. **Approach gate.** If the change matches a sketch, proceed. If it diverges, assume your
   sketch missed a constraint and look for it in the ticket, docs, history, and adjacent
   code. Found: note it under Verified. Not found: the approach question is the headline,
   and every line finding is provisional.
5. **Audit.** Read `references/audit.md` now and walk every axis that applies. Record each
   issue-shaped observation as a candidate with a one-line failure scenario. In full mode,
   also run the host's built-in review in a subagent, as one more source of candidates. Give
   it the path of the reviewed checkout. It runs every command there. `--no-host-reviewers` skips it.
6. **Occam pass** (full mode, `audit.md` § 6). Ask whether the change is more solution than
   the problem needs.
7. **Verify and sweep.** Read `references/verify.md` now. Give every Medium or higher
   candidate an independent verdict from a subagent that sees only the diff, the files, and
   the candidate. Then make one fresh-eyes sweep for what the list missed.
8. **Synthesize.** Read `../../assets/writing.md` and `references/report.md` now. Assign
   severities. Run the foundations pass of `audit.md` when it names a reason: a serious
   finding, a shared cause, your own doubt, or the round. A new finding or a proposal from it goes back through
   step 7. Then
   build the report. From round two it has the sections of `rounds.md`.
9. **Report.** Save the report and lint it with `<plugin root>/scripts/prose-lint.py`.
   Fix every finding in the text. Print the report and give its path. Use a structured
   findings tool once for Issues only if it respects the same posting limits.
   When authorized, post one PR comment. Its first line is "Reviewed commit" and the
   commit ID. Give its link. End your message to the user with any proposal as a decision
   card.

## Done when

Every item in `report.md` § Definition of done holds, with evidence. If one does not, go
back to the step that produces it.
