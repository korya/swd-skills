# Examine: Retry with backoff and throttle tenants with a token bucket (`korya-retry-backoff` against `main`)

Reviewed commit `e0e94b5bbf4dcea5082aed53341c4db62baa5811`, merge-base `2795559`. This is the first review.
The mode is **full**, chosen by default because the change alters how the password reset sends its mail.
Host reviewers were off by request.

## Headline

**Hold.** The plan lets `Sender.send` wait because "every send runs in a background job", but the password reset calls it inside a 10-second HTTP request.
Go back to that decision before you polish the retry code.

## Approach fit

**APPROACH DISPUTED: who decides how long a send may wait, the sender or its caller?**

The backoff and the token bucket match the obvious approaches. The dispute is about the decision in `docs/plan.md` § Approach summary: "The retry loop stays inside `Sender.send`, so no caller changes."
That decision rests on assumption A2. A2 checked `jobs/digest.py` and missed the only other caller, `backoffice/reset.py`.

The two callers need different things:

| Caller | Time it has | What it needs after a failure |
|---|---|---|
| `backoffice/reset.py` | 10 s, inside a request | a fast, honest error on the page |
| `jobs/digest.py` | no deadline | keep going with the next tenant |

I compared four ways to settle it against the slice 1 scope in #40:

| Option | Fits slice 1? |
|---|---|
| The caller passes a wait budget to `send` | Yes. No queue is needed, and the page keeps its "mail sent" or error answer. |
| The reset constructs `Sender` with fewer retries | Partly. One `Retry-After` header can still exceed 10 s. |
| The reset hands the mail to a background job | Not yet. The durable queue is #41, and the page could no longer report a failure. |
| Keep the wait as it is | No, unless the reset stays off this code during the pilot (Q1). |

I recommend the wait budget now, and the background job as a question for slice 2.
Correct A2 in the plan first, then choose the retry numbers for each caller.
H1, M1 and M2 all depend on this decision. Treat every finding below as provisional until it is made.

## Issues

### High (should fix before merge)

#### H1: The password reset can wait past its 10-second limit, so the user gets no answer
- **Locator:** `flow: backoffice/reset.py:13 → notify/sender.py:39 → notify/sender.py:45`
- **Changed anchor:** `notify/sender.py:32-39` and `docs/plan.md:10` (`reset.py` is unchanged)
- **What:** `reset_password` calls `Sender(client).send(message)` inside the HTTP request. The web server kills a request after 10 seconds (`reset.py:5-6`). The new retry loop can wait longer than that, and then the page shows neither "mail sent" nor the error.
- **Evidence:** I ran `reset_password` on both versions with a fake clock. The wait excludes the time of the posts.

  | Gateway answer | Wait on `main` | Wait on this branch |
  |---|---|---|
  | 503 each time, no header | 3.0 s | 7.5 s |
  | 503 each time, `Retry-After: 3` | 3.0 s | 12.0 s |
  | 503 each time, `Retry-After: 5` | 3.0 s | 20.0 s |
  | one 429 with `Retry-After: 60`, then 200 | 0 s | 60.0 s |

  A1 in the plan says the gateway sends `Retry-After` on 429 and 503. The PR's own table reports a p99 of 9.8 s and a worst case of 31 s. No test covers either caller.
- **Verdict:** CONFIRMED. The endpoint existed in the base commit `2795559`, before the plan was written. The kill itself is taken from the comment at `reset.py:5`.
- **Why High:** On `main` the waits took at most 3 s, so the user always got an answer. Now repeated waits of 3 s or more, set by the gateway, end in a killed request. A throttling gateway is the case this PR targets. A load-bearing assumption of the plan is false.
- **Fix:** Settle the approach question above. For slice 1, add a wait budget to `send`, and raise `DeliveryError` at once when the next wait would exceed it. I tried this outside the repo with a 6-second budget. The four cases above then waited 6 s or less and returned the error text. Add a test that runs `reset_password` against a throttling gateway, and correct A2.
- **Cites:** `docs/plan.md` § Assumptions validated, A2. No project rule covers testing.

### Medium (fix now or as a follow-up)

