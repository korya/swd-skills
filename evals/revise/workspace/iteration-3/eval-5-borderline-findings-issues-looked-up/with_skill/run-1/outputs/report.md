**Two findings must be fixed before merge: H1 (date in `Retry-After`) and M4 (day-long sleep).** One small change fixes both. This was an assessment only, so I changed nothing in the repository and posted nothing.

I also found one regression that the review missed. It is under "Outside the review".

**Step back: needed, for one line of code.** H1, M4 and L1 share a cause: `_delay` passes the raw `Retry-After` value to `sleep`. The backoff and the token bucket themselves hold. M2 and M3 also share a component, the in-memory bucket map. That map is enough for slice 1, because #40 limits the pilot to one single-threaded worker and three tenants. #41 replaces it later. This is the first review round.

**Counts:** 3 ACCEPT, 4 DEFER, 1 REJECT.

| ID | Finding (reviewer's words, abridged) | Origin | Verdict | Evidence and justification |
|---|---|---|---|---|
| C1 | Class: `Retry-After` goes to `sleep` unchecked | PR | ACCEPT | `notify/sender.py:43-45`. Covers H1 and M4. |
| H1 | "A date in `Retry-After` crashes `send`" | PR | ACCEPT through C1 | Must-fix. For a 503 with a date and then a 200, `main` delivers after 1 s. The branch raises `ValueError` after one call. |
| M4 | "`Retry-After: 86400` makes the worker sleep for a day" | PR | ACCEPT through C1 | Must-fix. For a 503 with `86400` and then a 200, `main` waits 1 s. The branch waits 86,400 s. |
| L3 | "The docstring and the code disagree" | PR | ACCEPT | Trivial correction. The docstring names 429 and 503, but a 500 with `Retry-After: 3` also waits 3 s. |
| M1 | "A connection error is never retried" | Base | DEFER to #44 | `main` also raises `ConnectionError` after one call. #40 limits slice 1 to retries on status codes. |
| M2 | "`allow` is not thread-safe" | Base | DEFER to #41 | I forced two threads to overlap at a limit of 1. Both passed, on `main` and on the branch. |
| M3 | "The bucket map grows without bound" | Base | DEFER to #41 | 100,000 tenants leave 100,000 entries on `main` too. #41 adds a TTL per tenant. |
| L2 | "Retries are synchronized" | Base | DEFER to #53 | `main` waits a fixed 1 s with no jitter. #53 chooses the default once several workers run. |
| L1 | "`float` accepts more than the header allows" | PR | REJECT | Confirmed: `1e3` waits 1000 s. But only a gateway that breaks the header format sends it, and nothing shows that ours does. C1 covers it anyway. |

## The class fix, C1

- **Class.** The sender trusts a header from another system and sleeps for whatever it says.
- **Level.** Implementation, in code this PR added.
- **Members.** H1 and M4.
- **Fix.** Use the header only when it is whole seconds, and cap it at `max_delay` (16 s). Any other value falls back to the computed backoff.

```python
if retry_after is not None and retry_after.isdecimal():
    return min(float(retry_after), self.max_delay)
```

The cost is two changed lines and a test each for the date and the cap. Separate patches would miss other values that fail today: an empty header, `-5`, `nan` and `inf`. I tried the fix on a scratch copy. All of these cases then delivered, and the 7 existing tests passed.

The cap has one drawback. If the gateway asks for 60 s, we retry after 16 s. The four waits still add up to 64 s before the sender gives up.

## Each finding in plain words

- **H1, date in the header.** The gateway may answer "retry after this date" instead of "after N seconds", and then `send` crashes and the message is lost. I would ignore the date and use the normal backoff, which is simpler than parsing it.
- **M4, day-long sleep.** One large number from the gateway stops the pilot's only worker for that long. I would cap the wait at 16 s.
- **L3, docstring.** The comment says the header counts for two statuses, but the code uses it for every retried status. I would correct the docstring and mention the cap there.
- **M1, connection errors.** If the connection drops, the message is lost without a retry, as on `main`. I would change nothing here, because #44 covers it for general availability.
- **M2, threads.** Two threads could both take a tenant's last token. I would change nothing here, because the pilot has one thread and #41 brings in the shared store.
- **M3, memory.** The limiter remembers every tenant it has ever seen. I would change nothing here, because the pilot has three tenants.
- **L2, jitter.** Workers that fail together also retry together. I would change nothing here, because the pilot has one worker.
- **L1, odd number formats.** Python reads `1e3` as 1000, although the header does not allow that form. I would not change the code for this alone, but the C1 check happens to reject it.

## Outside the review

**Some 5xx errors now look like success to the caller. This is a must-fix regression.** `main` retries every 5xx and then raises `DeliveryError`. The branch retries only 500, 502, 503 and 504. For any other 5xx, such as 501 or 520, `send` returns the failed response after one call and raises nothing. The PR description does not mention this. I would retry 429 and every 5xx, which also passed on the scratch copy.

**The "31 s worst-case wait" does not match the code.** It appears in the PR description and in `docs/BENCHMARKS.md`. With the default settings, the four waits add up to 7.5 s without a header. With C1 they reach at most 64 s with one. I would correct both places.

## Next step

No decision is needed from you. On your word, I will:

1. Apply C1, the docstring correction and the 5xx fix, with tests.
2. Correct the 31 s figure and describe the `Retry-After` limits in the PR description.
3. Push, and reply to the review with this table.

The four deferred findings already have open issues, so there is nothing to file.
