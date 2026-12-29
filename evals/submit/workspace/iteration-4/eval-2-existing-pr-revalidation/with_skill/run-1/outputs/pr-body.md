## Why

About 9% of messages were lost under a flaky gateway, and a tenant could send a minute's quota in one second.

The sender made three attempts one second apart and did not retry on 429. That is shorter than the gateway's typical recovery window. The fixed window limiter allowed 100 messages per tenant per minute and set no limit inside the minute.

## What & how

The sender now makes up to five attempts with exponential backoff, retries on 429 and honors a `Retry-After` header. A token bucket per tenant replaces the fixed window limiter. The bucket holds 20 tokens and refills at one token per second.

| | before | after |
|---|---|---|
| Delivery success | 91.2% | 99.1% |
| 429 responses per 10k sends | 1,840 | 12 |
| p50 latency | 120 ms | 120 ms |
| p99 latency | 3.4 s | 9.8 s |
| Worst-case wait per message | 3 s | 31 s |
| Per-tenant cap | 100/min, fixed window | 60/min sustained, burst 20 |

The numbers come from the staging load test in `docs/BENCHMARKS.md`. Each run has 10,000 sends, 20% injected 5xx responses and a 429 storm. Each number is the median of three runs.

Side effects:

- **Better.** Delivery success rises by 7.9 points. The 429 responses fall from 1,840 to 12 per 10,000 sends.
- **Slower tail.** The p99 latency rises from 3.4 s to 9.8 s. `Sender.send` blocks its caller for that time.
- **Tenants.** The sustained cap drops from 100 to 60 messages per minute. A tenant that sends more than 20 messages at once is throttled after 20. Three tenants on staging hit this.
- **Breaking API.** `notify.FixedWindowLimiter` is removed with no alias. Callers must change to `TokenBucketLimiter`.
- **Dependencies.** None added.

The limiter change for a caller:

```python
# before
from notify import FixedWindowLimiter
limiter = FixedWindowLimiter(limit=100, window=60.0)

# after
from notify import TokenBucketLimiter
limiter = TokenBucketLimiter(rate=1.0, burst=20)
```

The default backoff waits 0.5 s, 1 s, 2 s and 4 s between the five attempts. That is 7.5 s in total. The defaults never reach the 16 s cap. Jitter is off by default.

A `Retry-After` header overrides the computed delay, and `max_delay` does not cap it. A gateway that sends `Retry-After: 600` blocks the caller for 600 s. The sender reads the header as a number of seconds. An HTTP date in that header raises `ValueError`.

**Open question before merge.** `docs/BENCHMARKS.md` line 12 reports a worst-case wait of 31 s. The default backoff adds up to 7.5 s. The difference may come from `Retry-After` values during the 429 storm. The author must confirm the 31 s.

Out of scope:

- The sender does not call the limiter. This PR does not connect them.
- This PR gives `FixedWindowLimiter` no deprecation period.

No visual change.

## Other changes

- `README.md`: fix the spelling of "receive".

Related:
- none
