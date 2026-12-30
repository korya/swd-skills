# Examine: retries with backoff and a token bucket (`korya-retry-backoff` against `main`)

Reviewed commit `fffd8e2b6a43792b6b84b4db62a5d86d90df99cd`. Round 1, full mode. I chose full because the changed `send` carries the password reset mail. Nothing was posted.

## Headline

Merge with fixes, but step back first on plan assumption A2, "Every send runs in a background job". It is false. The password reset sends its mail inside an HTTP request that the server kills after 10 seconds (H1).

## Approach fit

The change matches the obvious approach, which is backoff on 429 and 5xx, support for `Retry-After`, and a token bucket per tenant. My sketch also had a limit on the total wait, set by the caller. I searched the plan, issue 40, and the history for a reason to leave that out. The only reason is A2.

## Foundations

The pass ran because H1 is High. One assumption fails, and the fix fits inside the current design.

- **Problem.** Issue 40 asks slice 1 for retries on status codes and a token bucket per tenant. The retries work for the digest job. For the password reset they make a flaky gateway worse than before (H1).
- **Requirements.** Neither the issue nor the plan says how long a caller may wait. That is the gap behind H1.
- **A1, `Retry-After` arrives in seconds.** Not checked. The staging logs are not in the repository. M4 covers the case where it does not hold.
- **A2, every send runs in a background job.** False. The plan checked `jobs/digest.py` and missed `backoffice/reset.py:13`, which was already on `main`.
- **A3, one process serves a tenant.** Doubtful for the same reason. The reset runs in the web server and the digest runs in the job runner. No failure follows today, because neither one calls the limiter (M2).
- **Other approaches.** A background queue for the reset mail would also remove H1. It belongs to the durable queue of #41 in slice 2. I make no redesign proposal, because a time limit is enough for this slice.

H1 is a hole in the design, not a slip in one line. Any future caller with a deadline meets the same problem until `send` accepts a limit.

## Issues

### High (should fix before merge)

#### H1: The password reset can wait past its 10-second request limit
- **Locator:** `arch: retry waits inside Sender.send, on the path backoffice/reset.py:13 → notify/sender.py:39`
- **Changed anchor:** `notify/sender.py:39` and `docs/plan.md:10`
- **What:** `reset_password` calls `send` inside the HTTP request. The web server kills a request that runs longer than 10 seconds (`backoffice/reset.py:5-6`). The new retry loop can sleep longer than that, so the user sees neither "mail sent" nor the error message.
- **Evidence:** I ran `reset_password` on both commits with a fake clock and 0.12 seconds per post. The table shows when the function returned.

  | Gateway answer | `main` | this PR |
  |---|---|---|
  | 503 every time, no header | 3.36 s | 8.10 s |
  | 503 every time, no header, 0.6 s per post | 4.80 s | 10.50 s |
  | 503 every time, `Retry-After: 3` | 3.36 s | 12.60 s |
  | 503 every time, `Retry-After: 8` | 3.36 s | 32.60 s |
  | 429 once with `Retry-After: 12`, then 200 | 0.12 s | 12.24 s |

  The PR's own p99 latency is 9.8 s, which leaves 0.2 s before the kill.
- **Verdict:** CONFIRMED. The call path and the waits are proven by the runs. The 10-second kill comes from the comment and constant in `backoffice/reset.py`, and I could not observe the web server itself.
- **Why High:** The failure happens exactly when the gateway is flaky, which is the case this PR targets. On `main` the user got a clear error within a few seconds. Now the request dies and holds a web worker until then.
- **Fix:** Give `Sender` an optional limit on the total time of one `send`, posts included. Raise `DeliveryError` when the next wait would pass it. Set it well below `REQUEST_TIMEOUT_SECONDS` in `reset.py`, and leave it unset in the digest job. Lower `retries` alone is not enough, because one `Retry-After` can exceed the limit. Correct A2 in the plan, and add a test that runs `reset_password` against a gateway that keeps answering 503. I tried this fix in a copy with a 5-second limit. Every numeric case above then returned the error message within 4 seconds.
- **Cites:** `docs/plan.md` § Assumptions validated (A2), `backoffice/reset.py:5-6`

