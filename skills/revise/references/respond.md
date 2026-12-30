# Responding: the table, the threads, the tickets

Read the table format at step 4. Use the reply rules at step 6 within the authorized scope.

## The decision table

Show this table to the user at step 4 and again in the final report. Above it goes the
step-back answer, in one or two sentences. For example: "Step back: not needed. The four
findings touch four unrelated places."

```markdown
| ID | Finding (reviewer's words, abridged) | Origin | Verdict | Evidence and justification |
|---|---|---|---|---|
| F1 | "handler swallows the timeout error" | PR | ACCEPT | regression, confirmed at api/poll.ts:88; fixed in <sha> |
| F2 | "switch the module to the Result pattern" | Ask | REJECT | violates nothing (checked conventions, security docs); rewrite exceeds PR intent |
| F3 | "N+1 query will hurt at scale" | Base | DEFER | real above ~10k rows (measured); current max 400; covered by #212 |
| F4 | "rename ambiguous `process()`" | PR | PARTIAL | ambiguity confirmed; renamed locally instead of the proposed repo-wide sweep |
```

Origin is PR, Base, or Ask, as `triage.md` defines them. A class from the step back gets
its own row with the ID C1. Its members name it in their verdict, such as "ACCEPT through
C1".

Counts up front: `2 ACCEPT, 1 PARTIAL, 3 REJECT, 1 DEFER, 1 NEEDS-INPUT`.

## Verdict only

For an assessment, the table must stand alone. Under it, give each finding two plain
sentences. The first says what the problem is, in the
user's words and not in the reviewer's shorthand. The second says what you would change,
or why you would change nothing. State any proposed next action separately. An answer to
a decision card resolves only that card.

## Reply where the feedback lives

When replies are authorized, answer forge review threads on those threads. The reviewer
should not have to find a session report to learn what happened to their comment. Per
thread, one reply:

- **ACCEPT or PARTIAL.** What changed and the commit that changed it. For PARTIAL, one
  sentence on where and why the fix diverges from the proposal.
- **REJECT.** The justification with its evidence, addressed to the argument, not the
  arguer. Quote the claim. Show what the code, spec, or measurement says. Respectful and
  specific. "Won't fix" with no reasoning is silence wearing a costume.
- **DEFER.** The acknowledgment, why not this PR, and the issue that covers it or the
  proposed ticket's title.

For a single PR comment, such as an `/examine` report, use one reply with the table.

Fetch and reply through the forge's CLI. On GitHub, `gh api` reaches review-comment threads
and `gh pr comment` posts the PR-level summary. Feedback that arrived as pasted text or
another agent's report is answered in the session report only. Never post to a PR the
feedback did not come from.

## DEFER: a link first, a draft second

A DEFER that an open issue or a milestone covers needs only the link. The reply names
it. Add a comment to that issue only when the user asks.

A DEFER with no home gets a ready-to-file draft in the report. A finding of Medium
severity or above gets a title and a two-paragraph body. The body gives the finding, the
evidence for its reality, and why it was deferred. It ends with a pointer back to the PR
and thread.
A lesser finding gets a title and one sentence.

**Proposed, never filed.** Creating
issues needs the user's explicit say-so, and the reply on the thread says "proposed",
not "filed", until then.

## The report

An inverted pyramid. The step-back answer, the counts and the table first. A class comes
with its four parts from `step-back.md`. Then give any ticket drafts, commits,
checks, PR updates and CI results. End with any open NEEDS-INPUT questions as decision
cards per `../../../assets/decisions.md`.
