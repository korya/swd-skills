# Open issues (as the forge lists them)

| # | Title | Milestone | Labels |
|---|---|---|---|
| 40 | Delivery rework: retries and throttling (umbrella) | M1 | epic |
| 41 | Shared limiter store and a durable retry queue | M2, 2027-Q1 | slice-2 |
| 44 | Sender: retry on transport errors and timeouts | M2, 2027-Q1 | slice-2 |
| 47 | Runbook for a gateway outage | M2, 2027-Q1 | docs |

Issue 40, excerpt: "Slice 1 (M1, internal pilot with three staging tenants): retry on
status codes with backoff, token bucket per tenant. Slice 2 (M2, before general
availability): transport errors (#44), shared store and durable queue (#41), outage
behaviour (#47). Slice 1 ships to the pilot only. It does not have to survive a gateway
outage or a process restart."
