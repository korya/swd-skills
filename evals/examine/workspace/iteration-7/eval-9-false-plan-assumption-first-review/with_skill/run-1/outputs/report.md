# Examine: Retries with backoff and a token bucket (PR `korya-retry-backoff` → `main`)

Reviewed commit `46ce891`, first round, full mode. The default would be quick for eight files. I chose full because the change alters how the password reset page behaves, and that page is part of authentication.

## Headline

Merge with fixes, but step back on one assumption first. The plan says that every send runs in a background job (A2). The password reset page sends inside a web request that is killed after 10 seconds, and the new waits can pass that limit (H1). H1 carries a proposal: let the caller state how long it can wait.

## Approach fit

The change matches the obvious approach: retry on status codes inside the sender, with exponential backoff and `Retry-After`. It lacks the one element my sketch had in addition, a limit on the total wait. No constraint in #40, the plan, or the history explains that absence.

## Foundations

H1 started this pass, because a High finding survived verification. One assumption of the plan is false, and one decision rests on it.

| Check | Result |
|---|---|
| Does the change still solve #40, slice 1? | Yes for jobs. No for the reset page when the gateway asks for a long wait. |
| Requirements | The code decides silently how long a user of the reset page waits. The PR does not mention that page. |
| A1. `Retry-After` comes in seconds | Not checked. I have no access to the staging logs. M4 covers the other format. |
| A2. Every send runs in a background job | **False.** `backoffice/reset.py:10` says "Runs inside the HTTP request". The plan checked only `jobs/digest.py`. |
| A3. One process serves a tenant | Not checked. No code in the repo calls the limiter, see Q1. |
| "No caller changes" (plan, Approach summary) | **Does not hold.** The wait, the exceptions, and the returned statuses of `send` all changed. H1, M2, M3, and M4 are the effects on callers. |
| Sketched approaches, revisited | Backoff in the sender still fits. A queue would also fix H1, but #41 plans it for slice 2 and the pilot does not need it. |

The hole behind H1 is in the design. A smaller retry count in `reset.py` would not close it, because even one retry can wait as long as `Retry-After` asks. The next caller with a deadline would meet the same problem.

## Issues

### High (should fix before merge)

#### H1: The password reset page can wait past its 10-second limit, because the plan assumes that every send is a background job
- **Locator:** `arch: the retry wait inside Sender.send`
- **Changed anchor:** `notify/sender.py:39` and `notify/sender.py:45`. The false assumption is `docs/plan.md:10` (A2).
- **What:** `reset_password` calls `Sender(client).send(message)` inside the HTTP request (`backoffice/reset.py:13`). The web server kills a request after 10 seconds (`backoffice/reset.py:5-6`). The sender now waits up to 7.5 seconds by its own backoff, and as long as the gateway asks when `Retry-After` is present. `max_delay` does not limit that header.
- **Evidence:** I ran `reset_password` from both versions with a simulated clock and 120 ms per post. The user of a killed request sees neither "mail sent" nor the error text.

  | Gateway answers | `main` | This PR |
  |---|---|---|
  | 503 each time, `Retry-After: 3` | error page after 3.4 s | needs 12.6 s, killed at 10 s |
  | 429 once, `Retry-After: 10`, then 200 | "mail sent" after 0.1 s, but the mail is lost | needs 10.2 s, killed before the second post |
  | 503 each time, no header, 600 ms per post | error page after 4.8 s | needs 10.5 s, killed at 10 s |

  The PR's own numbers agree. It reports a p99 latency of 9.8 s and a worst-case wait of 31 s.
- **Verdict:** CONFIRMED. One 429 with `Retry-After: 10` is enough. The 10-second kill itself is documented in `reset.py` and not enforced by code in this repo.
- **Why High:** A user who cannot log in gets a dead page and does not know whether to try again. This happens under a flaky gateway, the case this PR is for. It needs no outage, so #47 does not cover it.
- **Fix:** Give the sender a limit on the total wait, and set it in `reset.py`. Correct A2 in the plan. Add a test that runs `reset_password` against a 429 with a long `Retry-After` and checks that it returns within the limit.
- **Cites:** `backoffice/reset.py:5-6` (request limit). `docs/plan.md` § Assumptions validated, A2.
- **Proposal:** (proposed, the owner decides) The caller states how long it can wait, for example `Sender(client, budget=5.0)`. Before each wait, the sender adds the next delay to the time already spent. If the sum passes the budget, it raises `DeliveryError` at once. The reset page sets a budget, and the digest job sets none and keeps the full backoff.
- **Removes:** H1. I ran this design in a scratch copy, and every reset case above returned the error page within 4 seconds. It does not remove M2, M3, or M4.
- **Costs:** One optional parameter and a clock in `Sender`, one changed line in `reset.py`, two tests, and a corrected plan. Some resets that a long wait would have delivered now show the error, and the user must try again. A post that hangs can still pass the limit until #44 adds timeouts.
- **Options:**
  - Change the design in this PR.
  - Split it off: merge the limiter now and the retry change after the budget exists.
  - Keep the design and write down that the reset page can be killed during the pilot.