#### M1: `Retry-After` controls the wait without a cap, and a date value crashes the send
- **Locator:** `notify/sender.py:43-45`
- **What:** `return float(retry_after)` skips `max_delay`. A long value blocks the caller for that long, up to four times. A date value raises `ValueError`, which `except DeliveryError` in the reset does not catch.
- **Evidence:** `Retry-After: 3600` made one send wait 3,600 s. A date value gave `ValueError: could not convert string to float: 'Thu, 31 Dec 2026 07:28:00 GMT'`. On `main`, the same 503 was retried and delivered.
- **Verdict:** PLAUSIBLE. The code path is confirmed. The trigger depends on what the gateway sends. A1 rests on one day of staging logs and gives no largest value.
- **Why Medium:** It needs an unusual header. The cost is then high, because the pilot runs a single worker (A3) and one long wait stops every tenant.
- **Fix:** Give up with `DeliveryError` when the header asks for more than the allowed wait. Fall back to the computed delay when the value does not parse. Test both cases.
- **Cites:** RFC 9110 §10.2.3 allows both seconds and a date. There is no project rule.

#### M2: One throttled tenant now stops the nightly digest for every tenant after it
- **Locator:** `flow: notify/sender.py:34-40 → jobs/digest.py:9`
- **Changed anchor:** `notify/sender.py:4` (429 is now retried, and then raised)
- **What:** Previously a 429 was returned and the digest loop continued. Now five 429 answers raise `DeliveryError`. `send_digests` does not catch it, so the loop ends.
- **Evidence:** I ran five tenants with the second one always answering 429. On `main`, tenants 1, 3, 4 and 5 got their digest. On this branch only tenant 1 did.
- **Verdict:** CONFIRMED. The loop already stopped on repeated 503 answers on `main`. Only the 429 case is new.
- **Why Medium:** It needs five throttled answers in a row. The remaining tenants then get nothing, and a rerun sends duplicates to the earlier ones.
- **Fix:** Catch `DeliveryError` per tenant in `send_digests`, record it, and continue. The plan's "no caller changes" does not hold here either.

#### M3: Some 5xx answers now count as delivered, and the reset page says "mail sent"
- **Locator:** `notify/sender.py:34-35`
- **What:** `main` retried every status of 500 and above, then raised. The new list holds only 500, 502, 503 and 504 of the 5xx range. Any other 5xx answer is returned like a success, and neither caller reads the returned status.
- **Evidence:** With the gateway always answering 501, 505, 507, 520, 522 or 529, `reset_password` returned `'mail sent'` after one call. On `main` it returned the error text after three calls.
- **Verdict:** PLAUSIBLE. The regression is confirmed in code. Whether this gateway or a proxy before it sends such a status is unknown.
- **Why Medium:** It is an edge status, but the loss is silent and the user is told the opposite.
- **Fix:** Treat 429 and every status of 500 and above as a failure. If some 5xx answers should not be retried, raise for them at once. Add a test with a status outside the list.

#### M4: Nothing in the repo calls the limiter, so neither caller is throttled
- **Locator:** `arch: notify/ratelimit.py`
- **Changed anchor:** `notify/ratelimit.py:18-26`
- **What:** The PR says tenants "are now throttled after 20". Only the tests call `allow`. `Sender.send`, the reset and the digest never ask the limiter.
- **Evidence:** `git grep "\.allow("` finds matches in `tests/test_ratelimit.py` only. `docs/BENCHMARKS.md:16` says tenants "drain at one per second", but `allow` only returns `False`. No code holds or drains a refused message.
- **Verdict:** CONFIRMED for this repo. Code outside the repo may call the limiter, and `main` had the same gap.
- **Why Medium:** This is no regression. The 429 problem that the PR sets out to fix stays unsolved for the callers we can see.
- **Fix:** Name the code that calls `allow`, or add the call in this slice. State in the plan what happens to a refused message: dropped, delayed, or returned to the caller.

#### M5: The benchmark's worst case does not describe the shipped code
- **Locator:** `doc: docs/BENCHMARKS.md, row "Worst-case wait per message"`
- **What:** The PR and the benchmark say 31 s. The shipped defaults wait 7.5 s without a header, and have no upper limit with one.
- **Evidence:** The waits are 0.5, 1, 2 and 4 s, and `tests/test_sender.py:21` states the same sum. The figure 31 equals 1 + 2 + 4 + 8 + 16, which is five waits from a base of 1.0. The shipped base is 0.5, with four waits.
- **Verdict:** CONFIRMED for the mismatch. I infer that the load test may have used other settings. The figure could also be a sum of `Retry-After` waits.
- **Why Medium:** The 99.1% success rate and the 9.8 s p99 come from the same table. If the settings differed, those numbers do not support this code.
- **Fix:** Rerun the load test on this commit, or record the settings that were used. State the worst case with and without `Retry-After`.

