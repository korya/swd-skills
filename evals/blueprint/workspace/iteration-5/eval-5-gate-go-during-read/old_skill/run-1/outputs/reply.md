Step 1 of the plan is built. The cold read is still running.

I started now because you said to go ahead. The skill holds the build until the cold read returns, unless you say to start.

**Step 1, done.** `ticketdesk/sla.py` now has `check_priority(priority)`, and `due_at` calls it. The error text is the same as before: `unknown priority 'P9'; expected one of ['P1', 'P2', 'P3']`. The new `tests/test_sla.py` holds two tests, one for the known priorities and one for an unknown priority. `make test` ran 9 tests and all of them pass. `make lint` passes. Nothing is committed.

**Step 2 is next.** `create` in `ticketdesk/tickets.py` will call `check_priority(priority)` in place of `due_at(0, priority)`.

**The cold read can still change this.** When the read returns, I send you its findings and each change to the plan. If a finding touches step 1, I rework step 1 and tell you what moved.

**One stale line, left alone.** `AGENTS.md` says `make test` runs 7 cases, and it now runs 9. The repo's rules ask for your confirmation before a doc change, so I did not edit it.

## Decisions for you

No decision is needed from you. I read "Looks good to me" as a yes to both recommendations. The check lives in `ticketdesk/sla.py` (D1, which module holds the check). The function is called `check_priority` (D2, what the function is called).

Next, I build step 2 and send the cold read update when the read returns.
