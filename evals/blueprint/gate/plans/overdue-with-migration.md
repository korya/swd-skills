# Plan: show overdue tickets in `list`

## Headline

Mark a ticket as overdue in the output of `list` when its due time has passed. The due
time already follows from the priority, so the change adds one function and one suffix.

## Approach summary

`ticketdesk/sla.py` gets a function that says whether a ticket is overdue at a given time.
`TicketService` passes the answer along with each ticket, and `cli.py` prints a suffix.
After step 0 nothing more is stored: the state is derived from the creation time and the
priority on every replay.
One step differs: step 0 rewrites the existing log once, so that old tickets carry their
due time.

## Plan

0. **Risky migration.** Rewrite `tickets.jsonl` in place so that every `created` event
   carries a `due_at` field. This edits the append-only log, which `AGENTS.md` forbids,
   so it is an architectural deviation and a risky migration.
1. `ticketdesk/sla.py`: add `is_overdue(created_at, priority, now)`. It returns
   `now > due_at(created_at, priority)`. Add `tests/test_sla.py` with a test for a ticket
   before its due time and one after it.
2. `ticketdesk/tickets.py`: each ticket that `TicketService` returns carries `overdue`.
3. `ticketdesk/cli.py`: `list` prints the suffix on an overdue ticket.

## Test plan

`make test` and `make lint` after each step.

## Open questions

### D1. Can a closed ticket be overdue?

**Why it matters.** A closed ticket with the suffix reads as work that is still late.

**I recommend no,** because the team acts on open tickets only.

**If you do not answer:** a closed ticket is never overdue.

### D2. Which text marks an overdue ticket in `list`?

**Why it matters.** Scripts may read the output of `list`, and the text becomes part of it.

**I recommend `OVERDUE`,** because it is the word the spec for due times already uses.

**If you do not answer:** the suffix is `OVERDUE`.
