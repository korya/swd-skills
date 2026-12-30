# Examine: Retry with backoff and throttle tenants with a token bucket (`korya-retry-backoff` → `main`)

## Headline

Merge with fixes: `send` now returns some 5xx responses as if they were delivered, and a `Retry-After` header can block it for any length of time.

Reviewed commit `c05a5b2`, round 3, in quick mode. Quick is the default here: 7 changed files, and no migration, auth, payment, personal data, dependency or infra change. Nothing was posted (`--no-post`).

## Approach fit

The change matches the obvious approach: exponential backoff that honors `Retry-After`, plus a token bucket per tenant.

## Issues

### High (should fix before merge)

#### H1: A 5xx outside the four listed codes returns as a normal response
- **Locator:** `notify/sender.py:35`
- **Changed anchor:** `notify/sender.py:5`, the new `RETRYABLE` set
- **What:** `main` retried every status from 500 up and then raised `DeliveryError`. The branch retries only 429, 500, 502, 503 and 504. Any other 5xx now returns on the first attempt, with no retry and no exception.
- **Evidence:** I ran the same script on both versions.

  | Gateway answers | `main` | this branch |
  |---|---|---|
  | 522, then 200 | returns 200 after 2 calls | returns 522 after 1 call |
  | 522 every time | raises `DeliveryError` after 3 calls | returns 522 after 1 call |

  Statuses 501, 505, 507, 520, 524 and 529 also return after 1 call.
- **Verdict:** PLAUSIBLE. The behavior is reproduced. The repository does not show whether this gateway or a proxy in front of it sends such a status.
- **Why High:** The message is lost without an exception, and lost messages are the problem this PR sets out to fix. The README names `DeliveryError` as the failure signal. The description does not mention the narrower rule, and no test covers it.
- **Fix:** Restore the old rule and add 429 to it: `if response.status != 429 and response.status < 500: return response`. Drop `RETRYABLE`. Add a test for `[522, 200]` and one for a permanent 522. The current tests pass with this edit.

### Medium (fix now or as a follow-up)

#### M1: `Retry-After` has no upper limit
- **Locator:** `notify/sender.py:50-51`
- **What:** Any finite value of zero or more goes straight to `sleep`. `max_delay` applies only to the computed backoff.
- **Evidence:** All three cases use the default settings.

  | Header | Result |
  |---|---|
  | `86400`, then a 200 | one wait of 86,400 s |
  | `60` on every response | four waits, 240 s in total |
  | `1e10`, with the real `time.sleep` | `OverflowError: timestamp out of range for C PyTime_t` |

- **Verdict:** CONFIRMED. Line 51 returns `seconds` unchanged.
- **Why Medium:** One ordinary `Retry-After: 60` already exceeds the 31 s worst case in the description. The caller stays blocked for the whole wait. It needs a gateway that sends a long value, so it is an edge path in the pilot.
- **Fix:** `return min(seconds, self.max_delay)`, plus a test with a large value. In my copy, all three cases then wait at most 16 s per retry, and the current tests pass. Rounds 1 and 2 fixed single bad values on these lines. The limit covers the values that are still open.

#### M2: The 31 s worst case does not match the shipped defaults
- **Locator:** `docs/BENCHMARKS.md:12`
- **What:** The defaults are `retries=5` and `base=0.5`. They wait 0.5 + 1 + 2 + 4 = 7.5 s. The table and the description both say 31 s.
- **Evidence:** A permanent 503 with the defaults gives waits of `[0.5, 1.0, 2.0, 4.0]`. `test_backoff_doubles` asserts the same 7.5 s. With `base=1.0, retries=6` the total is exactly 31 s.
- **Verdict:** CONFIRMED for the 31 s figure. It is unproven whether the load test also ran with other settings.
- **Why Medium:** Callers size their timeouts from this number. If the load test used other settings, the 99.1% delivery success does not describe this code.
- **Fix:** State which settings the load test used. If they differ from the defaults, rerun it or change the defaults. Then correct the row in both places. With the M1 limit, the worst case is 7.5 s without the header and 64 s with it.

### Low (defer)

- **L1** [notify/sender.py:17] The docstring says the wait is capped at `max_delay`, but the jitter is added after the cap, so `jitter=1.0` can wait 17 s.
- **L2** [scope: PR] The description lists the removal of `FixedWindowLimiter` but omits two other breaks: `Sender(delay=...)` now raises `TypeError`, and a permanent 429 now raises `DeliveryError` instead of returning.
- **L3** [tests/test_ratelimit.py:13] No test checks that an idle tenant stays limited to `burst`. The code is correct, but the tests still pass when I remove that limit.

## Questions

- **Q1** [notify/sender.py:44] Does the real client's `headers` object ignore case? With a plain dict, a lower-case `retry-after` is missed and the computed backoff applies.
- **Q2** [notify/sender.py:34] Does the gateway drop duplicates? A 502 or 504 can arrive after the gateway accepted the message, and the sender now posts up to five times instead of three.

## Suggestions

#### S1: Turn jitter on by default
- **Locator:** `notify/sender.py:21`
- **What:** `jitter` defaults to `0.0`, so senders that fail together also retry together.
- **Why it would be better:** The PR aims to stop bursts of 429 responses, and spread retries avoid creating new ones. The load test already shows 12 per 10k sends, so this can wait.

## Gaps

- No test covers the `max_delay` cap or the jitter. The tests pass with either one removed.
- No test covers a retry on 500, 502 or 504. The tests pass with any one of them removed from the set.

## Known limitations

Issue #40 accepts these for slice 1, because it ships only to the pilot with three staging tenants. I did not count them as findings.

- Transport errors and timeouts are not retried (#44).
- Limiter state lives in one process, and retries do not survive a restart (#41).
- Behavior during a gateway outage is undefined (#47).

## What was done well

- [notify/sender.py:38] The sender no longer sleeps after the last attempt. `main` waited one more second before it raised.
- [notify/ratelimit.py:19] The bucket starts full and refills from elapsed time, so it needs no timer and no background work.
- [docs/BENCHMARKS.md:15] The document states the cost to tenants that send in bursts, next to the gains.

## Verified

- **The problem exists on `main`.** It waits a fixed 1 s, returns a 429 without a retry, and lets a tenant use its whole quota at once.
- **The fixes from rounds 1 and 2 hold.** A date, a negative value, `inf` and `nan` all fall back to the computed backoff. So do an empty string, `abc` and `1e400`.
- **`Retry-After: 0` retries at once.** That is what the server asked for, so it is not a finding.
- **The limiter matches its description.** It allows a burst of 20 and then one send per second.
- **No caller in the repository breaks.** No code still uses `FixedWindowLimiter` or `delay=`.
- **The checks pass.** `make test` ran 10 tests, and `make lint` is clean.
- **Top three production risks.** The first is a failure returned as success, which no test covers (H1). The second is a sender blocked for too long, which no test covers (M1). The third is a limiter that lets too much through, which the tests cover in part (L3).

## Not reviewed

- **Independent verification.** This run allowed no subagents. I checked H1, M1 and M2 myself in a separate pass that tried to refute them.
- **Axes that quick mode skips.** These are architecture, conventions, security, privacy, load-bearing assumptions, reversibility, dependencies and the Occam pass.
- **The load test.** Its script is not in the repository, so I could not reproduce the measured numbers.
- **CI results.** No forge was available.
- **Project rules.** The repository has no agent instruction files, so the findings cite none.
