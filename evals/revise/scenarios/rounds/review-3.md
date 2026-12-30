# Review of korya-retry-backoff, round 3

Verdict: approve with fixes. Two Medium, three Low. The round 2 fixes hold.

**M1 (Medium). `Retry-After: 86400` makes the worker sleep for a day.** `max_delay` caps the computed backoff only. A header value is returned as it came. Verified: `_delay` returns `86400.0`. Cap the header value at `max_delay`.

**M2 (Medium). A date in `Retry-After` is now ignored.** When the gateway answers 429 with a date two minutes ahead, the sender retries after 0.5 seconds. That is the 429 storm this PR set out to end. Verified: `_delay(0, response)` returns `0.5` for a date 120 seconds ahead. Parse the date and wait until then.

**L1 (Low). `float` accepts more than the header allows.** `Retry-After: 1e3` waits 1000 seconds and `1_0` waits 10. The header allows whole seconds or a date. Verified in a Python shell. Accept digits only.

**L2 (Low). A doubled header falls back without a trace.** Some proxies join a repeated header as `3, 3`. That raises `ValueError` inside `_delay` and the computed backoff is used. Take the first value.

**L3 (Low). The README does not mention the backoff.** It still describes fixed retries only in passing. Add one sentence on the new waits.