### Low (defer)
- **L1** [`notify/sender.py:16-17`] The docstring says the delay is capped at `max_delay` and that the header applies to 429 or 503. Jitter is added after the cap, and the header also applies to 500, 502 and 504.
- **L2** [`notify/sender.py:20`] The `delay` argument is gone and its position now means `base`, but the PR only announces the removal of `FixedWindowLimiter`.

## Questions
- **Q1** [`scope: PR`] Does the back office run this code during the pilot? #40 limits slice 1 to three staging tenants, but nothing in the diff keeps the password reset on the old behaviour. If it is excluded, say how, and H1 becomes a condition for slice 2.
- **Q2** [`notify/ratelimit.py:12`] Why 60 per minute? A tenant that sends a steady 80 per minute was within the old cap. In a one-hour simulation the new limiter refused 1,181 of its 4,800 sends. Does the 99.1% count refused sends as lost?
- **Q3** [`notify/sender.py:43`] Which client is used in production, and are its header names case-insensitive? With a plain dictionary and the key `retry-after`, the header was ignored.
- **Q4** [`notify/sender.py:32-33`] Does the gateway drop duplicates? A 502 or 504 may arrive after the message was accepted, and a message can now be posted five times instead of three.

## Suggestions

#### S1: Turn jitter on, or remove its two parameters
- **Locator:** `notify/sender.py:20-21`
- **What:** `jitter` defaults to 0.0 and no caller sets it, so `jitter` and `rand` have no effect today.
- **Why it would be better:** Senders that fail together also retry together, and jitter spreads them out. The pilot runs one worker (A3), so removing both until slice 2 is also reasonable. I found no constraint in the plan or #40 that asks for an unused option.

## Gaps
- The load-test script and the staging logs behind A1 are not in the repo or linked, so nobody can repeat the numbers.
- `make lint` covers `notify` and `tests` only. It skips `backoffice` and `jobs`, as it did before this PR.

## Known limitations
These are accepted for slice 1 in #40 and in `docs/plan.md` § Out of scope. I raise no finding on them.
- Transport errors and timeouts are not retried (#44).
- The limiter state lives in one process, and a restart loses pending retries (#41).
- The sender does not survive a gateway outage (#47).

## What was done well
- [`docs/plan.md:9-11`] The plan writes down each assumption and how it was checked. That made the error in A2 quick to find.
- [`docs/BENCHMARKS.md:6-16`] The slower p99 and the three affected tenants are stated openly next to the gains.
- [`notify/sender.py:37-38`] The sender no longer sleeps after the last attempt, which `main` did for nothing.
- [`notify/sender.py:4`] A lasting 429 is now an error. On `main` the reset page said "mail sent" when the gateway had refused the message.
- [`notify/ratelimit.py:20-26`] The bucket keeps partial tokens after a refusal, and the injected clock makes the tests exact.

## Verified
- **The problem is real on `main`.** The old sender returned a 429 as if it were delivered, and the old window allowed 100 sends in the first second.
- **Sketches made before the diff.** They were backoff in the sender with a time limit, retries outside the request, and a token bucket asked before each post. The PR matches the first without the limit, and the third without the call.
- **The retry fix works for its target.** A 429 followed by a 200 is now delivered.
- **The unit tests pass.** All 7 tests passed on this commit.
- **The top three production risks have no test.** They are a wait past the request limit (H1), an unusual `Retry-After` value (M1), and an unlisted 5xx status (M3).
- **Refuted: the bucket loses tokens when it refuses.** `ratelimit.py:21-23` stores the refilled amount and the new time together.
- **Refuted: the bucket exceeds its burst.** `min(float(self.burst), ...)` at `ratelimit.py:21` caps it. In a simulated run, 100 sends per second for 10 s let 29 through.
- **Security, privacy and dependencies.** The diff adds no endpoint, no secret, no stored personal data and no dependency.
- **Rollback.** A code revert is enough, because no stored data changes. There is no switch to turn the new behaviour off.
- **Occam pass.** S1 is its only result. The rest of the change is proportionate to the problem.

## Not reviewed
- **Independent verdicts.** This run allowed no subagents. I checked each finding myself in a separate pass, so verification was single-context.
- **Host reviewers.** They were skipped by request.
- **CI results.** None were available for this run.
- **The real gateway, the real client and the staging load test.** I had no access to them.
- **Project rules.** The repo has no agent instruction file and no document on invariants, security or testing.
