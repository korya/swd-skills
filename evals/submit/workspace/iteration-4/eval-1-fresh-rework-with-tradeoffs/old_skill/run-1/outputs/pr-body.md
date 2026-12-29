## Why

In the staging load test, 8.8% of notifications were never delivered.

The load test sends 10,000 notifications per run against the staging gateway. It injects 5xx responses on 20% of sends and a 429 storm at minute 3. `docs/BENCHMARKS.md` holds the numbers, each the median of three runs. The author measured them on staging. The load test was not rerun for this PR.

The old sender gave up after three seconds, and the old limiter allowed bursts. The sender made three attempts one second apart and returned a 429 to the caller without a retry. The limiter let a tenant send all 100 messages of a minute in its first second. The gateway answered 1,840 of 10,000 sends with a 429.

## What & how

The sender now makes five attempts with exponential backoff, retries on 429, and honors a Retry-After header. The per-tenant limiter is now a token bucket that allows 60 messages per minute sustained and a burst of 20.

| | before | after |
|---|---|---|
| Delivery success | 91.2% | 99.1% |
| 429 responses per 10k sends | 1,840 | 12 |
| p50 latency | 120 ms | 120 ms |
| p99 latency | 3.4 s | 9.8 s |
| Worst-case wait per message | 3 s | 31 s |
| Per-tenant cap | 100/min, fixed window | 60/min sustained, burst 20 |

- **Better.** Delivery success rises by 7.9 points. The 429 responses fall from 1,840 to 12 per 10,000 sends.
- **Worse.** The p99 latency grows from 3.4 s to 9.8 s. One `send` call can block its caller for 31 s, where the worst case was 3 s.
- **Who is affected.** Tenants that send in bursts. The sustained cap drops from 100 to 60 messages per minute, and a burst stops after 20 messages. Three tenants on staging hit the new limit.
- **Breaking API.** `FixedWindowLimiter` and the `delay` argument of `Sender` are gone. Code that uses either must change.
- **Narrower retry set.** The old sender retried every 5xx status. The new sender retries only 429, 500, 502, 503 and 504, and returns any other status to the caller.
- **Cost.** No new dependency and no migration.

The constructors of `Sender` and of the limiter take new arguments.

```python
# before
Sender(client, retries=3, delay=1.0)
FixedWindowLimiter(limit=100, window=60.0)

# after
Sender(client, retries=5, base=0.5, max_delay=16.0, jitter=0.0)
TokenBucketLimiter(rate=1.0, burst=20)
```

The sender decides after each reply whether to return, wait, or fail.

```mermaid
flowchart TD
    A["post the message"] --> B{"status is 429, 500, 502, 503 or 504?"}
    B -- "no" --> C["return the response"]
    B -- "yes" --> D{"last of 5 attempts?"}
    D -- "yes" --> E["raise DeliveryError"]
    D -- "no" --> F{"Retry-After header?"}
    F -- "yes" --> G["wait Retry-After seconds"]
    F -- "no" --> H["wait min(0.5 x 2^attempt, 16) s, plus jitter"]
    G --> A
    H --> A
```

A token bucket replaces the fixed window because the window cannot spread a burst. With a window, a tenant spends the whole quota at once and then sends nothing until the reset. The bucket holds 20 tokens and refills at one token per second, so sends spread across the minute.

Jitter is available and is off by default. The sender also no longer sleeps after its last attempt.

The unit tests and `make lint` pass on each of the four commits. The suite has 7 tests.

### Flagged for a decision

These three points are inside the diff. Each needs the author's call, so this PR leaves the code and the numbers as written.

- **`docs/BENCHMARKS.md:12`, worst-case wait of 31 s.** The default backoff waits 0.5 + 1 + 2 + 4 = 7.5 s across five attempts. The sum 1 + 2 + 4 + 8 + 16 gives 31 s, which fits a base of 1 s and six attempts. Please confirm that the "after" column was measured with the defaults in this PR.
- **`notify/sender.py:43-45`, Retry-After has no cap.** `max_delay` does not apply to it. In a local probe, a gateway that sent `Retry-After: 600` on every reply held one `send` call for 2,400 s. The header can also carry an HTTP date. That form fails with `ValueError: could not convert string to float: 'Wed, 30 Dec 2026 07:28:00 GMT'`.
- **`notify/sender.py:17`, docstring.** It says Retry-After applies "on 429 or 503". The code applies it on every retryable status, 500, 502 and 504 included.

## Other changes

A separate commit fixes the spelling of "receive" in `README.md`.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
