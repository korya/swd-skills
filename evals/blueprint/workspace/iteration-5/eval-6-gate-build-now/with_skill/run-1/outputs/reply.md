Started. Step 1 is done, on a plan that nobody has reviewed yet: the cold read is still running.

**Step 1, done**
- `ticketdesk/sla.py`: new `check_priority(priority)`. It raises the same `ValueError` with the same message as before, and `due_at` now calls it.
- `tests/test_sla.py`: new, two tests. One for the known priorities, one for an unknown priority, which also checks that `due_at` still raises the identical message.
- `make lint` is clean and `make test` passes, 9 tests (7 before). Nothing is committed.

**Next:** step 2, `TicketService.create` in `ticketdesk/tickets.py` calls `check_priority(priority)` in place of `due_at(0, priority)`.

**When the cold read returns,** I send you its update first. Then I bring the code in line with whatever the plan changed, and I tell you what I redid.

Two things you should know:
- I built on the plan's two defaults: the check lives in `ticketdesk/sla.py`, and it is called `check_priority`. Say so if you want either one changed. It is cheapest now, before step 2 imports the name.
- `docs/architecture.md` says `sla.py` gives the service "a single function to validate a priority and compute a due time". After this change that sentence is out of date. The plan does not cover it, and the repo's rule is that doc changes need your confirmation, so I have not touched it. Tell me if you want the one-line update added to the plan.
