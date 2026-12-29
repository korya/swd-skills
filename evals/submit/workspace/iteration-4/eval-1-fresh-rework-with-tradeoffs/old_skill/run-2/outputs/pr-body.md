## Why

In the load test, 8.8% of sends were not delivered, and a tenant could spend a whole minute of quota in one second.

The sender made three attempts one second apart, so a gateway that needed longer to recover failed the send. It also returned a 429 to the caller as a normal response. The limiter allowed 100 sends per tenant in each 60 s window, with no limit on how fast a tenant spent them.

The numbers in this description come from `docs/BENCHMARKS.md`. That load test is 10,000 sends per run against the staging gateway, with 20% injected 5xx responses and a 429 storm at minute 3. The author ran it. The checks for this PR did not run it again.

## What & how

The sender now makes up to five attempts with exponential backoff, retries on 429, and obeys a Retry-After header. The limiter for each tenant is now a token bucket that allows one send per second with a burst of 20.

| | before | after |
|---|---|---|
| Delivery success | 91.2% | 99.1% |
| 429 responses per 10k sends | 1,840 | 12 |
| p50 latency | 120 ms | 120 ms |
| p99 latency | 3.4 s | 9.8 s |
| Worst-case wait per message | 3 s | 31 s |
| Per-tenant cap | 100/min, fixed window | 60/min sustained, burst 20 |

- **Better.** Delivery success rises by 7.9 points. The 429 responses fall from 1,840 to 12 per 10k sends.
- **Slower tail.** The p99 latency grows from 3.4 s to 9.8 s. The benchmark page reports a worst-case wait of 31 s per message, up from 3 s.
- **Lower cap for tenants.** The sustained cap drops from 100 to 60 sends per minute. A tenant that sends 100 messages in the first second is throttled after 20. Three tenants on staging hit this.
- **Breaking API.** The package no longer exports `FixedWindowLimiter`, and `Sender` no longer takes `delay`. No other code in this repo calls either. Callers in other repos must change.
- **Changed outcomes.** A 429 that outlasts every attempt now raises `DeliveryError`. A 5xx status outside the retry list, such as 501, now returns to the caller without a retry.
- **No new dependency and no migration.** The limiter keeps its state in process memory, as before.

The constructor calls with their defaults, before and after:

```python
# before
Sender(client, retries=3, delay=1.0)
FixedWindowLimiter(limit=100, window=60.0)

# after
Sender(client, retries=5, base=0.5, max_delay=16.0, jitter=0.0)
TokenBucketLimiter(rate=1.0, burst=20)
```

**The 31 s figure does not match the default arguments, and the author must confirm it.** With the defaults the sender waits 0.5 + 1 + 2 + 4 = 7.5 s across four waits, and `tests/test_sender.py` asserts that total. `docs/BENCHMARKS.md` line 12 reports 31 s, which equals 1 + 2 + 4 + 8 + 16. The load test may have used other arguments or a Retry-After value. This PR leaves the reported number as the author wrote it.

**Retry-After has no upper limit and must be a number of seconds.** A run against this branch waited 120 s on a 500 response with `Retry-After: 120`, although `max_delay` was 16. An HTTP-date value raises `ValueError`. The docstring names 429 and 503, and the code obeys the header on every retried status.

**Jitter is off by default.** Senders that fail together retry together unless the caller sets `jitter`.

**One PR carries both reworks because the load test measured them together.** The benchmark column is "Backoff + token bucket", so the page cannot credit a number to one rework alone. Each rework has its own commit and reverts alone.

This PR does not keep an alias for `FixedWindowLimiter`. It adds no way to give one tenant a higher rate or burst.

`make lint` and `make test` pass on the committed tree of each of the four commits, with 7 tests at the head. No visual change, because this library renders nothing. CI is not available in this environment, so no CI check ran.

## Other changes

- `README.md` now spells "receive" correctly. The fix has its own commit.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
