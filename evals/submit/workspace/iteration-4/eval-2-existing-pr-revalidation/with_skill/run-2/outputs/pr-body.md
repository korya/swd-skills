## Why

In the staging load test about 9% of messages were lost, and the gateway answered 1,840 of every 10,000 sends with HTTP 429.

The sender gave up before the gateway recovered. It tried three times one second apart, which is shorter than the gateway's typical recovery window. It also returned a 429 to the caller without a retry.

The fixed window limiter let a tenant send a whole minute's quota in one second. The quota was 100 messages. After that the tenant sent nothing until the window reset.

## What & how

The sender now makes up to five attempts with exponential backoff, retries a 429, and honors a `Retry-After` header. A token bucket limiter replaces the fixed window limiter. Each tenant gets a burst of 20 messages and a sustained rate of 60 messages per minute.

| | before | after |
|---|---|---|
| Delivery success | 91.2% | 99.1% |
| p50 latency | 120 ms | 120 ms |
| p99 latency | 3.4 s | 9.8 s |
| 429 responses per 10k sends | 1,840 | 12 |
| Worst-case wait per message | 3 s | 31 s |
| Per-tenant cap | 100/min, fixed window | 60/min sustained, burst 20 |

- **Better.** Delivery success rises from 91.2% to 99.1%. The 429 responses fall from 1,840 to 12 per 10,000 sends.
- **Worse.** The p99 latency rises from 3.4 s to 9.8 s. The worst-case wait per message rises from 3 s to 31 s, and `send` blocks the caller for that time.
- **Tenants.** A tenant that sent 100 messages in the first second of each minute is now throttled after 20 and drains at one per second. Three tenants on staging hit this.
- **Callers.** This is a breaking change. The `notify` package no longer exports `FixedWindowLimiter`, and `Sender` no longer accepts `delay`. Neither has an alias.
- **Cost.** The change adds no dependency and needs no migration.

The numbers come from `docs/BENCHMARKS.md`. Each is the median of three runs of 10,000 sends with 20% injected 5xx responses and a 429 storm.

Callers of the limiter change one import and one constructor call:

```python
# before
from notify import FixedWindowLimiter
limiter = FixedWindowLimiter(limit=100, window=60.0)

# after
from notify import TokenBucketLimiter
limiter = TokenBucketLimiter(rate=1.0, burst=20)
```

The benchmark measures both changes together. Its second column is "Backoff + token bucket", so it does not show which change causes the p99 rise.

The worst-case wait of 31 s in `docs/BENCHMARKS.md` line 12 does not follow from the default backoff. The default backoff waits 0.5 + 1 + 2 + 4 = 7.5 s across four waits, and `tests/test_sender.py` asserts that sum. The doc does not say where the other 23.5 s comes from. This needs an answer from the author before merge.

Each backoff wait is `base * 2**attempt` seconds, capped at `max_delay`. The defaults are a 0.5 s base and a 16 s cap. The sender retries on 429, 500, 502, 503 and 504, and it returns any other status at once. A `Retry-After` value replaces the computed delay, and the cap does not apply to it.

Each tenant starts with a full bucket of 20 tokens. One message takes one token, and the bucket refills at one token per second. `Sender` does not call the limiter. The caller still checks `allow(tenant)` before a send.

This PR does not add a deprecation alias for `FixedWindowLimiter`, a cap on `Retry-After`, or a rate that differs per tenant.

## Other changes

- `docs/BENCHMARKS.md` now shows the old and the new results side by side, with a note on the throttled tenants.
- The README fixes the spelling of "receive".

Related:
- none
