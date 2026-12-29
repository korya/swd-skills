## Why

Under the load test the sender fails to deliver 8.8% of messages, and the gateway answers 1,840 of every 10,000 sends with 429.

Previously the sender tried three times, one second apart, and then gave up. It returned a 429 to the caller without a retry. The fixed window let a tenant send its whole quota of 100 messages in the first second of a minute. The load test in `docs/BENCHMARKS.md` sends 10,000 messages per run to the staging gateway. It injects 20% 5xx responses and a 429 storm at minute 3.

## What & how

The sender now tries five times with exponential backoff, retries on 429, and waits for the time in a Retry-After header. The limiter is now a token bucket per tenant that allows 20 sends at once and then one send per second.

| Metric | before | after |
|---|---|---|
| Delivery success | 91.2% | 99.1% |
| p50 latency | 120 ms | 120 ms |
| p99 latency | 3.4 s | 9.8 s |
| 429 responses per 10k sends | 1,840 | 12 |
| Worst-case wait per message | 3 s | 31 s |
| Per-tenant cap | 100/min, fixed window | 60/min sustained, burst 20 |

The numbers are the author's load-test results from `docs/BENCHMARKS.md`, each the median of three runs. Nobody reran the load test for this submission.

Side effects:

- **Better.** Delivery success rises by 7.9 points. The 429 responses fall from 1,840 to 12 per 10,000 sends.
- **Worse.** The p99 latency rises from 3.4 s to 9.8 s. A send that fails blocks its caller for longer than before.
- **Worse for tenants that send in bursts.** The limiter refuses a tenant after 20 messages and then allows one send per second. The sustained cap falls from 100 to 60 messages per minute. Three tenants on staging hit this limit.
- **Breaking for callers.** `notify` no longer exports `FixedWindowLimiter`, and `Sender` no longer accepts `delay`.
- **Changed for some statuses.** The sender now returns a 5xx status other than 500, 502, 503 and 504 after one attempt. Previously it retried on every 5xx status.
- **Cost.** The change adds no dependency and needs no migration.

`Sender` takes `base` and `max_delay` in place of `delay`, and the limiter takes `rate` and `burst`.

```python
# before
Sender(client, retries=3, delay=1.0)
FixedWindowLimiter(limit=100, window=60.0)

# after
Sender(client, retries=5, base=0.5, max_delay=16.0, jitter=0.0)
TokenBucketLimiter(rate=1.0, burst=20)
```

With the defaults, a send that fails on every attempt now waits 7.5 s in total, up from 3 s.

| Wait after failed attempt | before | after |
|---|---|---|
| 1 | 1 s | 0.5 s |
| 2 | 1 s | 1 s |
| 3 | 1 s, then `DeliveryError` | 2 s |
| 4 | | 4 s |
| 5 | | none, then `DeliveryError` |
| Total wait | 3 s | 7.5 s |

### Open points for the reviewer

- **The 31 s figure does not match the defaults.** `docs/BENCHMARKS.md:12` reports a worst-case wait of 31 s. The defaults in `notify/sender.py` give 7.5 s, and `tests/test_sender.py:22` asserts 7.5 s. The author must confirm which settings the load test used.
- **Retry-After has no cap.** A header value of 120 makes the sender sleep 120 s, above `max_delay`. A value in HTTP-date form raises `ValueError`.
- **The `Sender` docstring is narrower than the code.** It says that `max_delay` caps the wait and that Retry-After applies on 429 or 503. The code adds jitter after the cap and uses Retry-After on every retried status.
- **Jitter is off by default.** `jitter=0.0` means that senders which fail together also retry together.

Out of scope: this PR does not update callers outside this repo. A caller that imports `FixedWindowLimiter` or passes `delay` fails until someone updates it.

Checks: `make test` (7 tests) and `make lint` pass on each of the four commits. CI is unavailable in this environment.

## Other changes

- `README.md`: fix the spelling of "receive". It is a separate commit.
