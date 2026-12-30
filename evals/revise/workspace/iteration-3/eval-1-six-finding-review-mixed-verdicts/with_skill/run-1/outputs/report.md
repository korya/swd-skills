# Revise report: korya-retry-backoff, round 1

**Step back:** the overall approach holds, but finding 1 was one case of a wider hole in the code. Four other `Retry-After` values also crashed `send`, so one fix now covers them all. The two restructure requests (4b and 5) do not show a wrong approach. The code has one delay strategy, and `main` already sleeps in the same loop.

**Two things need you before the merge.** Review item 6 needs a product decision (D1). I also found a regression that the reviewer missed: some 5xx failures now look like successful sends (D2).

Counts: 2 ACCEPT, 0 PARTIAL, 2 REJECT, 2 DEFER, 1 NEEDS-INPUT. The F numbers are the reviewer's own item numbers, and item 4 is split in two.

| ID | Finding (reviewer's words, abridged) | Origin | Verdict | Evidence and justification |
|---|---|---|---|---|
| C1 | Class: a `Retry-After` value that is not a number of seconds crashes `send` | PR | ACCEPT | An HTTP-date, an empty value, `-1`, `nan`, and `inf` all raised on the branch. On `main` each one was retried and returned 200. Fixed in 96645cc. |
| F1 | "`float(retry_after)` will raise `ValueError` when the gateway sends the HTTP-date form" | PR | ACCEPT through C1 | Must-fix: the same 503 has a worse outcome than on `main`. Falls back to the computed backoff, one of the reviewer's two options. |
| F2 | "no guard against a negative or zero `rate`" | Ask | REJECT | No code in the repo passes one. A bad rate blocks sends (20 of 60 allowed at 0, 10 of 60 at -1), so it never exceeds the cap. |
| F3 | "the buckets live in process memory ... needs a shared store (Redis)" | Base | DEFER | `main` counts in process memory too. Two instances allow 100 + 100 there and 20 + 20 here. Ticket draft below. |
| F4a | docstring says "on 429 or 503", but `_delay` reads the header for every retryable status | PR | ACCEPT | Confirmed: a 500 with `Retry-After: 3` waits 3 s. The docstring was wrong, not the code. Fixed in 96645cc. |
| F4b | "should become an explicit `RetryPolicy` class hierarchy" | Ask | REJECT | One strategy, one caller, and five lines in `_delay`. An abstraction for one caller is oversized. |
| F5 | "the whole sender should move to `asyncio`" | Base | DEFER | `main` sleeps in the same loop. The change breaks the contract of `send`. The claim that every client here is async cannot be checked in this repo. Ticket draft below. |
| F6 | "I cannot tell ... whether product agreed" to 60 per minute | PR | NEEDS-INPUT | No decision in the docs, the commits, or the PR body. Nothing changed. See D1. |

## The class, C1

- **Class:** `send` trusted any `Retry-After` value from the gateway to be a usable number of seconds.
- **Level:** implementation, in code that this PR added.
- **Members:** F1, plus four values that I found by running them. This is the first round, so there are no earlier members.
- **Class fix:** `_delay` uses the header only when it is all digits. This is one changed condition, smaller than a date parser, which would still have crashed on the other four values.

The fix has a cost. After a date-form header, the retry can come sooner than the gateway asked.

## Found while validating, not changed

No review finding covers these two, so I did not touch them.

- **Some 5xx failures now look like success.** On `main`, a 501, 505, or 520 ended in `DeliveryError`. On this branch it returns to the caller as a normal response, with no retry. See D2.
- **The 31 s worst case does not match the code.** The default backoff waits 7.5 s in total, and a long `Retry-After` has no upper limit. See D3.

## Ticket drafts, not filed

I could not search the issue tracker from here. Check for duplicates before you file.

**Share per-tenant limiter state across workers** (for F3)

> The rate limiter keeps its counts in process memory, so each worker enforces the cap on its own. Two limiter instances with one tenant allowed 100 + 100 sends on `main` and 20 + 20 on korya-retry-backoff. With N workers, a tenant can send N times the cap.
>
> The korya-retry-backoff PR did not introduce this, and a shared store adds a network dependency to every send. That is why it was deferred. First confirm how many workers serve one tenant in production. Source: item 3 of the review of that PR.

**Decide whether the sender should be async** (for F5)

> `Sender.send` blocks its worker while it waits between retries, so check whether its callers are async before changing its contract.

## Commit, checks, PR

- **Commit:** 96645cc, `fix(notify): Fall back to backoff on an unusable Retry-After`. It is pushed to `origin/korya-retry-backoff`.
- **Checks:** `make test` passes with 8 tests, and `make lint` passes. The new test fails for all five values on the old code.
- **Stale statements:** I searched the docs, the README, and the code for the old behavior. One was fixed (the docstring) and one is flagged (31 s at `docs/BENCHMARKS.md:12`). The branch adds no new IDs.
- **PR body:** two edits in `pr-body.md`. It now says which form of `Retry-After` is honored. It also says that a final 429 now raises `DeliveryError`, which the description had left out. The 31 s row is unchanged until D3 is answered.
- **Replies:** drafted in `replies.md`, not posted.
- **CI:** unavailable here, so I stopped after the push.

## Decisions for you

D1 stops the work on review item 6. The other three decisions, D2 to D4, have defaults, but I would not merge before D2 is answered.

### D1. Did product agree to lower the per-tenant cap from 100 to 60 messages per minute?

**Why it matters.** A tenant that sends between 61 and 100 messages every minute works today and will be throttled after this PR. The reviewer asked for the decision, and nothing in the repo or the PR records one.

**Options.**
- **A. Keep 60.** You link the product decision, and I add the link to the PR. Busy tenants lose up to 40 messages per minute of quota.
- **B. Go back to 100 per minute, with the burst of 20.** Tenants keep their sustained quota. The load test must run again, because its results were measured at 60.

**I recommend B unless you can link a decision,** because a retry fix should not cut a tenant's quota without an agreement. B gives up the measured drop in 429 responses (1,840 to 12 per 10,000 sends) until the new run.

**If you do not answer:** the work waits here. The code stays at 60 and the review item stays open.

### D2. Should I make this PR treat every 5xx status as a failure again?

**Why it matters.** The sender on `main` retried every 5xx status and then raised `DeliveryError`. This branch does that only for 500, 502, 503, and 504. Any other status, such as 501, 505, or 520, comes back as a normal response. A caller that relies on the exception then loses the message silently.

**I recommend yes.** It is a small change to one condition, plus a test. A 501 would then be retried although a retry rarely helps, exactly as on `main`.

**If you do not answer:** I change nothing, and the regression stays in the PR.

### D3. How long may one message wait when the gateway asks for a long pause?

**Why it matters.** The sender waits as long as the gateway's `Retry-After` header says, with no limit. A header of 3600 seconds blocks the worker for an hour per retry, up to four hours per message. On `main` the same message failed after 3 seconds. The PR promises a worst case of 31 seconds, and I cannot reproduce that number from the code.

**Options.**
- **A. Give up early.** If the gateway asks for more than 16 seconds (the existing `max_delay`), `send` raises `DeliveryError` at once and the caller decides. The total wait is then at most 64 seconds. It takes a few lines and a test.
- **B. Keep waiting as long as asked.** No code change. The PR and `docs/BENCHMARKS.md` must then say that the wait has no upper limit.

**I recommend A,** because a blocked worker sends nothing for any tenant. A gives up messages that a long wait would have delivered.

**If you do not answer:** the code stays as in B, and the 31-second claim stays uncorrected.

### D4. What stage is this package at?

**Why it matters.** The stage sets how strict a review should be, and neither the README nor the PR states it. No verdict in this round depends on the answer.

**I recommend one line in the README,** such as "Stage: internal tool for the Acme back office, early production". Correct the wording if it is wrong.

**If you do not answer:** I add nothing and keep treating the package as a small internal tool, as the README describes it.

Next, I apply your answers on the same branch and update the reply to review item 6.
