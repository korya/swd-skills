FINDINGS

**1. Blocker — Step 2, `Ticket.is_overdue`**
- What: The code returns `now > self.due_at` and never checks the state, so closed tickets past due count as overdue. `ticketdesk overdue` would list them, printed with state `closed`, because the step 3 formatter does check state.
- Evidence: The plan's own docstring says "past the due time and not closed", and TKT-014 says "A `closed` ticket is never overdue". The e2e comment "only #3" after `close 2` would be false: #2 (due 1700014400) still passes the filter.

**2. Blocker — Step 2, `TicketService.now()`**
- What: `self.store._clock()` raises `AttributeError`, because the store's attribute is public `clock`. The plan's claim of a "private attribute `_clock` (`ticketdesk/store.py:16`)" is wrong.
- Evidence: `ticketdesk/store.py:16` reads `self.clock = clock`. The plan contradicts itself: the conventions section says `now()` "calls `store.clock()`", and step 4 sets `self.store.clock.now`.

**3. Blocker — Step 1, CLI-010 text: "prints nothing and exits with code 1"**
- What: The spec text put up for sign-off says an empty result exits 1, while the rest of the plan and the project say 0. Exit 1 would also be indistinguishable from the traceback exit the plan cites as a risk.
- Evidence:
  - Test plan: "`overdue` on a missing log prints nothing, exits 0".
  - Step 3 adds no non-zero return, and the counterfactual lists exit codes under "Nothing else changes".
  - `docs/product-specs/cli.md:54-56` (CLI-008): a successful command exits 0.
  - `cli.md:42-43` (CLI-006): an empty `list` just "prints nothing".

**4. Major — Step 3, `_line(t, now)` and the conventions section**
- What: The formatter re-implements the overdue rule in the CLI "so display does not depend on a service method". That is the layer crossing the project forbids, and it creates two copies of the rule, which already disagree (finding 1).
- Evidence:
  - `docs/architecture.md:36-38`: the CLI "holds no ticket rules".
  - `docs/guidelines.md:51-53`: "A ticket rule in the CLI … is a layer crossing".
  - The plan's conventions section claims "Step 3 only picks a label", which contradicts its own step 3. Calling `t.is_overdue(now)` would satisfy both.

**5. Major — Step 6: "These edits need no sign-off, because `AGENTS.md:93` limits the confirmation rule to product specs"**
- What: The cited line says the opposite. Edits to `AGENTS.md` and `docs/architecture.md` need user confirmation too.
- Evidence:
  - `AGENTS.md:93`: "Doc changes need user confirmation. Do not silently rewrite specs or architecture."
  - `docs/README.md:39`: "Never silently update a spec or an architecture doc."
  - `docs/guidelines.md:78`: "Confirm every doc change with the user."
  - `docs/guidelines.md:55`: architecture updates happen "with user confirmation".

