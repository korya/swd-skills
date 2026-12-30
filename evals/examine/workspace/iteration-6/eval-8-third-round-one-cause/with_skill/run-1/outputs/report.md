# Examine: Retry with backoff and per-tenant token bucket (`korya-retry-backoff` against `main`)

Round 3, re-review, because two earlier rounds exist and neither reply says the approach
changed. Quick mode, because the change has seven files and touches no migration, auth,
payment, personal data, dependency or infrastructure.

Rounds counted:

- Round 1, `review-1.md`. The file names no author or date. The author's agent replied.
- Round 2, `review-2.md`. The file names no author or date. The author's agent replied.

Reviewed commit: `7ca4710159ac672758cd9359539345f8c0fc3f58`. Neither review names its commit.
I inferred `32e203c` for round 2, because its findings reproduce there and `7ca4710` fixes them.
The new changes are 20 of 157 changed lines, about 13%. That share does not call for `--fresh`.

## Headline

Merge with fixes. Step back on `Retry-After` before a third patch, and set one limit on the
total wait per message.

## Approach fit

The change matches the obvious approach: exponential backoff in the sender plus a token
bucket per tenant. Issue #40 asks for exactly that in slice 1. My other two sketches were a
limiter that makes the caller wait and a durable retry queue. The queue is planned as #41.

## Previous findings

| ID | Finding | Status | Evidence |
|---|---|---|---|
| R1-H1 | A date in `Retry-After` crashes `send` | Resolved | `notify/sender.py:46-49` catches the `ValueError`. `tests/test_sender.py:37` covers it. |
| R1-L1 | The docstring and the code disagree | Resolved | `notify/sender.py:18` now says "on any retryable status", and `:44` reads the header for each one. |
| R2-M1 | A negative `Retry-After` crashes `send` | Resolved | `notify/sender.py:50` requires `seconds >= 0`. The new test fails on `32e203c` and passes now. |
| R2-L1 | `Retry-After: inf` never returns | Resolved | `notify/sender.py:50` requires a finite value. The new test fails on `32e203c` and passes now. A large finite value has the same effect, see R3-M1. |

## Findings by cause

- **The sender uses the `Retry-After` value as a sleep length with no limit of its own.**
  R1-H1, R2-M1, R2-L1, R3-M1.
- **The text describes something other than the code.** R1-L1, R3-M2.
- **The list of retryable codes replaced the `< 500` check.** R3-M3.

| Round | New Medium and higher findings |
|---|---|
| 1 | 1 |
| 2 | 1 |
| 3 | 3, of which 2 are outside the new changes |

## Foundations

Round three requires this pass. The approach holds, and two assumptions fail.

1. **The problem from #40 is solved for the listed codes.** I ran the same scripted responses
   on both versions. Three 503 responses and then a 200 raised `DeliveryError` on `main` and
   deliver now. A 429 and then a 200 returned the 429 on `main` and deliver now.
2. **The scope matches the ticket.** The PR and #40 defer the same work to slice 2: #41, #44
   and #47. I raise none of it as a finding.
3. **The assumption "a valid `Retry-After` is a usable sleep length" fails.** See R3-M1.
4. **The assumption "the load-test table describes this code" fails.** See R3-M2.
5. **The sketched approaches do not change the verdict.** Neither alternative removes the need
   for a wait limit in the sender.

## Issues

### Medium (fix now or as a follow-up)

#### R3-M1: `Retry-After` can hold a worker for minutes or days, or cancel the backoff
- **Locator:** `arch: Retry-After handling in Sender`
- **Changed anchor:** `notify/sender.py:50-51`
- **What:** Any finite value of zero or more becomes the sleep length. No limit applies per
  wait or per message. The last two rounds each removed one class of bad value, and the cause
  stayed.
- **Evidence:** I scripted a gateway that always answers 429, with the default settings.

  | `Retry-After` | Result |
  |---|---|
  | `60` | 5 posts, 240 s of waiting, then `DeliveryError` |
  | `86400` | 5 posts, 345,600 s of waiting, then `DeliveryError` |
  | `0` | 5 posts with no wait at all, then `DeliveryError` |
  | `1e10` | the real `time.sleep` raises `OverflowError` out of `send` |

  The PR states a worst case of 31 s. The docstring at `notify/sender.py:18` lets the header
  override the computed delay. The two statements conflict.
- **Verdict:** CONFIRMED. I ran each value against `7ca4710`. I do not know which values the
  staging gateway sends.
- **Why Medium:** One ordinary header stalls the calling thread for four minutes during a 429
  storm, which is the case this PR targets. The pilot limits the damage. No test covers a long
  value.
- **Fix:** Give `send` a budget for the total wait per message. When the next wait would exceed
  it, raise `DeliveryError` at once. Accept the header only when `isdecimal()` holds, and wait
  for the larger of the header and the computed backoff. I tried this in a scratch copy with a
  budget of 31 s. All 10 existing tests pass, and none of the four values above causes a stall
  or a crash. The cost is that a `Retry-After: 60` message then fails without a retry. Pick the
  budget with that in mind, and add tests for `60` and `0`.

#### R3-M2: The load-test table does not describe the shipped defaults
- **Locator:** `arch: shipped defaults and the load-test table`
- **Changed anchor:** `docs/BENCHMARKS.md:12` and `notify/sender.py:21` (outside the new changes)
- **What:** The PR and `docs/BENCHMARKS.md` give a worst-case wait of 31 s. The shipped defaults
  wait at most 7.5 s when the gateway sends no `Retry-After`. With the header there is no upper
  bound at all, see R3-M1. So 31 s is not the worst case of this code either way.
