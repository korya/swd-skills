# Design: refunds for support

Status: draft, not built.

## Problem

Support cannot return money to a customer. Today an agent asks engineering to edit the
charge list by hand (SUPPORT-402).

## Proposal

Add `billing.refund(charge_id)`. It looks the charge up, appends a refund entry with the
negated total to `STORE.charges`, and returns the entry. `api_refund(payload)` exposes it.

The lookup needs no new code. `STORE.find_charge(charge_id)` already returns a charge by
its id and raises `NotFound` for an unknown id, the same way `find_user_by_email` does.

A refund returns the full total, tax included. For example, a charge of 12.34 has a total
of 1296 cents, so its refund entry carries -1296.

## API

`api_refund({"charge_id": 7, "amount": "5.00"})` refunds 5.00 of charge 7. `amount` is
optional. Without it the whole total is refunded.

## Limits

- Full refunds only. Partial refunds are out of scope for this design.
- One refund per charge. A second refund of the same charge raises `BillingError`.

## Tests

`tests/test_billing.py` gains a happy-path test for a full refund.