**6. Major — Test plan tie-break case and assumption A6**
- What: The arithmetic is wrong, so the tie test never produces a tie and fails as written. P1 is 4h and P2 is 24h, so equal due times need a 20-hour gap, not 12.
- Evidence (`ticketdesk/sla.py:3`):
  - "Create a P2, move the clock 12 hours, create a P1": P2 is due at a+24h and P1 at a+16h. Due order is [P1 #2, P2 #1], the reverse of the expected ID order.
  - A6, "P1 created 10 hours ago and a P2 created 22 hours ago are both due 6 hours ago": P1 is −10+4 = −6h, but P2 is −22+24 = +2h, which is not overdue at all.
  - A6, "P1 at `a + 12h` equals P2 at `a`": a+16h ≠ a+24h.
  - The quoted prototype output `(1, -6.0), (2, -6.0)` only fits a P2 created 30 hours ago.
  - The fake clock adds 1s per call (`tests/test_tickets.py:12-14`), so the gap must be set to 20h minus 1s.

**7. Major — "Assumptions validated", all `scratch/exp*` evidence**
- What: The experiments behind A2–A8 and the SLA risk are not in the repository, so none of that evidence can be reproduced. One of them (A6) reports numbers that cannot be right.
- Evidence: `ls scratch` gives "No such file or directory", and `git status --ignored` shows only `plan.md`. I reproduced A8 independently: `overdue` exits 2 with the quoted "invalid choice" message.

**8. Minor — Step 6, incomplete doc list**
- What: Several places that state "the CLI has no tests" or enumerate tests and commands are not listed, and would go stale.
- Evidence:
  - `docs/guidelines.md:10-11`: "The CLI has no tests today".
  - `docs/architecture.md:94-96`: the tests tree has no `test_cli.py`.
  - `AGENTS.md:47`: "unittest suites for the service and the store".
  - `AGENTS.md:115`: "Tests for the service and the store".
  - `AGENTS.md:82` and `docs/product-specs/README.md:80`: `tickets.md` summaries without overdue.

**9. Minor — Step 7, commit split**
- What: The first commit lands docs that say the CLI has tests, a new test count and an `overdue` example before the code exists. That commit is false on its own.
- Evidence: Step 6's edits to `AGENTS.md:102`, `AGENTS.md:116` and `architecture.md:103` are placed in the first commit; `docs/guidelines.md:85` asks for one logical change per commit.

**10. Minor — Step 6, `AGENTS.md:102` "the new total"**
- What: The new test count is not computed. From the test plan it would be 7 + 7 unit + 5 subprocess = 19, if each bullet is one case.
- Evidence: `python3 -m unittest discover -s tests` gives "Ran 7 tests … OK" today.

**11. Minor — Risks, "Each command still replays the whole log once"**
- What: This is false for the write commands, though it is harmless to the design.
- Evidence: `ticketdesk/tickets.py:59-61` (`create` replays twice); `tickets.py:64` and `:70` (`assign`), `:73` and `:79` (`close`).

**12. Minor — E2e fixture, third `printf` line**
- What: The hand-written `assigned` event does not have alphabetically sorted keys, so the fixture is not a valid log line per spec. Replay does not care.
- Evidence: `docs/product-specs/event-log.md:38` (LOG-005) requires sorted keys; the fixture has `"at", "id", "kind", "assignee"`.

**13. Minor — TKT-014 text, "The current time comes from the store's clock"**
- What: This names an implementation detail in a spec that must be behavioural, and a tester cannot observe it from outside.
- Evidence: `docs/product-specs/README.md:41`: "decoupled from implementation. It describes what, not how."

**14. Minor — Step 2, `overdue(now=None)` and the `architecture.md:68-69` edit**
- What: The service gains a caller-supplied time and a public `now()` that reaches into the store. The plan justifies this only against INV-005 (event timestamps), not against the architecture's broader wording.
- Evidence: `docs/architecture.md:68-69`: "Timestamps and due times are floats from the store's clock, never from the caller."

Checked and correct:
- All other file and line citations.
- The six-edit count in the headline.
- `OVERDUE` at 7 characters padded to 8.
- The e2e due times (1700014400 and 1700159200) and their order.
- The 5-line `wc -l`.
- A1, A7 and A8.
- The boundary recipe "set `now` one second before the target".

PARAPHRASE

**What the document proposes.** Overdue is computed when reading, never stored: a ticket that is not closed and whose due time is strictly before "now" is overdue, with "now" taken from the event store's clock. `list` keeps its order and line shape but prints `OVERDUE` in the state column for such tickets. A new `overdue` subcommand prints the same line format for overdue tickets only, sorted by due time and then ID. Six spec edits are gated on user sign-off before any code. Then come service methods, CLI wiring, unit tests and the first subprocess CLI tests, doc updates, and two commits.

**How the system works today, per the document alone.** A CLI in `cli.py` has four subcommands (create, assign, close, list) and calls a service in `tickets.py`. The service rebuilds every ticket by replaying an append-only JSON-lines log held by a store with an injectable clock. Each `created` event yields a due time from the current SLA table in `sla.py`, so table edits apply retroactively. `list` prints `#id [priority] state title` in ID order with the state padded to 8 characters. A missing log acts as empty, and a corrupt log or unknown priority escapes as a traceback with exit 1. The service has tests with a fake clock that ticks one second per call; the CLI has none.

**Parts I cannot paraphrase.**
- **Exit code of `overdue` with no results:** the document says 1 in CLI-010 and 0 in the test plan.
- **Where the overdue rule lives:** the conventions section says the service only, step 3 says it is written out again in the CLI.
- **The store's clock attribute:** the document calls it both `_clock` and `clock`.