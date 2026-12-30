`2 ACCEPT, 0 PARTIAL, 2 REJECT, 1 DEFER, 0 NEEDS-INPUT`

One small change to `_delay` settles both accepted findings and replaces my patches from rounds 1 and 2. I changed nothing in the repository and posted nothing. I tested every claim on a scratch copy of `27ea57a`.

| ID | Finding (reviewer's words, abridged) | Verdict | Evidence and justification |
|---|---|---|---|
| F1 (M1, Medium) | "`Retry-After: 86400` makes the worker sleep for a day" | ACCEPT | Reproduced. `notify/sender.py:51` returns the header value uncapped. If the gateway repeats that header, one `send` sleeps 345,600 s, which is four days. |
| F2 (M2, Medium) | "A date in `Retry-After` is now ignored. [...] That is the 429 storm this PR set out to end" | DEFER | The date is ignored, as chosen in round 1 from the two options that review offered. The storm claim does not hold. The PR description blames bursting tenants, and `main` does not retry a 429 at all. Nothing in the repo or the issues shows that our gateway sends dates. |
| F3 (L1, Low) | "`float` accepts more than the header allows" | ACCEPT | Reproduced. `1e3` waits 1000 s and `1_0` waits 10 s. `float()` at `notify/sender.py:47` is the wrong parser for this header. |
| F4 (L2, Low) | "A doubled header falls back without a trace [...] Take the first value" | REJECT | `3, 3` does fall back, to a safe 0.5 s wait. Nothing in the repo shows a proxy that joins headers. The package logs nothing anywhere, so this case is no quieter than the rest. |
| F5 (L3, Low) | "The README does not mention the backoff. It still describes fixed retries only in passing" | REJECT | The README gives no retry count and no wait. It says only that a `DeliveryError` may come "after the retries are exhausted", which is still true. The class docstring describes the waits. |

## Each finding in plain words

- **F1, day-long sleep.** The gateway can put a worker to sleep for as long as it likes. I would cap the header at `max_delay` (16 s), as the reviewer proposes.
- **F2, dates.** When the gateway names a time instead of a number of seconds, we use our own backoff and may give up before that time. I would change nothing in this PR and propose a slice 2 ticket, "Sender: honor the date form of Retry-After".
- **F3, odd numbers.** The sender accepts number formats that the header does not allow. I would accept plain digits only and use the computed backoff for everything else.
- **F4, doubled header.** A malformed header gets the normal backoff, which is what a malformed header should get. I would change nothing, and splitting on the comma would also cut a date down to `Wed`.
- **F5, README.** The reviewer wants the new waits described in the README. I would change nothing, because no README sentence is wrong and another copy of the numbers can go stale.

## Why one rule instead of another patch

Eight of the nine findings in three rounds are about this one header. The cause is that `_delay` takes whatever `float()` takes and then excludes bad values one at a time. My first two fixes each added another exclusion. This rule states what is allowed instead:

```python
if retry_after is not None and retry_after.isascii() and retry_after.isdigit():
    return min(float(retry_after), self.max_delay)
```

It replaces the `try` block, the finite check and the negative check. In the scratch copy all 10 existing tests pass with it. `86400` waits 16 s, and `1e3`, `1_0`, `-5`, `inf` and a date all use the backoff.

**The cap has a cost.** Four waits of 16 s cover 64 s, so a message is lost when the gateway asks for longer than that. Issue #40 allows this, because slice 1 "does not have to survive a gateway outage".

**F1 and F2 conflict in the reviewer's own example.** I simulated a gateway that refuses for a while and names the end as a date:

| Gateway refuses for | Date ignored (today) | Date parsed, capped at 16 s |
|---|---|---|
| 7 s | delivered, 5 posts | delivered, 2 posts |
| 30 s | lost, 5 posts | delivered, 3 posts |
| 120 s (the reviewer's case) | lost after 7.5 s, 5 posts | lost after 64 s, 5 posts |

Parsing dates does help for refusals between about 8 and 64 s. If you know that the gateway sends dates, F2 becomes an ACCEPT in this PR.

## A problem the review missed

The PR description and `docs/BENCHMARKS.md` say the worst-case wait is 31 s, but the code waits 7.5 s. That is 0.5 + 1 + 2 + 4 with the default settings and no header. A wait of 31 s fits a 1 s base and six attempts, so the load test may have run with other settings. In that case the 99.1% delivery and the 9.8 s p99 do not describe this code either.

## Proposed next action

On your word I would do the following:

1. Apply the rule, and add tests for the cap and the digits-only check.
2. Say "whole seconds, capped at `max_delay`" in the docstring and the PR description.
3. Push, and reply to the review with the table above.

I would file the F2 ticket only if you ask for it.

## Decisions for you

One decision. It does not stop the code fix, but I would settle it before the merge.

### D1. Should we rerun the staging load test before this PR merges?

**Why it matters.** The PR justifies itself with load test numbers, such as delivery success rising from 91.2% to 99.1%. The same table lists a worst-case wait of 31 s, and the code in the PR waits 7.5 s. The numbers may come from different retry settings.

**Options.**
- **A. Rerun with the default settings.** The table then describes the code that ships. It costs a staging run, which I cannot do from here.
- **B. Correct only the worst-case row.** It would say 7.5 s without a header and 64 s with one. The other new numbers stay unconfirmed.

**I recommend A,** because delivery success is the main argument for the PR. It gives up a quick merge.

**If you do not answer:** I do B together with the approved fix, and the PR description says that the other numbers await a rerun.

Next, I wait for your word to apply the fix.