### Medium (fix now or as a follow-up)

#### M1: One throttled tenant now stops the nightly digest for all later tenants
- **Locator:** `flow: jobs/digest.py:9 → notify/sender.py:40`
- **Changed anchor:** `notify/sender.py:4` (429 joins the retryable set)
- **What:** `send` used to return a 429 response, and the digest loop went on. Now `send` raises `DeliveryError` after five 429 answers. The loop does not catch it, so the job ends there.
- **Evidence:** I ran the digest for five tenants, with 429 on every post for the second one. On `main` the job posted to all five. On this branch it posted to `t1` and `t2`, then raised `DeliveryError: delivery failed with status 429`.
- **Verdict:** CONFIRMED. The same abort already existed on `main` for 503, so this PR widens it to 429.
- **Why Medium:** Tenants miss a digest because of another tenant's throttling. It needs five 429 answers in a row for one message.
- **Fix:** Catch `DeliveryError` per tenant in `send_digests`, record the failure, and continue. Add a test with one failing tenant. The plan's sentence "no caller changes" then needs a correction.

#### M2: No send in this repository goes through the limiter
- **Locator:** `notify/ratelimit.py:18`
- **What:** Only the tests call `TokenBucketLimiter.allow`. `Sender.send`, the password reset, and the digest job never use it. The PR says bursting tenants are now throttled after 20 sends, and nothing here does that.
- **Evidence:** `git grep` finds `allow(` only in `notify/ratelimit.py` and `tests/test_ratelimit.py`. The same was true of `FixedWindowLimiter` on `main`.
- **Verdict:** PLAUSIBLE. The missing call is confirmed. A caller outside this repository may exist, since the staging test saw throttling.
- **Why Medium:** Without an outside caller, the 429 half of the problem is not solved. With one, that caller fails on import, because `FixedWindowLimiter` is gone without an alias.
- **Fix:** Name the call site in the description, and link the change that moves it to the new class. If there is none, call `allow` before each post. Also correct `docs/BENCHMARKS.md:16`. It says tenants "drain at one per second", but `allow` returns `False` and queues nothing.

#### M3: A 5xx outside the list now counts as delivered
- **Locator:** `notify/sender.py:34`
- **What:** The old code treated every status of 500 or above as a failure. The new set holds only 500, 502, 503, and 504. Any other 5xx returns to the caller without a retry or an error, and the password reset then shows "mail sent".
- **Evidence:** I ran `reset_password` with 501, 505, 507, 520, 522, 524, and 529. On `main` each one gave the error message. On this branch each one gave `'mail sent'` after a single post.
- **Verdict:** CONFIRMED. Nothing in the repository says which 5xx codes the gateway or a proxy in front of it sends.
- **Why Medium:** The message is lost and the user is told it was sent. The trigger is a less common status code. The description does not mention this change.
- **Fix:** Retry on 429 and on every status of 500 or above. If a code should not be retried, raise `DeliveryError` at once instead of returning. Add a test with 520. A 400 also shows "mail sent", on both commits. Raising for every status of 400 or above would close that too.

#### M4: `Retry-After` is used with no upper limit and no check of its format
- **Locator:** `notify/sender.py:45`
- **What:** `_delay` returns `float(retry_after)` as it is. `max_delay` does not apply to it. A value that is not a number raises `ValueError`, which no caller catches.
- **Evidence:** With `Retry-After: 3600` on every answer, one `send` slept for 14,400 seconds. With an HTTP date it raised `ValueError: could not convert string to float: 'Wed, 30 Dec 2026 23:59:59 GMT'`. RFC 9110 § 10.2.3 allows both forms.
- **Verdict:** PLAUSIBLE. The code behaves this way in the runs. The trigger depends on what the gateway sends, and A1 reports only seconds in staging.
- **Why Medium:** One header can hold the digest job for hours, and the digest will have no time limit after H1 is fixed. It also breaks the 31-second worst case in the description.
- **Fix:** Raise `DeliveryError` when the header asks for more than a set maximum. Do not retry earlier than the gateway asked. Fall back to the computed backoff when the value is not a non-negative number. Test both cases.

