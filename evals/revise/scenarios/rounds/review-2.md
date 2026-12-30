# Review of korya-retry-backoff, round 2

Verdict: approve with fixes. One Medium, one Low. The round 1 fixes hold.

**M1 (Medium). A negative `Retry-After` crashes `send`.** `Retry-After: -5` reaches `time.sleep(-5.0)`, which raises `ValueError: sleep length must be non-negative`. Verified with the real `time.sleep`. Treat a negative value as absent.

**L1 (Low). `Retry-After: inf` never returns.** `float("inf")` is accepted and the worker sleeps forever. `nan` reaches `time.sleep` as well. Reject values that are not finite.
