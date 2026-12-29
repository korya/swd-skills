## Why

About 9% of notifications were lost under a flaky gateway, and a tenant could send its whole minute of quota in one second.

Previously the sender retried three times one second apart, which is shorter than the gateway's typical recovery window. It also treated 429 as a hard failure. The rate limiter allowed 100 sends per fixed 60 s window, so nothing spread the sends of a tenant across the minute.

## What & how

The sender now retries five times with exponential backoff and honors a Retry-After header. The rate limiter is now a token bucket per tenant. It allows a sustained 60 sends per minute with a burst of 20.

| Staging load test | before | after |
|---|---|---|
| Delivery success | 91.2% | 99.1% |
| 429 responses per 10k sends | 1,840 | 12 |
| p50 latency | 120 ms | 120 ms |
| p99 latency | 3.4 s | 9.8 s |
| Worst-case wait per message | 3 s | 31 s |
| Per-tenant cap | 100/min, fixed window | 60/min sustained, burst 20 |

- Behaviour changes for tenants. A tenant that sends 100 messages in the first second of a minute is now throttled after 20, then drains at one per second. Three tenants on staging hit this.
- Slow sends get slower. The p99 latency rises by 6.4 s and the worst-case wait per message rises by 28 s.
- The public API breaks. `notify` no longer exports `FixedWindowLimiter`, and this PR keeps no alias for it.
- The table measures both changes together. `docs/BENCHMARKS.md` has no run with only one of them.

Callers of the limiter change like this:

```python
# before
from notify import FixedWindowLimiter
limiter = FixedWindowLimiter(limit=100, window=60.0)

# after
from notify import TokenBucketLimiter
limiter = TokenBucketLimiter(rate=1.0, burst=20)
```

The bucket of each tenant starts full and refills at one token per second, up to 20. A new tenant can therefore send 20 messages at once.

Each retry waits `base * 2**attempt` seconds, with a 0.5 s base and a 16 s cap. With the default five attempts the computed waits are 0.5 s, 1 s, 2 s, and 4 s. A Retry-After header from the gateway overrides the computed wait.

The measured worst-case wait of 31 s is longer than the 7.5 s of computed waits. `docs/BENCHMARKS.md` does not say where the rest comes from.

The load test script is not in this repo, so a reviewer cannot rerun the numbers from this branch.

## Other changes

- `docs/BENCHMARKS.md` now shows each metric before and after the two changes, and records the tenant impact.
- `README.md` gets a one-word typo fix.

Related:
- none