- **Recommendation:** Change the design in this PR. This is slice 1 for an internal pilot, so a queue would be too much. The budget is small, and without it the slice makes the reset page worse under the failures it targets.

### Medium (fix now or as a follow-up)

#### M1: The benchmark table does not describe the settings that this PR ships
- **Locator:** `docs/BENCHMARKS.md:12`
- **What:** The table and the PR description give a worst-case wait of 31 s. The shipped defaults wait 7.5 s without a `Retry-After` header, and have no upper limit with one.
- **Evidence:** `retries=5` makes five posts and four waits: 0.5 + 1 + 2 + 4 = 7.5. The PR's own test asserts this sum (`tests/test_sender.py:21-22`). A base of 1 second with five waits gives 1 + 2 + 4 + 8 + 16 = 31. The load test may have run with those settings.
- **Verdict:** CONFIRMED for the mismatch. The reason for it is my inference.
- **Why Medium:** The 99.1% delivery success is the main argument for the merge. If other settings produced it, nobody has measured this code.
- **Fix:** State the settings of the measured run. If they differ from the defaults, run the load test again or change the defaults. Say "five attempts" instead of "retries five times".

#### M2: One tenant that keeps getting 429 now stops the digest for every later tenant
- **Locator:** `flow: notify/sender.py:40 → jobs/digest.py:9`
- **Changed anchor:** `notify/sender.py:34` (`jobs/digest.py` is unchanged)
- **What:** Previously a 429 returned to the caller, and the digest loop went on. Now a 429 that survives five attempts raises `DeliveryError`. `send_digests` does not catch it, so the loop ends.
- **Evidence:** I ran five tenants, where the second always gets 429. On `main` the job attempted all five and finished. On this branch it attempted `t1` and `t2`, then stopped with `DeliveryError: delivery failed with status 429`. A 503 that persists already stopped the job on `main`.
- **Verdict:** CONFIRMED.
- **Why Medium:** The remaining tenants get no digest that night. The trigger needs a 429 that outlasts all five attempts, which the backoff makes less likely.
- **Fix:** Catch `DeliveryError` per tenant in `send_digests`, continue, and report the failed tenants at the end. Add a test with one failing tenant in the middle of the list.
- **Cites:** `docs/plan.md` § Approach summary ("so no caller changes")

#### M3: A 5xx status outside the new list now counts as delivered
- **Locator:** `notify/sender.py:34`
- **What:** Previously every status of 500 or above was retried and then raised. Now only 500, 502, 503, and 504 are. Any other 5xx returns to the caller like a success, and both callers ignore the returned response.
- **Evidence:** With a gateway that always answers 501, 505, 520, or 529, `reset_password` on `main` returned "error: could not send the mail, try again". On this branch it returned "mail sent" after one post. No test covers a 5xx outside the list.
- **Verdict:** CONFIRMED. I do not know which of these statuses the gateway sends.
- **Why Medium:** The mail is lost and the page says that it was sent. The statuses are uncommon.
- **Fix:** Use `status == 429 or status >= 500` as the retry condition. This keeps the old guarantee and removes the list. Add a test with status 520.

#### M4: A `Retry-After` value that is not a plain number escapes as `ValueError`
- **Locator:** `notify/sender.py:45`
- **What:** `float(retry_after)` fails on an HTTP date, which RFC 9110 § 10.2.3 allows. A negative number fails later in `time.sleep`. Callers catch only `DeliveryError`.
- **Evidence:** A 503 with an HTTP date, followed by a 200, gave "mail sent" on `main`. On this branch `reset_password` stopped with `ValueError: could not convert string to float`. The digest loop has no handler either.
- **Verdict:** PLAUSIBLE. The failure is confirmed. The trigger needs a gateway or a proxy that sends a date, and A1 says that staging sends seconds.
- **Why Medium:** A header that the sender does not control turns a retryable answer into an unhandled error.
- **Fix:** When the value is not a finite number of zero or more, use the computed backoff. Add a test for a date and for a negative number.
- **Cites:** `docs/plan.md` § Assumptions validated, A1

### Low (defer)
- **L1** [`notify/sender.py:17`] The docstring says that `Retry-After` applies on 429 or 503, but the code applies it on every retryable status.
- **L2** [`notify/sender.py:20`] The `delay` argument of `Sender` is gone and the third positional argument now means `base`, but the PR announces only the removal of `FixedWindowLimiter`.

## Questions

