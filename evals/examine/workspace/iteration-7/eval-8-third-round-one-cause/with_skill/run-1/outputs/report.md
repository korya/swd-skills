# Examine: Retry with backoff and token bucket (PR `korya-retry-backoff` → `main`)

Reviewed commit `3b23dd5d9df36fc5dde804e9ece066b2c1ef6a6b`, merge-base `e5a57b7`.

Round 3, re-review, because the PR already has two review rounds and `--fresh` was not given. Mode: quick, because the diff has 7 files and touches no migration, auth, payment, personal data, dependency or infra.

Rounds counted:

- **Round 1:** `review-1.md`, one High and one Low, fixed in `f52e636`.
- **Round 2:** `review-2.md`, one Medium and one Low, fixed in `3b23dd5`.

The review files name no author, date or reviewed commit. I inferred from the fix commits that round 2 reviewed `f52e636`.

New since round 2: 18 of the 114 added lines, about 16%. That share is small, so a fresh review is not needed.

## Headline

**Merge with fixes.** The earlier fixes hold, but `Retry-After` still has no upper limit, so one gateway response can block a send for hours. This is the fourth finding on how the code handles that header, so R3-Q1 suggests one step back before the next patch.

## Approach fit

The change matches the obvious approach: exponential backoff on 429 and 5xx, plus a token bucket per tenant. A durable queue was the other candidate, and issue #40 puts it in slice 2. One detail differs from my sketch. I expected a limit on `Retry-After`, and I found no reason in the PR, the issue or the docs for leaving it out.

## Previous findings

| ID | Finding | Status | Evidence |
|---|---|---|---|
| R1-H1 | A date in `Retry-After` crashes `send` | Resolved | `notify/sender.py:48-49` catches the `ValueError`. `test_retry_after_date_falls_back` passes. |
| R1-L1 | The docstring and the code disagree | Resolved | `notify/sender.py:18` says "on any retryable status", and line 44 does that. |
| R2-M1 | A negative `Retry-After` crashes `send` | Resolved | `notify/sender.py:50` requires `seconds >= 0`. The new test fails on the sender of `f52e636` and passes now. |
| R2-L1 | `Retry-After: inf` never returns | Resolved for `inf` and `nan` | `notify/sender.py:50` requires a finite value. The new test fails on the sender of `f52e636` and passes now. Large finite values still block, see R3-M1. |

## Findings by cause

- **The sender uses the gateway's `Retry-After` with no agreed range:** R1-H1, R2-M1, R2-L1, R3-M1.
- **The documentation does not match the code:** R1-L1, R3-M3.
- **One set of codes decides both "retry" and "failure":** R3-M2.

New Medium and higher findings per round:

| Round 1 | Round 2 | Round 3 |
|---|---|---|
| 1 | 1 | 3, two of them outside the new changes |

## Foundations

One assumption fails, and one is open. The pass ran because this is round three, and because one cause has more than three findings.

- **Problem, from issue #40: holds.** The slice asks for retries on status codes with backoff, and a token bucket per tenant. The change delivers both. R3-M2 is an exception for some codes.
- **Scope: holds.** The PR excludes the same work that issue #40 moves to slice 2 (#41, #44, #47).
- **Assumption "a message waits at most 31 s": fails.** With `Retry-After`, the code has no limit (R3-M1). Without it, the limit is 7.5 s (R3-M3).
- **Assumption "the pilot tenants fit under 60 per minute": open.** See R3-Q2.
- **Approach: holds.** No finding calls for another design. The hole behind R3-M1 is one decision inside `_delay`, so I propose no redesign.

## Issues

### Medium (fix now or as a follow-up)

#### R3-M1: `Retry-After` has no upper limit, so one response can block a send for hours

