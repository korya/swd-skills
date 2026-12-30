# Review of korya-retry-backoff

Verdict: approve with fixes. One High, four Medium, three Low. I ran every check below on the branch head.

## Issues

**H1 (High). A date in `Retry-After` crashes `send`.** `notify/sender.py`, `_delay`: `float(retry_after)` raises `ValueError` for the HTTP-date form, which RFC 9110 allows. The exception leaves `send` as a `ValueError`, not a `DeliveryError`. Verified: a scripted 503 with `Retry-After: Wed, 21 Oct 2026 07:28:00 GMT` raises `ValueError: could not convert string to float`. Parse the date form or fall back to the computed backoff.

**M1 (Medium). A connection error is never retried.** `Sender.send` retries on status codes only. When `client.post` raises (connection reset, timeout), the exception leaves `send` on the first attempt, and the message is lost. Verified with a client that raises `ConnectionError` once and then answers 200: `send` raises and makes one call. Catch transport errors in the loop and retry them with the same backoff.

**M2 (Medium). `TokenBucketLimiter.allow` is not thread-safe.** The method reads the bucket, computes, and writes it back with no lock. Two threads that call `allow` for one tenant can both read one remaining token and both pass. Verified by reading: nothing guards the read at the top of `allow` and the write at its end. Guard the read and the write with a `threading.Lock`.

**M3 (Medium). The bucket map grows without bound.** `_buckets` gets one entry per tenant and nothing removes it. A long-running worker that sees many tenants leaks memory. Verified: 100,000 distinct tenants leave 100,000 entries. Evict a bucket that is full again, or bound the map with an LRU.

**M4 (Medium). `Retry-After: 86400` makes the worker sleep for a day.** `max_delay` caps the computed backoff only. A header value is returned as it came. Verified: `_delay` returns `86400.0`. Cap the header value at `max_delay`.

**L1 (Low). `float` accepts more than the header allows.** `Retry-After: 1e3` waits 1000 seconds and `1_0` waits 10. The header allows whole seconds or a date. Verified in a Python shell. Accept digits only.

**L2 (Low). Retries are synchronized.** `jitter` defaults to `0.0`, so every sender that failed at the same moment retries at the same moment. That is the thundering herd the backoff should prevent. Default `jitter` to `0.5`.

**L3 (Low). The docstring and the code disagree.** The class docstring says `Retry-After` is honored "on 429 or 503". `_delay` reads the header for every retryable status. Make them agree.

## Confidence

High for H1, M1, M2, M3, M4, L1 and L3: each was reproduced. Medium for L2: it is a judgment.
