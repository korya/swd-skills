## Why

The sender delivers only 91.2% of messages in the staging load test, and a tenant can spend a whole minute's quota in one second.

The 91.2% comes from `docs/BENCHMARKS.md`. The load test sends 10,000 messages per run against the staging gateway, with 20% injected 5xx responses and a 429 storm at minute 3.

Before this change the sender made three attempts one second apart. It returned a 429 to the caller without a retry. The limiter allowed 100 messages per tenant in each 60-second window and set no limit on the rate inside the window.

## What & how

The sender now makes up to five attempts with exponential backoff, retries a 429, and obeys a Retry-After header. A token bucket replaces the fixed window. Each tenant holds 20 tokens, refilled at one per second.

| | before | after |
|---|---|---|
| Delivery success | 91.2% | 99.1% |
| 429 responses per 10,000 sends | 1,840 | 12 |
| p50 latency | 120 ms | 120 ms |
| p99 latency | 3.4 s | 9.8 s |
| Worst-case wait per message | 3 s | 31 s (see flag 1) |
| Per-tenant cap | 100/min, fixed window | 60/min sustained, burst 20 |

The numbers are the author's load-test results from `docs/BENCHMARKS.md`, the median of three runs. Nobody reran the load test for this PR.

- **Better.** Delivery success rises from 91.2% to 99.1%. The 429 responses fall from 1,840 to 12 per 10,000 sends.
- **Worse.** The p99 latency grows from 3.4 s to 9.8 s. One `send` call can block its caller for longer than before.
- **Worse.** The sustained cap per tenant falls from 100 to 60 messages per minute, and a burst stops at 20. Three tenants on staging hit the new limit.
- **Breaking.** `notify` no longer exports `FixedWindowLimiter`, and `Sender` no longer accepts `delay`. The PR keeps no alias, so every caller of the old names must change.
- **Breaking.** The sender retries only 429, 500, 502, 503 and 504. Any other 5xx now returns to the caller on the first attempt. Before, it raised `DeliveryError` after three attempts.
- **Risk.** A Retry-After value has no cap. A header of `120` blocks the `send` call for 120 s. A header in the HTTP-date form raises `ValueError`.
- **Cost.** The PR adds no dependency and needs no migration.

Callers construct both classes with new arguments.

```python
# before
Sender(client, retries=3, delay=1.0)
FixedWindowLimiter(limit=100, window=60.0)

# after
Sender(client, retries=5, base=0.5, max_delay=16.0, jitter=0.0)
TokenBucketLimiter(rate=1.0, burst=20)
```

With the defaults, a failing `send` call now waits 7.5 s in total before it raises, up from 3 s.

| | before | after |
|---|---|---|
| Attempts | 3 | 5 |
| Waits between attempts | 1 s, 1 s | 0.5 s, 1 s, 2 s, 4 s |
| Wait after the last failed attempt | 1 s | none |
| Total wait before `DeliveryError` | 3 s | 7.5 s |
| Retried statuses | every 5xx | 429, 500, 502, 503, 504 |
| Retry-After header | ignored | replaces the computed wait |

Jitter exists through the `jitter` argument and is off by default. The `max_delay` cap of 16 s never applies with the default five attempts, because the longest computed wait is 4 s.

### Flags for the author and the reviewer

1. **`docs/BENCHMARKS.md:12` disagrees with the default settings.** The page gives a worst-case wait of 31 s per message. The default backoff waits 0.5 + 1 + 2 + 4 = 7.5 s in total. A total of 31 s matches 1 + 2 + 4 + 8 + 16, which is a base of 1 s with five waits. The load test may have run with settings other than the defaults in this PR, or the 31 s may include Retry-After waits. The author must say which. If the load test used other settings, the 99.1% may not hold for the defaults.
2. **`notify/sender.py:17` describes a narrower rule than the code applies.** The docstring says a Retry-After header counts on 429 or 503. The code obeys the header on every retried status, including 500, 502 and 504. Either the docstring or the code must change.

Both flags need the author's decision, so this PR changes neither line.

### Out of scope

- A cap on the Retry-After value.
- The HTTP-date form of Retry-After.
- An alias or a deprecation period for `FixedWindowLimiter` and `delay`.

### Checks

`make test` (7 tests) and `make lint` pass on each of the four commits in a clean worktree. No CI ran for this branch, because the remote has none.

## Other changes

- `README.md` corrects the spelling of "receive". The fix is its own commit and does not depend on the rework.

Related: none.
