## Why

A flaky gateway cost about 9% of notifications, and a tenant could send a whole minute's quota in one second.

The sender made three attempts one second apart, which is shorter than the gateway's typical recovery window. It also returned a 429 to the caller without a retry. The limiter allowed 100 sends per tenant in each 60 s window, and it set no rate inside the window.

## What & how

The sender now makes up to five attempts with exponential backoff, retries a 429, and honors a Retry-After header. The per-tenant limiter is now a token bucket that allows a burst of 20, then 60 sends per minute.

| | before | after |
|---|---|---|
| Delivery success | 91.2% | 99.1% |
| 429 responses per 10k sends | 1,840 | 12 |
| p50 latency | 120 ms | 120 ms |
| p99 latency | 3.4 s | 9.8 s |
| Worst-case wait per message | 3 s | 31 s |
| Per-tenant cap | 100/min, fixed window | 60/min sustained, burst 20 |

- **Better.** Delivery success rises by 7.9 points, and 429 responses fall from 1,840 to 12 per 10k sends.
- **Worse.** The p99 latency rises from 3.4 s to 9.8 s. The worst-case wait for one message rises from 3 s to 31 s. `Sender.send` sleeps between attempts, so a caller blocks for that time.
- **Tenants affected.** A tenant that sent 100 messages in the first second of a minute is now throttled after 20. Its bucket then refills at one send per second. Three tenants on staging hit this.
- **Breaking API change.** `FixedWindowLimiter` leaves the `notify` exports and has no alias. Callers must import `TokenBucketLimiter` and pass `rate` and `burst`.

The numbers are the ones recorded in `docs/BENCHMARKS.md`. The load test sends 10,000 messages per run to the staging gateway, with 20% injected 5xx responses and a 429 storm at minute 3. Each number is the median of three runs. The after column measures both changes together, so the table cannot attribute a number to the sender or to the limiter.

```python
# before
from notify import FixedWindowLimiter
limiter = FixedWindowLimiter(limit=100, window=60.0)

# after
from notify import TokenBucketLimiter
limiter = TokenBucketLimiter(rate=1.0, burst=20)
```

The backoff waits `base * 2**attempt` seconds before each retry, with a 0.5 s base and a 16 s cap. The defaults give five attempts and four waits of 0.5 s, 1 s, 2 s, and 4 s. A Retry-After header on a retryable response replaces the computed wait, and `max_delay` does not cap it.

The 31 s worst case in `docs/BENCHMARKS.md` line 12 is above what the default schedule explains. The default schedule waits 7.5 s in total. The doc does not say where the difference comes from. Uncapped Retry-After waits can explain it, but nobody confirmed that for this PR. This is an open question for the author.

The limiter only answers yes or no. `allow()` returns `False` when the bucket is empty, and it does not queue the send. The sender does not call the limiter, so the caller still decides what to do with a throttled message.

Out of scope: a compatibility alias for `FixedWindowLimiter`, and a rate or a burst per tenant.

## Other changes

- The README spelled "receive" wrong. A separate commit fixes it.

Related:
- none
