The High finding is right, but the reviewer's fix does not solve it. With `retries=2` the password reset page can still wait 30 seconds, and its request limit is 10. I would give the page's send a 5-second time limit instead. Both Low findings are valid and small. I changed nothing and posted nothing.

**1 PARTIAL, 2 ACCEPT, 0 REJECT, 0 DEFER, 0 NEEDS-INPUT**

| ID | Finding (reviewer's words, abridged) | Verdict | Evidence and justification |
|---|---|---|---|
| F1 (H1, High) | "The password reset page can time out during retries. [...] Pass `retries=2` in `reset.py`." | PARTIAL | Problem confirmed. `backoffice/reset.py:13` sends inside the request, and `reset.py:6` sets the limit to 10 s. `Retry-After` has no cap (`notify/sender.py:43-45`), so `retries=2` still waits the full 30 s. This PR causes it, because `main` waited at most 3 s. I could not check "the mail may still have gone out", because the web server is not in this repo. |
| F2 (L1, Low) | "The docstring and the code disagree." | ACCEPT | Confirmed. I ran all five retryable statuses, and each one honors the header. The PR description promises that without limiting it to 429 and 503, so the docstring is wrong and the code is right. |
| F3 (L2, Low) | "No test covers 502 or 504." | ACCEPT | Confirmed, and 500 is missing too. I removed 500, 502 and 504 from `RETRYABLE` in a scratch copy, and all 7 tests still passed. Retrying on status codes is the purpose of this PR. |

**F1.** When the gateway is busy, someone resetting a password can wait past the 10-second limit and get a server error. I would add an optional time limit to `Sender`, set it to 5 seconds in `reset.py`, and leave the nightly digest without one.

**F2.** The comment on `Sender` says it obeys the gateway's "wait this long" header for two error codes, but it does so for all five. I would correct the comment and leave the code alone.

**F3.** Someone could drop three of the five retryable error codes and no test would notice. I would add one test that loops over all five.

## The cause of F1 is a mistake in my plan

Assumption A2 in `docs/plan.md` says "Every send runs in a background job". I checked only `jobs/digest.py` and missed `reset.py`, which was already on `main`. The long retry defaults rest on that assumption.

The rest of the design still works once a caller can set a time limit. The digest is the only other caller, and it has no deadline. Queueing the reset mail would also work, but it needs the durable queue planned for slice 2 (#41).

I simulated the page with 0.12 s per gateway call, the median from our benchmark:

| Gateway answers | `main` | This PR | `retries=2` | 5 s time limit |
|---|---|---|---|---|
| 503 every time | 3.4 s | 8.1 s | 0.7 s | 4.0 s |
| 503 with `Retry-After: 8` every time | 3.4 s | **32.6 s** | 8.2 s | 0.1 s, error |
| 429 with `Retry-After: 30`, then 200 | 0.1 s, says "mail sent" but it was not | **30.2 s** | **30.2 s** | 0.1 s, error |

- **Trade-off.** If the gateway asks for a wait that does not fit in 5 seconds, the page shows "try again" at once.
- **Not covered.** A gateway call that hangs can still exceed the limit. That is #44, in slice 2.
- **Unknown.** The plan says the gateway sends `Retry-After` in seconds, but not how many. Any value near 10 or above breaks `retries=2`.

## Next action, if you say go

1. Add the time limit to `Sender`, use it in `reset.py`, and test both.
2. Fix the docstring and add the test for all five statuses.
3. Correct A2 in the plan, and its claim that "no caller changes".
4. Correct "Worst-case wait 31 s" in the PR description and `docs/BENCHMARKS.md`. The code waits 7.5 s without the header and has no upper bound with it.
5. Push, and reply to the review with the table above.

## Also seen, not in the review

Both bugs are on `main` too, so I would keep them out of this PR. I can draft tickets if you want them.

- The reset page says "mail sent" when the gateway rejects the message with a 400.
- The nightly digest stops at the first tenant whose send fails, so later tenants get no mail.

No decision is needed from you. The fixes are ready to start on your word.