## Questions

- **Q1** [docs/BENCHMARKS.md:12] Which settings produced the new column? The default waits add up to 7.5 seconds, as `tests/test_sender.py:22` asserts. The table says 31 seconds. That is the sum of 1, 2, 4, 8, and 16, which needs `base=1.0` and six attempts. If the run used other settings, the 99.1% does not describe the defaults in this PR.

## Suggestions

#### S1: Leave out `jitter` and `rand` until something uses them
- **Locator:** `notify/sender.py:20-21`
- **What:** `jitter` defaults to 0.0, no caller sets it, and no test covers it.
- **Why it would be better:** `Sender` loses two parameters that have no effect today. I checked this against A3 and issue 40. The pilot has a single worker, so retries from many workers cannot line up yet. Slice 2 can add jitter with a real value.

## Gaps

- The description names the removal of `FixedWindowLimiter`. It does not say that the `delay` argument of `Sender` is gone too. No caller in this repository passes it.
- No test checks that a bucket stays at `burst` after a long idle time. The code does this correctly.

## Known limitations

- **Transport errors and timeouts are not retried (#44).** The PR and issue 40 leave them to slice 2. A post that hangs can still pass the 10-second limit after H1 is fixed.
- **The limiter state lives in one process and is lost on restart (#41).** Issue 40 accepts this for the pilot.
- **There is no behaviour for a gateway outage (#47).** Issue 40 says slice 1 does not have to survive one.

## What was done well

- [notify/sender.py:37] The loop no longer sleeps after the last attempt. On `main` that added a second of waiting before every error.
- [notify/sender.py:4] A 429 is now a failure that gets a retry. On `main` it returned as if the mail was delivered.
- [notify/ratelimit.py:20-25] The bucket refills from elapsed time and needs no timer. The injected clock keeps the tests fast and exact.
- [docs/plan.md:7-11] The plan writes its assumptions down with the check behind each one. That made A2 quick to test.

## Verified

- **The problem exists on `main`.** The old loop made three posts one second apart and did not retry 429. The old window allowed 100 sends in the first second.
- **Tests.** All 7 unit tests pass on the reviewed commit. CI results were not available.
- **Backoff.** The default waits are 0.5, 1, 2, and 4 seconds. `Retry-After` in seconds replaces them, as described.
- **Top three production risks.** They are a reset past its request limit (H1), a digest that stops early (M1), and lost mail reported as sent (M3). No test covers any of them.
- **Occam pass.** S1 is the only result. The token bucket fits the burst problem and adds no dependency.
- **Security, privacy, and dependencies.** The diff adds no endpoint, secret, personal data field, or package.
- **Reversibility.** The change stores no data, so a revert restores the old behaviour.
- **Gap sweep.** A second pass over the removed lines gave the two entries under Gaps and no new Issue.

## Not reviewed

- **Independent verification.** No subagent was allowed. I checked each candidate myself in a separate pass, so all verdicts come from a single context.
- **Host review.** `--no-host-reviewers` skipped it.
- **Architecture and convention rules.** The repository has no `AGENTS.md`, `CLAUDE.md`, or guideline file to check against.
- **The HTTP client.** It is not in the repository. `send` now reads `headers` on the client's response, and I could not check that every client provides it.
- **The benchmark.** The load test and its raw results are not in the repository, so its numbers are the PR's claims.
- **Repository state.** The checkout is unchanged, and my experiment copies are deleted. I ran the unit tests of my patched copy from inside that copy, although this run told me to use only the repository directory.
