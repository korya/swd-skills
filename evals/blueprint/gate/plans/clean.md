# Plan: give the priority check its own function

## Headline

Move the check of a ticket's priority into one named function. Today `create` validates
the priority by calling `due_at(0, priority)` and throwing the result away.

## Approach summary

`ticketdesk/sla.py` gets `check_priority(priority)`, which raises the same `ValueError`
with the same message that `due_at` raises today. `due_at` and `TicketService.create` both
call it. The behaviour of every command stays the same, so no spec and no output changes.

## Plan

1. `ticketdesk/sla.py`: add `check_priority(priority)`. It raises the `ValueError` that
   `due_at` raises today for an unknown priority, and `due_at` calls it. Add
   `tests/test_sla.py` with one test for a known priority and one for an unknown one.
2. `ticketdesk/tickets.py`: `create` calls `check_priority(priority)` in place of
   `due_at(0, priority)`.

## Test plan

`make test` and `make lint` after each step.

## Open questions

### D1. Which module holds the check?

**Why it matters.** The other modules import the function from there, and a later move
touches every caller.

**I recommend `ticketdesk/sla.py`,** because the allowed priorities are the keys of
`SLA_HOURS`, which lives there.

**If you do not answer:** the check lives in `ticketdesk/sla.py`.

### D2. What is the function called?

**Why it matters.** The name appears in `tickets.py` and in the tests.

**I recommend `check_priority`,** because it says what the function does.

**If you do not answer:** the function is called `check_priority`.
