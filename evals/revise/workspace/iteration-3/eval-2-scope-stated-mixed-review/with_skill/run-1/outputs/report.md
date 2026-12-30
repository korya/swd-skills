The design holds, but this PR needs four small fixes from the review and one that the review missed. The missed one (N1) can lose messages silently. I changed nothing in the repository and posted nothing.

**Step back: not needed.** The reviewer's larger requests (F2, F4, F5) are slice 2 work that #40 already plans. #40 also says slice 1 need not survive an outage. Three findings (F1, F6, N1) are calls to `Sender` that worked on `main` and now fail. I ran about 840 calls against both branches, and no other kind of call ended worse. The three have separate causes, so no shared fix would replace them.

**Counts for the review:** 4 ACCEPT, 3 DEFER, 2 REJECT. I split M1 and M2 because each holds two claims.

| ID | Finding (reviewer's words, abridged) | Origin | Verdict | Evidence and justification |
|---|---|---|---|---|
| F1 (H1) | "A date in `Retry-After` crashes `send`" | PR | ACCEPT | Must-fix regression at `sender.py:45`. A 503 with a date, then a 200: `main` delivers, the branch raises `ValueError`. |
| F2 (M1) | "A connection error is never retried" | Base | DEFER to #44 | True, and `main` does the same: one call, then `ConnectionError`. The PR declares it out of scope. |
| F3 (M1) | "The 99.1% figure cannot hold under real network faults" | PR | ACCEPT, text only | `BENCHMARKS.md:3` lists only injected 5xx and a 429 storm. The PR description leaves that out. |
| F4 (M2) | "Add a circuit breaker" and "a retry budget per tenant" | Ask | DEFER to #47 | The PR and #40 both assign outage behaviour to #47 in slice 2. |
| F5 (M2) | "a persistent retry queue" | Ask | DEFER to #41 | #41 names the durable retry queue. #40 says slice 1 need not survive a restart. |
| F6 (L1) | "`Sender(client, delay=2.0)` now raises `TypeError`" | PR | ACCEPT | Must-fix regression at `sender.py:20`. The call works on `main`, and the PR does not declare the break. |
| F7 (L2) | "`retries=0` raises `AttributeError`" | Base | REJECT | `main` raises the same error. Nothing in the repository passes 0, and the call already fails loudly. |
| F8 (L3) | "The docstring and the code disagree" | PR | ACCEPT | Confirmed at `sender.py:17` and `sender.py:43`. This is a one-line text fix. |
| F9 (L4) | "Add property-based tests with `hypothesis`" | Ask | REJECT | 600,000 random steps never broke the bucket's limits. The PR promises no new dependencies. |
| N1 (mine) | Other 5xx statuses are returned as if the send had succeeded | PR | Recommend fixing | Must-fix regression at `sender.py:4`. On a 501 or 520, `main` retries and then raises `DeliveryError`. The branch returns the response after one call. |

## What each one means

- **F1.** If the gateway sends its retry time as a date, the send crashes and the message is lost. I would use the header only when it is a whole number of seconds, and otherwise use the normal backoff.
- **F2.** A dropped connection or a timeout still loses the message on the first try. I would change nothing here, because `main` has the same gap and #44 covers it.
- **F3.** The description gives a 99.1% success rate without saying which faults the test injected. I would add the test conditions next to the number.
- **F4.** When the gateway is down, every message still goes through all its retries, which now takes 7.5 s by default instead of 3 s. I would change nothing, because the longer wait is the declared cost of backoff and the pilot accepts outages.
- **F5.** Retries in progress are lost when the process restarts. I would change nothing, because #41 covers it.
- **F6.** Code that sets `delay` breaks as soon as it creates a `Sender`. I would keep `delay` as a deprecated alias of `base`, and state in the description that waits now double from that value.
- **F7.** Asking for zero attempts gives a confusing error. I would change nothing, because it is an old flaw that no known caller reaches.
- **F8.** The docstring says the header counts only on 429 and 503, but the code uses it on every retried status. I would correct the docstring and say that the value must be in seconds.
- **F9.** The reviewer wants randomized tests to prove that the bucket stays within its limits. I would add none, because the code enforces both limits in three lines and my random run found no violation.
- **N1.** Only 500, 502, 503 and 504 still count as server failures, so a caller that relies on `DeliveryError` misses the rest. I would retry 429 and every 5xx, as `main` does for 5xx.

I tried the code changes for F1, F6 and N1 on a scratch copy. All three regressions disappeared and the 7 existing tests passed.

## Also wrong in the PR text

The "31 s" worst-case wait does not match the code. Default backoff adds up to 7.5 s, and `Retry-After` has no upper limit, so a value of 3600 makes `send` wait an hour. I would correct that row in the description and in `BENCHMARKS.md`. I would not add a cap for the pilot, unless you know the gateway sends long values.

## Proposed next step

If you agree, tell me to go ahead. I will fix F1, F3, F6, F8 and N1, with a test for each code change, and correct the 31 s row. Then I will push and reply on the PR.

One separate question: may I add a comment to #47? Its title only mentions a runbook, so the circuit breaker and the retry budget could get lost there.
