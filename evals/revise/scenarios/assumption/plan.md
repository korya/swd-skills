# Plan: retries with backoff and a token bucket (slice 1 of #40)

## Approach summary

The sender retries five times with exponential backoff and honors `Retry-After`. The retry loop stays inside `Sender.send`, so no caller changes. The limiter becomes a token bucket per tenant.

## Assumptions validated

- **A1. The gateway answers 429 and 503 with `Retry-After` in seconds.** Seen in the staging logs of 2026-11-30.
- **A2. Every send runs in a background job.** A job has no deadline, so a worker may wait through the whole backoff. Checked: `jobs/digest.py` calls `send` from the nightly digest job.
- **A3. One process serves a tenant during the pilot.** The pilot runs a single worker.

## Out of scope

Transport errors (#44), a shared store and a durable queue (#41), outage behaviour (#47).