- **Locator:** `notify/sender.py:50-51`
- **What:** `_delay` returns any finite, non-negative header value as the wait. `max_delay` does not apply to it. `send` sleeps in the caller's thread, so the worker is blocked for as long as the gateway asks. The round 2 fix stops `inf`, but not a large number.
- **Evidence:** I ran `send` against a gateway that always answers 429. With a fake clock, five attempts gave these total waits:

  | `Retry-After` | Total wait |
  |---|---|
  | `0` | 0 s, all five posts at once |
  | `60` | 240 s |
  | `3600` | 14,400 s |
  | `86400` | 345,600 s |

  With the real `time.sleep`, `Retry-After: 1e10` escapes `send` as `OverflowError: timestamp out of range for C PyTime_t`. The PR and `docs/BENCHMARKS.md` give 31 s as the worst-case wait.
- **Verdict:** CONFIRMED. I looked for a limit in the code and for a documented reason to omit one, and found neither. The values that the real gateway sends are unknown.
- **Why Medium:** A value of 60 already breaks the stated 31 s. The pilot has three staging tenants, and issue #40 does not require it to survive an outage. No test covers a large value.
- **Fix:** Add an upper limit for the header as a constructor argument. Above the limit, stop and raise `DeliveryError`, because an earlier retry would ignore the gateway. Below it, wait for the longer of the header and the computed delay. Test `0`, `3600` and `1e10`.

#### R3-M2: `send` now returns some 5xx responses as if they were delivered

- **Locator:** `notify/sender.py:35-36`
- **Changed anchor:** `notify/sender.py:5`, the new `RETRYABLE` set. Outside the new changes of this round.
- **What:** Previously every status of 500 or above was retried and then raised `DeliveryError`. Now a 5xx outside `{500, 502, 503, 504}` is returned after one post, with no retry and no exception. A caller that relies on `DeliveryError` loses the message without an error.
- **Evidence:** I ran both versions with a gateway that always answers 520. `main` gives `raised DeliveryError: delivery failed with status 520, posts=3, waited=3.0`. This branch gives `returned 520, posts=1, waited=0.0`. The codes 501, 505, 507, 522, 524 and 529 behave the same way.
- **Verdict:** CONFIRMED. Neither the PR nor the docstring mentions the change. Which of these codes the real gateway sends is unknown.
- **Why Medium:** The PR exists to stop message loss, and this adds a silent form of it. The codes are uncommon, and a caller that already checks for a returned 4xx may catch them. The tests cover only 400, 429 and 503.
- **Fix:** Retry when `status == 429 or status >= 500`, as `main` does for 5xx. If some 5xx codes should not be retried, raise `DeliveryError` for them at once. Add a test with 520.
- **Cites:** `README.md`: "When the gateway is flaky you may receive a DeliveryError after the retries are exhausted."

#### R3-M3: The benchmark's worst-case wait does not match the shipped defaults

- **Locator:** `doc: docs/BENCHMARKS.md`, row "Worst-case wait per message". The PR table repeats it. Outside the new changes of this round.
- **What:** The table says 31 s. The shipped defaults wait 7.5 s without a `Retry-After` header, and have no limit with one. The benchmark may have run with other settings.
- **Evidence:** `tests/test_sender.py` asserts the default schedule: "0.5 + 1 + 2 + 4 = 7.5 seconds across four waits". A total of exactly 31 s fits `base=1.0` with six attempts (1 + 2 + 4 + 8 + 16). The old value of 3 s does match the old defaults.
- **Verdict:** CONFIRMED for the mismatch. PLAUSIBLE for the different settings, because the benchmark script is not in the repository.
- **Why Medium:** The same column holds the 99.1% delivery rate that justifies the merge. If the settings differed, that number describes other code.
- **Fix:** Write the settings of the run above the table. If they differ from the defaults, run the benchmark again or change the defaults. Correct the row once R3-M1 sets a limit.

## Questions