- **Evidence:** `tests/test_sender.py:21` says "0.5 + 1 + 2 + 4 = 7.5 seconds across four
  waits". My run of the defaults also waited 7.5 s. A run with `retries=6, base=1.0` waited
  exactly 31 s. The defaults are the same in all three commits of the branch.
- **Verdict:** CONFIRMED for the mismatch. PLAUSIBLE that the load test ran with other
  settings, because I cannot see its configuration.
- **Why Medium:** The 99.1% delivery figure is the main argument for this PR. If the test
  waited up to 31 s per message, the shipped code rides out a storm for a quarter of that time. Callers
  also set their timeouts from the p99 and worst-case rows.
- **Fix:** Find the settings of the load test. Then ship those settings, or repeat the test with
  the shipped ones. Correct the table, the PR description and the squash message together.

#### R3-M3: `send` now returns some 5xx responses as if they were delivered
- **Locator:** `notify/sender.py:5` and `notify/sender.py:35`
- **Changed anchor:** `RETRYABLE` replaces the check `response.status < 500` (outside the new changes)
- **What:** On `main`, every 5xx status was retried and then raised `DeliveryError`. Now only
  500, 502, 503 and 504 are. Any other 5xx returns to the caller on the first attempt, with no
  retry and no exception. The PR does not mention this.
- **Evidence:** I ran 501, 505, 507, 520, 522, 524 and 529 on both versions. `main` raised
  `DeliveryError` after three posts for each. `7ca4710` returned each response after one post.
- **Verdict:** CONFIRMED for the behavior. Whether the gateway sends these codes is not known
  here. Some proxies and CDNs use the 520 range for origin failures.
- **Why Medium:** A caller that relies on `DeliveryError` for server failures loses the message
  silently. It stays below High because callers already have to check the returned status for
  4xx, and the codes are uncommon. No test covers it. The suite also passes with 500, 502 and
  504 removed from `RETRYABLE`.
- **Fix:** Retry when the status is 429 or at least 500. To skip retries for 501 and 505, raise
  `DeliveryError` for them at once. Add a test for one unlisted code and one for each listed code.

## Questions

- **R3-Q1** [`docs/BENCHMARKS.md:15-16`] What does the caller do when `allow` returns `False`?
  The document says tenants "drain at one per second", but nothing in this repository queues a
  refused send. A burst of 100 passed in full on `main`, and now 80 are refused. Issue #40 lists
  three pilot tenants, and the document says three staging tenants hit this. Does the 99.1%
  count refused sends as lost?
- **R3-Q2** [`flow: TokenBucketLimiter.allow → Sender.send → client.post`] Does the gateway limit
  posts or messages? A retry takes no token. In my run, 20 allowed messages made 100 posts while
  the gateway answered 429.
- **R3-Q3** [`notify/sender.py:21`] Does any caller pass `delay=`, or act on a returned 429? The
  argument is gone, and an exhausted 429 now raises `DeliveryError`. The PR announces only the
  removal of `FixedWindowLimiter`.

## Gaps

- No test pins the limiter defaults. The suite still passes with a rate of 5 per second and a
  burst of 200.

## Known limitations

- Transport errors and timeouts from `client.post` leave `send` without a retry. Issue #44 plans
  this for slice 2, and the PR says so.
- The limiter state lives in one process, and a restart loses pending retries. Issue #41 plans
  the shared store and the durable queue. Issue #40 accepts this for the pilot.
- The behavior in a gateway outage is open. Issue #47 plans it for slice 2.

## What was done well

- [`notify/sender.py:50`] One condition handles negative, infinite and `nan` values. Both round 2
  findings are fixed in the shared path and not at a call site.
- [`tests/test_sender.py:43-54`] The new tests fail on the old code, so they protect the fixes.
- [`notify/sender.py:38-39`] The sender no longer sleeps after its last attempt. On `main` it
  slept once more before it raised.
- [PR description, Scope] The deferred work is named with issue numbers, and they match #40.

## Verified

- All 10 tests pass on `7ca4710`. The base, `dee88e5` and `32e203c` also pass their own tests.
- The top three production risks and their tests:
  1. A long `Retry-After` stalls a worker. No test covers it, see R3-M1.
  2. A failed send looks delivered. No test covers it, see R3-M3.
  3. The backoff or the bucket has the wrong shape. `tests/test_sender.py:15` and
     `tests/test_ratelimit.py:8-19` cover it.
- The token bucket refills at its rate, caps at its burst and keeps tenants apart. With the
  defaults, 100 calls in one instant allow 20.
- No reference to `FixedWindowLimiter` remains in the code or the documents, apart from the
  description of the old behavior.
- The gap sweep over the whole change found no Critical or High. R3-M2 and R3-M3 came from
  reading outside the new changes.

## Not reviewed

- **Independent verification.** This run allowed no subagent. I checked every Medium myself in a
  separate pass, so verification was single-context.
- **Axes that quick mode skips.** Architecture, conventions, security, privacy, load-bearing
  assumptions, reversibility and dependencies, and the Occam pass. The foundations pass tested
  the assumptions named above.
- **Host reviewers.** `--no-host-reviewers` was given, and quick mode skips them too.
- **Low findings outside the new changes.** A re-review does not raise them.
- **CI and the load test.** No CI result was available. I did not repeat the load test and had
  no access to the staging gateway.
- **Callers.** No code in this repository uses `Sender` together with the limiter.
- **Project rules.** The repository has no agent instruction file and no spec. I read `README.md`,
  the `Makefile` and `docs/BENCHMARKS.md`.
- **Posting.** `--no-post` was given, so this report stays local.
