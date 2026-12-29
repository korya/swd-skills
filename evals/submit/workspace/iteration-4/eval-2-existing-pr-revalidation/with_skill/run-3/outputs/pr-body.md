## Why

The sender loses about 9% of notifications under a flaky gateway, and a tenant can send its minute quota in one second.

The sender made three attempts one second apart, which is shorter than the gateway's typical recovery window. It treated a 429 response as a hard failure. The fixed window limiter allowed 100 sends per minute, so a tenant could send all 100 in the first second and then nothing.

## What & how

The sender now makes up to five attempts with exponential backoff, retries on 429, and honors a Retry-After header. The per-tenant limiter is now a token bucket that allows a burst of 20 messages and then one message per second.

| Staging load test, median of three runs | before | after |
|---|---|---|
| Delivery success | 91.2% | 99.1% |
| 429 responses per 10k sends | 1,840 | 12 |
| p50 latency | 120 ms | 120 ms |
| p99 latency | 3.4 s | 9.8 s |
| Worst-case wait per message | 3 s | 31 s |
| Per-tenant cap | 100/min, fixed window | 60/min sustained, burst 20 |

- **Better.** Delivery success rises from 91.2% to 99.1%. The 429 responses fall from 1,840 to 12 per 10k sends.
- **Worse.** The p99 latency grows from 3.4 s to 9.8 s. The worst-case wait per message grows from 3 s to 31 s. `Sender.send` blocks its caller during each wait.
- **Tenants.** The sustained cap drops from 100 to 60 messages per minute. A tenant that sends more than 20 messages at once is throttled and drains at one message per second. Three tenants on staging hit this limit.
- **Breaking.** The `notify` package no longer exports `FixedWindowLimiter`, and this PR adds no alias. Every caller must move to `TokenBucketLimiter`.

```python
# before
from notify import FixedWindowLimiter
limiter = FixedWindowLimiter(limit=100, window=60.0)

# after
from notify import TokenBucketLimiter
limiter = TokenBucketLimiter(rate=1.0, burst=20)
```

With the defaults the sender waits 0.5 s, 1 s, 2 s and 4 s between its five attempts. That is 7.5 s in total. A Retry-After header overrides the computed wait, and the sender applies no cap to its value. Jitter is off by default.

`docs/BENCHMARKS.md:12` reports a worst-case wait of 31 s, and the default backoff does not explain it. The default backoff adds up to 7.5 s and never reaches the 16 s cap. The benchmark does not say where the other seconds come from. Please confirm the number before merge.

The `rate` and `burst` values apply to every tenant of a limiter. This PR adds no per-tenant rate, so the three staging tenants keep the same limit as every other tenant.

`make test` passes with 7 tests and `make lint` passes on the pushed branch.

Related:
- none
