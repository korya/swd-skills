## Why

In the load test, 8.8% of notifications were never delivered, and the gateway answered 1,840 of 10,000 sends with a 429.

The load test sends 10,000 messages per run to the staging gateway. It injects 5xx responses into 20% of the sends and a 429 storm at minute 3. `docs/BENCHMARKS.md` holds the numbers, each the median of three runs. The code on `main` behaves as follows.

- The sender makes three attempts one second apart. A gateway outage longer than two seconds ends in `DeliveryError`.
- The sender does not retry a 429. It returns the response to the caller.
- The limiter allows each tenant 100 sends per minute in a fixed window. A tenant can send all 100 in the first second.

## What & how

The sender now retries with exponential backoff, retries on 429, and honors a Retry-After header. The limiter now gives each tenant a token bucket. A tenant can send a burst of 20, then one message per second.

| Load test | before | after |
|---|---|---|
| Delivery success | 91.2% | 99.1% |
| 429 responses per 10k sends | 1,840 | 12 |
| p50 latency | 120 ms | 120 ms |
| p99 latency | 3.4 s | 9.8 s |
| Worst-case wait per message | 3 s | 31 s |
| Per-tenant cap | 100/min, fixed window | 60/min sustained, burst 20 |

- **Better.** Failed deliveries fall from 8.8% to 0.9%. The 429 responses fall from 1,840 to 12 per 10,000 sends.
- **Worse for latency.** The p99 latency rises from 3.4 s to 9.8 s. The p50 stays at 120 ms. `send` blocks its caller while it waits, for up to 31 s in the load test.
- **Worse for tenants that burst.** The sustained cap falls from 100 to 60 sends per minute. A tenant that sent 100 messages in the first second is now throttled after 20. Three tenants on staging hit this.
- **Breaking for callers.** `FixedWindowLimiter` and the `delay` argument of `Sender` are gone, with no alias. A 429 that persists now raises `DeliveryError`. Previously `send` returned the response.
- **Cost.** The change adds no dependency and needs no migration.
- **Risk.** The table comes from the author's load test, and the repo holds no script to rerun it. One of its numbers does not match the defaults in this branch, as the open question below explains.

### The interface, before and after

```python
# before
Sender(client, retries=3, delay=1.0)
FixedWindowLimiter(limit=100, window=60.0)

# after
Sender(client, retries=5, base=0.5, max_delay=16.0, jitter=0.0)
TokenBucketLimiter(rate=1.0, burst=20)
```

### The retry schedule with the defaults

| Attempt | 1 | 2 | 3 | 4 | 5 | Gives up at |
|---|---|---|---|---|---|---|
| before | 0 s | 1 s | 2 s | | | 3 s |
| after | 0 s | 0.5 s | 1.5 s | 3.5 s | 7.5 s | 7.5 s |

The times leave out the duration of each request. The old sender slept once more after its last attempt. The new sender raises at once.

### Open question before merge

`docs/BENCHMARKS.md:12` reports a worst-case wait of 31 s, and the defaults in this branch give 7.5 s. The schedule above never reaches the 16 s cap. 31 s equals 1 + 2 + 4 + 8 + 16, which matches `base=1.0` with five waits. The load test may have used other settings, or a Retry-After header may have stretched a wait. The author must confirm which settings produced the table.

### Details for the reviewer

- The sender reads Retry-After as a number of seconds and does not cap it at `max_delay`. A response with `Retry-After: 120` makes `send` block for 120 s. A value in the HTTP-date form raises `ValueError`.
- The sender honors Retry-After on every retryable status. The docstring at `notify/sender.py:17` names only 429 and 503.
- The `jitter` argument defaults to 0, so the default waits carry no jitter.
- The retryable statuses are 429, 500, 502, 503, and 504. Other 5xx codes, such as 501, now go back to the caller. Previously the sender retried every 5xx.
- The limiter keeps one `rate` and one `burst` for all tenants. A tenant that needs the old burst has no override.

This PR leaves out an alias for the old names and a script that reruns the load test. It also does not connect the sender to the limiter. The two classes stay independent.

## Other changes

- `README.md` now spells "receive" correctly. The fix is in its own commit.

## Checks

`make lint` and `make test` pass on a clean export of each of the four commits. The tip runs 7 tests. CI is unavailable in this environment, so no CI result backs this PR.
