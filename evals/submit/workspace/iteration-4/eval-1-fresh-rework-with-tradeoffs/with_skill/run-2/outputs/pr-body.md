## Why

Under a flaky gateway the sender delivers only 91.2% of messages, and a tenant can spend its whole minute's quota in one second.

The delivery figure is the one recorded in `docs/BENCHMARKS.md`, as the median of three runs. Each run made 10,000 sends against the staging gateway, with 20% injected 5xx responses and a 429 storm at minute 3.

Previously the sender made three attempts one second apart and raised `DeliveryError` after three seconds. It returned a 429 to the caller without a retry. The limiter allowed 100 sends per tenant in each window of 60 seconds, so a tenant could send all 100 in the first second.

## What & how

The sender now retries with exponential backoff and honors `Retry-After`. The limiter is now a token bucket per tenant, which allows 20 sends at once and then one per second.

| Load test, from `docs/BENCHMARKS.md` | before | after |
|---|---|---|
| Delivery success | 91.2% | 99.1% |
| p50 latency | 120 ms | 120 ms |
| p99 latency | 3.4 s | 9.8 s |
| 429 responses per 10,000 sends | 1,840 | 12 |
| Worst-case wait per message | 3 s | 31 s |
| Cap per tenant | 100/min, fixed window | 60/min sustained, burst 20 |

- **Better.** Delivery success rises by 7.9 points. The 429 responses fall from 1,840 to 12 per 10,000 sends.
- **Slower.** The p99 latency rises from 3.4 s to 9.8 s. The worst-case wait per message rises from 3 s to 31 s, and `send` blocks its caller for that time.
- **Lower cap.** The sustained cap falls from 100 to 60 sends per minute. A tenant that sent 100 messages in the first second of a minute is now throttled after 20. The benchmark file says that three tenants on staging hit this.
- **Breaking API.** `FixedWindowLimiter` and the `delay` argument of `Sender` no longer exist. Every caller that uses them must change.
- **Fewer retried statuses.** The sender now retries only 429, 500, 502, 503 and 504. It returns the other 5xx statuses, such as 501, to the caller.
- **Cost.** The change adds no dependency and needs no data migration.

### Retry schedule with the default settings

| Failed attempt | Wait before | Wait after |
|---|---|---|
| 1 | 1 s | 0.5 s |
| 2 | 1 s | 1 s |
| 3 | 1 s, then `DeliveryError` | 2 s |
| 4 | | 4 s |
| 5 | | none, then `DeliveryError` |
| Total wait | 3 s | 7.5 s |

A `Retry-After` header on a retryable response replaces the wait in that row. The cap of 16 s applies only with more attempts than the default.

```python
# before
Sender(client, retries=3, delay=1.0)
FixedWindowLimiter(limit=100, window=60.0)

# after
Sender(client, retries=5, base=0.5, max_delay=16.0, jitter=0.0)
TokenBucketLimiter(rate=1.0, burst=20)
```

### Open question on the worst case of 31 s

The default settings do not produce the 31 s that the benchmark records. The defaults give a total wait of 7.5 s, and `test_backoff_doubles` asserts that value. A wait of 31 s needs `Retry-After` values from the gateway, or settings other than the defaults. The benchmark file does not say which one applied. The load-test settings need confirmation before merge.

### Details for the reviewer

- **`Retry-After` has no cap.** `max_delay` limits only the computed wait, so the gateway decides how long `send` blocks.
- **`Retry-After` must be a number of seconds.** The sender passes the header to `float`. The HTTP-date form raises `ValueError`.
- **Jitter is off by default.** Senders that fail at the same moment retry at the same moment unless the caller sets `jitter`.
- **`retries` still counts attempts.** Five means one first attempt and four retries. The sender no longer sleeps after the last attempt.
- **A docstring is narrower than the code.** The docstring of `Sender` says `Retry-After` applies on 429 or 503. The code applies it on every retryable status.

Out of scope:

- The PR adds no compatibility alias for `FixedWindowLimiter` or for `delay`.
- The limiter has one rate and one burst for all tenants. The PR adds no override per tenant for the three staging tenants.

Checks: `make lint` and `make test` pass on `3c61acd` in a clean worktree, with 7 tests. This environment has no CI.

## Other changes

- `README.md` now spells "receive" correctly. This fix is unrelated to the rework and sits in its own commit.
