**4 ACCEPT, 4 DEFER.** The reviewer is right about how the code behaves in all eight findings. Four are defects this PR introduced, and I would fix them before merge. The other four are outside the pilot that #40 describes, and open M2 issues already cover them. I changed nothing and posted nothing.

| ID | Finding (reviewer's words, abridged) | Verdict | Evidence and justification |
|---|---|---|---|
| F1 (H1, High) | "A date in `Retry-After` crashes `send`" | ACCEPT | Reproduced: `ValueError` leaves `send` at `notify/sender.py:45`. This PR added the header support. Fall back to the computed backoff. |
| F2 (M1, Medium) | "A connection error is never retried" | DEFER to #44 | Reproduced: one call, then `ConnectionError`. `main` does the same. #40 limits this slice to "retries on status codes". #44 is this exact work. |
| F3 (M2, Medium) | "`TokenBucketLimiter.allow` is not thread-safe" | DEFER to #41 | Reproduced: two threads both passed on one token. #40 says the pilot is "one worker process, single-threaded". #41 replaces the in-memory state, so a lock added now would be thrown away. |
| F4 (M3, Medium) | "The bucket map grows without bound" | DEFER to #41 | Reproduced: 100,000 tenants leave 100,000 entries, about 20 MB. The pilot has three tenants. `main` has the same growth. #41 adds a TTL per tenant. |
| F5 (M4, Medium) | "`Retry-After: 86400` makes the worker sleep for a day" | ACCEPT | Reproduced: `send` waits 86,400 s. The pilot has one worker, so all sending stops. Cap the header at `max_delay` (16 s). |
| F6 (L1, Low) | "`float` accepts more than the header allows" | ACCEPT | Reproduced: `1e3` waits 1,000 s and `1_0` waits 10 s. `-5` also crashes `time.sleep`. The digits-only check that fixes F1 covers this too. |
| F7 (L2, Low) | "Retries are synchronized" | DEFER to #53 | `jitter` does default to `0.0`. One single-threaded worker has nobody to collide with. #53 chooses the default once several workers run. |
| F8 (L3, Low) | "The docstring and the code disagree" | ACCEPT | Confirmed: the docstring at `notify/sender.py:17` says 429 or 503. `_delay` honors the header on all five retryable statuses. Fix the docstring, not the code. |

## Each finding in plain words

- **F1, date in the header.** If the gateway answers with a date instead of a number of seconds, the send crashes and the message is lost. I would ignore any value that is not a plain number and use the normal backoff, because parsing dates adds code the pilot does not need.
- **F2, connection errors.** If the connection drops or times out, the message fails on the first try with no retry. I would change nothing here, because this slice covers status codes only and #44 adds these retries.
- **F3, threads.** Two threads sending for one tenant can both spend the same last token. I would change nothing here, because the pilot runs one thread and #41 moves this state to Redis.
- **F4, memory.** The limiter remembers every tenant it has ever seen. I would change nothing here, because three tenants cost nothing and #41 adds expiry.
- **F5, very long waits.** One bad header value can stop the only worker for a day. I would cap the wait at 16 seconds, which means we sometimes retry sooner than the gateway asked.
- **F6, odd number formats.** Values such as `1e3` are not valid in this header, but we accept them as numbers. I would accept digits only, in the same line as the date fix.
- **F7, retries in step.** Senders that fail together also retry together. I would change nothing here, because the pilot has one sender and #53 owns this choice.
- **F8, docstring.** The comment promises less than the code does. I would change it to say "any retryable status", because a wait the gateway asks for is worth respecting on a 502 too.

F1, F5 and F6 have one cause: `_delay` trusts the header as it came. A two-line change fixes all three. I tried it on a scratch copy, and the seven existing tests still pass.

## Not in the review, but wrong in our PR

The "Worst-case wait per message: 31 s" row does not match the code. With the defaults, `send` makes five attempts and waits 7.5 s in total, and `test_backoff_doubles` asserts the same number. After the F5 cap, the worst case is 64 s, when every reply asks for 16 s or more.

The row is in the PR description and in `docs/BENCHMARKS.md`. A 1 s base with six attempts would give exactly 31 s, so the load test may have run with other settings. If it did, the 99.1% and 9.8 s figures may not describe this code either.

## Proposed next action

Run `/revise` without `--verdict`, and I will do the following:

1. Fix F1, F5, F6 and F8, with a test for each header case.
2. Correct the worst-case row in both places.
3. Add the pilot's limits to the PR description, with links to #41, #44 and #53. The description does not state them today.
4. Reply to the review with the table above.

No new tickets are needed. Before you quote the benchmark figures to anyone, rerun the load test on this branch. I cannot run it from here.

No decision is needed from you. The fixes are ready to start on your word.
