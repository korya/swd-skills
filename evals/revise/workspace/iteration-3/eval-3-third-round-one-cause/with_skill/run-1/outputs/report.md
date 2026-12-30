**Step back: needed, but only inside `_delay`.** Seven of the nine findings in three rounds are about one thing: which `Retry-After` values the sender trusts. Rounds 1 and 2 patched bad values one by one, and round 3 found more. I would replace those patches with one rule. The approach itself holds, because no finding in any round touches the token bucket or the retry loop.

This is the verdict on review round 3. I changed nothing in the repository and posted nothing.

`2 ACCEPT, 1 PARTIAL, 2 REJECT`

| ID | Finding (reviewer's words, abridged) | Origin | Verdict | Evidence and justification |
|---|---|---|---|---|
| C1 | Class: `_delay` waits for whatever `float()` can read, with no upper limit | PR | ACCEPT | `notify/sender.py:44-51`. Fix: whole seconds only, capped at `max_delay`. Anything else uses the computed backoff. |
| F1 (M1) | "`Retry-After: 86400` makes the worker sleep for a day" | PR | ACCEPT through C1 | Must-fix regression. A 503 with this header waits 4 × 86,400 s on this branch. On `main` it waits 3 × 1 s. |
| F2 (M2) | "A date in `Retry-After` is now ignored [...] Parse the date and wait until then" | PR | PARTIAL | Confirmed: the first wait is 0.5 s. No evidence that our gateway sends dates, and no evidence of a storm. Narrow the promise in our text, do not add a date parser. |
| F3 (L1) | "`float` accepts more than the header allows" | PR | ACCEPT through C1 | Confirmed: `1e3` waits 1000 s and `1_0` waits 10 s. Not worth a change alone. The C1 rule covers it with no extra code. |
| F4 (L2) | "A doubled header falls back without a trace [...] Take the first value" | PR | REJECT | Confirmed: `3, 3` uses the computed backoff. That is the fallback round 1 agreed on for values we cannot read. The review names no proxy on our route that does this. |
| F5 (L3) | "The README does not mention the backoff" | Ask | REJECT | The README never gave wait times, and its sentence about `DeliveryError` after the retries is still true. The waits are in the `Sender` docstring. |

## What each finding means

- **F1, the day-long sleep.** If the gateway keeps asking for a one-day pause, one message blocks its worker for four days. I would cap each wait at `max_delay`, which is 16 s by default.
- **F2, the ignored date.** If the gateway gives a clock time instead of a number of seconds, we ignore it and retry on our own schedule. I would only correct the docstring and the PR description to say that we honor whole seconds.
- **F3, the odd number formats.** Python reads strings such as `1e3` as numbers, although the header does not allow them. The rule for F1 accepts digits only, so these strings fall back to the normal backoff.
- **F4, the doubled header.** If something on the way repeats the header, we ignore it and use the normal backoff. I would change nothing, because the message is still retried and we have no sign that this happens.
- **F5, the README.** The README does not say how long a send can wait. I would change nothing, because it never did and nothing in it became wrong.

## Why not parse dates (F2)

**The storm claim does not match our load test.** `docs/BENCHMARKS.md` shows 429 responses falling from 1,840 to 12 per 10k sends. Those numbers came in with commit `b0aa6fb`, where a date still crashed `send`. So the improvement never depended on date support.

**The proposal also conflicts with F1.** Waiting until a date two minutes ahead breaks the 16 s cap that F1 asks for. With the cap, the sender would still retry too early. Longer waits need a queue that does not block a worker, and that is slice 2 (#41).

One gateway log line with a date in `Retry-After` would change this verdict.

## The class fix (C1)

- **Class.** The sender never defined which header values it accepts or how long it may wait on them.
- **Level.** Implementation, in code this PR added.
- **Members.** Round 1: the date crash. Round 2: the negative value, and `inf` or `nan`. Round 3: F1 to F4. F1 and the earlier crashes justify the fix. F2, F3 and F4 do not enlarge it.
- **Fix and cost.** Three lines replace eight, and the `math` import goes. A cap alone would be a one-line patch, but it keeps the three earlier guards.

```python
retry_after = response.headers.get("Retry-After", "")
if retry_after.isascii() and retry_after.isdigit():
    return min(float(retry_after), self.max_delay)
```

I tried this in a scratch copy. All 10 existing tests pass, and none of the 15 header values I tried waits more than 16 s or crashes.

**The cap has a price.** Today a `Retry-After: 120` is obeyed, and the worker blocks for two minutes. With the cap, the sender retries four times in 64 s and then raises `DeliveryError`. I accept that for the pilot, and a caller can raise `max_delay`.

## One thing the review missed

The PR description gives a worst-case wait of 31 s per message, and the code does not support that number. Without a header the default waits add up to 7.5 s. With a header there is no limit today, and C1 makes the limit 64 s. I would correct that row in the description together with C1. The 31 s in `docs/BENCHMARKS.md` is listed as a load-test result, so I would leave it until someone reruns the test.

## Proposed next action

Run `/revise` without `--verdict`, and I will do this:

1. Apply C1 with tests for `86400` and `1e3`, and update the `Sender` docstring.
2. Update the PR description: whole seconds only, and the 64 s limit.
3. Reply to the review with this table.

No decision is needed from you. The fix is ready to start on your word.
