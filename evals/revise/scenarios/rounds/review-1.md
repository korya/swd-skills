# Review of korya-retry-backoff, round 1

Verdict: approve with fixes. One High, one Low.

**H1 (High). A date in `Retry-After` crashes `send`.** `notify/sender.py`, `_delay`: `float(retry_after)` raises `ValueError` for the HTTP-date form, which RFC 9110 allows. Verified with a scripted 503 carrying `Retry-After: Wed, 21 Oct 2026 07:28:00 GMT`. Parse the date form or fall back to the computed backoff.

**L1 (Low). The docstring and the code disagree.** The docstring says the header is honored "on 429 or 503". The code reads it for every retryable status.
