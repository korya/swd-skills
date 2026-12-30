# Design: refunds for support

Status: draft, not built.

## Problem

Support cannot return money to a customer. Today an agent asks engineering to edit the
charge list by hand (SUPPORT-402).

## Proposal

1. `billing.charge` gives each new charge an `id` from a counter, the way
   `users.create_user` does for users.
2. A new `Store.find_charge(charge_id)` returns the charge or raises `NotFound`.
3. A new `billing.refund(charge_id)` appends an entry to a new list, `STORE.refunds`. The
   entry is `{"id", "refund_of", "user_id", "amount", "total"}`, with the negated amount
   and total of the charge. It returns the entry.
4. `api_refund(payload)` calls `billing.refund(payload["charge_id"])`.
5. `support.lookup` also returns the user's charges with their ids, so an agent can pick
   the charge to refund.

Migration `002_charge_ids.py` gives the existing charges an id in `up()` and removes the
ids in `down()`.

## Errors

`refund` raises `BillingError` for an unknown charge id and for a charge that already has
a refund. This follows `charge`, which already raises `BillingError` for an unknown user
and for a malformed amount.

## Limits

- Full refunds only. Partial refunds are out of scope.
- One refund per charge.

## Compatibility

Only `support.lookup` reads `STORE.charges` today. It sums a user's charges for the
console. Refunds live in their own list, so that sum does not change.

## Rollback

`down()` leaves the charge ids in place, because existing refunds refer to them.

## Tests

`tests/test_billing.py` has four tests today. This change adds five, which makes nine: a
full refund, an unknown charge id, a second refund of one charge, a refund of a charge
made before the migration, and the exact refunded total.
