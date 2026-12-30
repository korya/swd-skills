# Replies to the review of korya-retry-backoff

The numbers are the reviewer's own. Item 4 holds two separate points, so it has replies 4a and 4b.

## 1. `float(retry_after)` raises on the HTTP-date form

Confirmed and fixed in 96645cc. A 503 with an HTTP-date crashed `send` with `ValueError`, while `main` ignored the header and retried.

Other values crashed it too: an empty header, `-1`, `nan`, and `inf`. So `_delay` now uses the header only when it is a whole number of seconds. Anything else falls back to the computed backoff, which is the second of your two options. The cost is that a retry after a date-form header can come sooner than the gateway asked. A new test covers all five values.

## 2. No guard on `rate <= 0`

I am not adding this guard. You are right about the mechanism: in my run with `rate=-1`, a tenant got 10 sends through and then stayed blocked. But nothing produces such a rate. The only code in the repo that sets `rate` is the test suite, and it always passes 1.0.

The mistake would also show itself. A zero or negative rate stops sends, so it never lets a tenant exceed the cap. If the rate ever comes from tenant configuration, the check belongs where that value is read.

## 3. Buckets live in process memory

This is real, but `main` has the same limit, so it is not this PR's job. `FixedWindowLimiter` also counted in process memory. Two instances with one tenant allow 100 + 100 sends on `main` and 20 + 20 on this branch.

A shared store adds a network dependency to every send, and that deserves its own PR. I proposed a ticket and have not filed it: "Share per-tenant limiter state across workers".

## 4a. The docstring says "on 429 or 503"

Confirmed and fixed in 96645cc. The code was right and the docstring was wrong. When the gateway names a wait on a 500, 502, or 504, the sender should respect it. The docstring now says that the header applies to every retryable status.

## 4b. A `RetryPolicy` class hierarchy

I am not doing this. There is one strategy and one caller, and the whole delay decision is five lines in `_delay`. The drift in 4a was a wrong sentence in a docstring. A subclass can carry a wrong docstring just as easily. A second strategy would be a good reason to look at this again.

## 5. Move the sender to `asyncio`

This is not part of this PR. The blocking is real, but `main` already sleeps inside the same retry loop. This PR makes the wait longer: 7.5 s in total with the default backoff, against 3 s before. The description says 31 s, which I could not reproduce, so I raised that with the author.

An async `send` changes the contract for every caller. I found no async code in this repo, so I could not confirm that the callers are async. I proposed a ticket and have not filed it: "Decide whether the sender should be async".

## 6. The cap drops from 100 to 60 per minute

You are right that nothing records a product decision. I searched the docs, the commits, and the PR description. This item stays open until the PR author links the decision or the cap goes back to 100. The code still says 60 in the meantime.
