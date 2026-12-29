## Why

About 9% of notifications were lost when the gateway was flaky, and a tenant could send its whole minute's quota in one second.

The sender retried three times one second apart and treated 429 as a hard failure. The sender commit on this branch reports that the gateway needed a few seconds to recover, so those retries ended too early.

The fixed window limiter allowed each tenant 100 sends per 60 s window and put no bound on a burst. The baseline load test recorded 1,840 responses with status 429 per 10,000 sends.

## What & how

The sender now retries five times with exponential backoff, retries on 429, and honors a Retry-After header. The rate limiter is now a token bucket that allows each tenant 60 sends per minute sustained and a burst of 20.

| Metric | Before | After |
|---|---|---|
| Delivery success | 91.2% | 99.1% |
| 429 responses per 10k sends | 1,840 | 12 |
| p50 latency | 120 ms | 120 ms |
| p99 latency | 3.4 s | 9.8 s |
| Worst-case wait per message | 3 s | 31 s |
| Per-tenant cap | 100/min, fixed window | 60/min sustained, burst 20 |

Side effects:

- **Better.** Delivery success rises from 91.2% to 99.1%. Responses with status 429 fall from 1,840 to 12 per 10,000 sends.
- **Worse.** The p99 latency rises from 3.4 s to 9.8 s. The worst-case wait for one notification rises from 3 s to 31 s, and a caller of `send` blocks for that time.
- **Changes for tenants.** The sustained cap falls from 100 to 60 sends per minute. A tenant that sends 100 notifications in one second is now blocked after 20. Three tenants on staging hit this.
- **Breaks callers.** `notify` no longer exports `FixedWindowLimiter`, and `Sender` no longer accepts `delay`.

The numbers come from `docs/BENCHMARKS.md`, which this PR refreshes. The load test sends 10,000 notifications per run to the staging gateway, with 20% injected 5xx responses and a 429 storm at minute 3. Each number is the median of three runs. The After column measures both changes together, so it does not show the effect of each change alone.

Callers must change the limiter import and the `Sender` arguments.

```python
# before
from notify import FixedWindowLimiter, Sender
limiter = FixedWindowLimiter(limit=100, window=60.0)
sender = Sender(client, retries=3, delay=1.0)

# after
from notify import TokenBucketLimiter, Sender
limiter = TokenBucketLimiter(rate=1.0, burst=20)
sender = Sender(client, retries=5, base=0.5, max_delay=16.0, jitter=0.0)
```

With the defaults the sender waits 7.5 s in total between its five attempts. The four waits are 0.5 s, 1 s, 2 s, and 4 s. The 16 s cap takes effect only when a caller raises `retries`. A Retry-After header replaces the computed delay, and `max_delay` does not cap it. Jitter is off by default.

The token bucket holds 20 tokens per tenant and refills one token per second. A tenant under constant pressure gets 20 sends at once, 79 sends in its first minute, and 60 sends in each later minute. The fixed window gave that tenant 100 sends at once in every minute.

The sender does not call the limiter. A caller checks `allow(tenant)` before it sends, as before.

**Open question.** `docs/BENCHMARKS.md` line 12 records a worst-case wait of 31 s, and the default backoff waits sum to 7.5 s. A Retry-After header can lengthen a wait, but the doc does not say where the 31 s comes from.

## Other changes

A typo fix in `README.md` rides along. It changes "recieve" to "receive".

Related:
- none