- **Q1** [`notify/ratelimit.py:18`] Which code calls `allow`? Nothing in this repo does, on `main` or on this branch, and both callers of `Sender` bypass the limiter. If the caller lives elsewhere, what happens to a refused send? Do the web server and the job runner each keep their own bucket?
- **Q2** [`notify/ratelimit.py:12`] Is the lower sustained cap intended? The PR argues only against bursts. In a simulated hour, a tenant that sends a steady 80 per minute has 25% of its sends refused. The old limit of 100 per minute allowed all of them.
- **Q3** [`notify/sender.py:43`] Does the gateway client return headers that ignore case? With a plain dictionary, a lowercase `retry-after` is missed without an error.

## Suggestions

#### S1: Raise `DeliveryError` for every answer that is not a delivery
- **Locator:** `notify/sender.py:34-35`
- **What:** `send` returns a 400 to callers that never look at the response, so the reset page says "mail sent". `main` does the same.
- **Why it would be better:** A caller could then trust that a normal return means delivered. This also closes M3 for good. `test_4xx_other_than_429_is_not_retried` would have to expect the exception.

#### S2: Turn jitter on, or remove it
- **Locator:** `notify/sender.py:20-21`
- **What:** `jitter` defaults to 0.0 and no caller sets it, so `jitter` and `rand` have no effect. I checked #40 and the plan, and neither asks for jitter.
- **Why it would be better:** Without jitter, clients that fail together retry together. That matters little with one pilot worker. If it is meant for slice 2, add it there.

## Known limitations

- Transport errors and timeouts are not retried. This is acceptable because #44 plans them for slice 2 and the PR says so.
- Limiter state is lost on a restart and is not shared between processes. #41 covers it, and #40 says that slice 1 need not survive a restart.
- A long gateway outage still loses messages after the last attempt. #47 covers it, and #40 excludes it from the pilot.

## What was done well

- [`notify/sender.py:37-38`] The sender no longer sleeps after the last attempt. The old code waited one more second before it raised.
- [`notify/ratelimit.py:19-26`] The bucket refills from elapsed time and takes an injected clock. The limiter tests need no real waiting.
- [`docs/BENCHMARKS.md:15-16`] The document names the cost to tenants that burst, and says that three staging tenants met it.
- [`docs/plan.md:7-11`] The plan writes its assumptions down one by one. That made A2 quick to check.

## Verified

- **The problem exists on `main`.** The old sender returned a 429 without a retry, and the old limiter allowed 100 sends in the first second.
- **The described failure now works in a job.** A 503 or a 429 followed by a 200 is delivered, and `Retry-After: 3` waits 3 seconds.
- **The token bucket is correct.** It allowed 3,600 of 3,600 sends at a steady 60 per minute. Tenants have separate buckets.
- **The tests pass.** All 7 unit tests pass on this branch. The repo has no CI configuration.
- **The top three production risks have no test.** They are a caller with a deadline (H1), a changed outcome at the callers (M2, M3), and an unusual `Retry-After` (M4). No test imports `backoffice` or `jobs`.
- **The Occam pass found only S2.** The retry loop and the bucket are as small as the slice needs.
- **The gap sweep added L2 and Q3.**

## Not reviewed

- **Independent verdicts.** This run allowed no subagents. I verified each finding myself in a separate pass, so verification was single-context.
- **Host reviewers.** `--no-host-reviewers` was given.
- **Staging evidence.** I could not see the load test or the staging logs. The delivery, latency, and 429 numbers are the PR's claims.
- **The gateway client.** It is not in this repo.
- **Lint.** I did not run `make lint`, because it writes bytecode files into the repo.
- **Axes with nothing to check.** The diff adds no dependency, no migration, no personal data, and no new endpoint. A revert is enough to roll it back.
- **Project rules.** The repo has no agent instruction file and no security, privacy, or testing document. `README.md` and `docs/plan.md` were the only rules to judge against.

## Decisions for you

One decision. It does not stop this review, but it should be settled before the merge.

### D1. Should the password reset page get its own limit on how long it waits for the mail gateway?

**Why it matters.** The reset page sends its mail while the user waits, and the web server kills the request after 10 seconds. With the new retries, one "try again in 10 seconds" answer from the gateway is enough to pass that limit. The user then sees a dead page instead of "mail sent" or an error.

**Options.**
- **A. Add the limit in this PR.** The page shows its error text after about 5 seconds at most, unless a single post hangs. It costs one optional setting in the sender, one line in the reset page, and two tests. Some mails that a longer wait would have delivered need a second try by the user.
- **B. Merge the limiter now and the new retries later.** The reset page stays as it is today. The pilot runs without the better delivery rate until the second PR lands.
- **C. Merge as it is and write the limit down.** Nothing more to build now. Pilot users can meet the dead page whenever the gateway is flaky.

**I recommend A,** because the change is small and it worked in a scratch copy. There the page returned its error within 4 seconds in each of the three failures that now kill the request. A gives up the resets that only a long wait would deliver.

**If you do not answer:** the review stands as "merge with fixes", and the reset page problem stays open as its one High finding.

Next, the author answers the three questions and fixes the High finding before the merge.