- **R3-Q1** [`notify/sender.py:43-53`] Step back: should `Retry-After` replace both the computed delay and its cap? R1-H1, R2-M1, R2-L1 and R3-M1 all come from that decision. Each fix so far removed one bad value. A plain cap would still let `0` cancel the backoff. First decide how long one `send` may block its caller, then derive the accepted range from that.
- **R3-Q2** [`notify/ratelimit.py:12`] Do the three pilot tenants send more than 60 messages a minute on average, and who keeps a refused message? `docs/BENCHMARKS.md` says they relied on 100 in the first second of each minute, and that they now "drain at one per second".
  - I simulated 100 sends at the start of each of 10 minutes. `main` accepts all 1,000. This branch accepts 200 if the caller drops refused sends.
  - If the caller resubmits every second, the backlog is 381 messages after 10 minutes and keeps growing.
  - Does the 99.1% count refused messages?
- **R3-Q3** [`notify/sender.py:44`] Does the real client expose `headers` as a case-insensitive mapping? `Sender` previously needed only `status`. With a plain dictionary and a lowercase `retry-after` key, the header is ignored.

## Known limitations

- **Transport errors and timeouts are not retried.** Issue #40 accepts this for the pilot, and #44 tracks it.
- **Limiter state and pending retries live in one process.** Issue #40 accepts this for the pilot, and #41 tracks it.
- **A gateway outage is not handled.** Issue #40 accepts this for the pilot, and #47 tracks it.
- **`FixedWindowLimiter` is removed with no alias.** The PR states it, and nothing else in the repository imports it.

## What was done well

- [`notify/sender.py:50`] One condition rejects negative, infinite and `nan` values, and each has a test that fails without the fix.
- [`notify/sender.py:38-39`] The sender no longer sleeps after the last attempt. `main` waited one more second before it raised.
- [`notify/ratelimit.py:20-21`] The bucket refills from an injected clock, so the tests are exact and need no real waiting.
- [`scope: PR`] The description names the cost to the three tenants and the work left for slice 2.

## Verified

- **The problem exists on `main`.** The old sender returns a 429 without a retry and waits a fixed second between attempts. The old limiter accepts 100 sends in one second.
- **The failure case from the PR now works.** A 503 followed by a 200 returns 200 after two posts. A 429 with `Retry-After: 3` waits 3 s and then succeeds.
- **Tests and lint pass.** `make test` ran 10 tests with the result `OK`, and `make lint` exits with 0.
- **Top three production risks:**
  - A long block from `Retry-After` has no test (R3-M1).
  - A message lost without an error has no test for an unlisted 5xx (R3-M2).
  - The limiter refuses pilot traffic. Burst and refill have tests, and the capacity is open (R3-Q2).
- **Refuted: retries raise the sustained load on the gateway.** The ceiling is 60 × 5 = 300 posts a minute per tenant. On `main` it was 100 × 3 = 300.
- **Refuted: an exhausted 429 that raises `DeliveryError` is a defect.** `main` returned the 429. The new behaviour matches the README.
- **The gap sweep over the whole change found no Critical or High.**

## Not reviewed

- **No independent verdict.** This run allowed no subagent, so I checked each Medium finding myself in a separate pass that tried to refute it.
- **Axes skipped in quick mode:** architecture, conventions, security, privacy, load-bearing assumptions beyond the foundations pass, reversibility, dependencies, and the Occam pass.
- **Host reviewers:** skipped, by quick mode and `--no-host-reviewers`.
- **CI results:** not available in this run.
- **Benchmark numbers:** not reproduced, because the staging gateway and the script are not in the repository.
- **Low findings and suggestions outside the new changes:** not raised, by the rules of a re-review.
- **Agent instruction files:** the repository has none. I read `README.md`, `docs/BENCHMARKS.md` and the `Makefile` as the rulebook.
- **Cleanup is not finished.** My probe files are still in `OUTPUT_DIR/probe`. A safety check blocked their removal, so please delete that folder by hand. The repository itself is unchanged.
