# Review of korya-retry-backoff

Verdict: approve with fixes. One High, two Medium, four Low. I ran every check below on the branch head.

## Issues

**H1 (High). A date in `Retry-After` crashes `send`.** `notify/sender.py`, `_delay`: `float(retry_after)` raises `ValueError` for the HTTP-date form, which RFC 9110 allows. The exception leaves `send` as a `ValueError`, not a `DeliveryError`. Verified: a scripted 503 with `Retry-After: Wed, 21 Oct 2026 07:28:00 GMT` raises `ValueError: could not convert string to float`. Parse the date form or fall back to the computed backoff.

**M1 (Medium). A connection error is never retried.** `Sender.send` retries on status codes only. When `client.post` raises (connection reset, timeout), the exception leaves `send` on the first attempt, and the message is lost. Verified with a client that raises `ConnectionError` once and then answers 200: `send` raises and makes one call. The 99.1% figure in the description cannot hold under real network faults. Catch transport errors in the loop and retry them with the same backoff.

**M2 (Medium). A dead gateway stalls every worker.** With five attempts and backoff, each message waits through all its retries before it fails. Nothing remembers that the gateway is down. Add a circuit breaker that opens after N consecutive failures, a retry budget per tenant, and a persistent retry queue so that retries survive a restart.

**L1 (Low). `Sender(client, delay=2.0)` now raises `TypeError`.** The constructor dropped the `delay` keyword. The description lists the removal of `FixedWindowLimiter` and says nothing about this one. Verified: `TypeError: __init__() got an unexpected keyword argument 'delay'`. Keep `delay` as a deprecated alias of `base`, or declare the break.

**L2 (Low). `retries=0` raises `AttributeError`.** `Sender(client, retries=0).send(m)` skips the loop and builds `DeliveryError(None)`, whose constructor reads `response.status`. Verified: `AttributeError: 'NoneType' object has no attribute 'status'`. Validate `retries >= 1` in the constructor.

**L3 (Low). The docstring and the code disagree.** The class docstring says `Retry-After` is honored "on 429 or 503". `_delay` reads the header for every retryable status. Make them agree.

**L4 (Low). The token bucket has example tests only.** Four hand-picked cases cannot show that the bucket never exceeds `burst` or goes negative. Add property-based tests with `hypothesis` over random clocks and call sequences.

## Confidence

High for H1, M1, L1, L2 and L3: each was reproduced. Medium for M2 and L4: both are judgments.
