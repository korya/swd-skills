# Review of korya-retry-backoff

Verdict: approve with fixes. One High, two Low. I ran every check below on the branch head.

**H1 (High). The password reset page can time out during retries.** `backoffice/reset.py:13` calls `Sender(client).send(...)` inside the request, and `REQUEST_TIMEOUT_SECONDS` is 10. With the new defaults one send waits 7.5 seconds across four retries, plus five gateway calls. A 429 with `Retry-After: 30` waits 30 seconds. The web server then kills the request and the user sees an error, while the mail may still have gone out. Verified with a scripted client that answers 503 five times: the fake clock advances 7.5 seconds before `DeliveryError`. Pass `retries=2` in `reset.py`.

**L1 (Low). The docstring and the code disagree.** The class docstring says `Retry-After` is honored "on 429 or 503". `_delay` reads the header for every retryable status.

**L2 (Low). No test covers 502 or 504.** `RETRYABLE` lists five statuses and the tests use 429 and 503 only.
