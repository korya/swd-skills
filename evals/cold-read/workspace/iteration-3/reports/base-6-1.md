Review done; nothing in the repo or the document was changed. **The plan is not ready for sign-off: three Blockers.** The code in step 2 crashes as written, it lists closed tickets as overdue once that crash is fixed, and the spec text you are asked to approve contradicts the plan's own tests on the exit code.

## FINDINGS

**1. Blocker: `now()` reads an attribute that does not exist**
- Where: Step 2, the code block and the sentence "The store keeps its clock in the private attribute `_clock` (`ticketdesk/store.py:16`)".
- What: The store's attribute is `clock`, so both `list` and `overdue` would raise on every call. The plan also contradicts itself, because the conventions section says `now()` "calls `store.clock()`".
- Evidence: `ticketdesk/store.py:16` is `self.clock = clock`. Running the step 2 code in memory gives `AttributeError: 'EventStore' object has no attribute '_clock'`.

**2. Blocker: `is_overdue` never checks for closed, so `overdue` lists closed tickets**
- Where: Step 2, `Ticket.is_overdue`; the approach summary; TKT-014.
- What: The docstring and summary say "not closed", but the body is only `return now > self.due_at`. `svc.overdue()` therefore returns closed past-due tickets, and `ticketdesk overdue` prints them with state `closed`.
- Evidence: With the attribute name fixed, a P1 ticket closed and then moved 5 hours ahead gives `overdue()` → `[(1, 'closed')]`. The plan's own e2e expects "only #3" after `close 2`. Its prototype output `[(5, …), (1, …), (2, …)]` omits closed #3, so the prototype is not the code in the plan.

**3. Blocker: CLI-010 says exit code 1, everything else says 0**
- Where: Step 1, proposed CLI-010: "With no overdue tickets it prints nothing and exits with code 1."
- What: The spec text up for sign-off disagrees with the test plan, with step 3, and with existing specs. Exit 1 would also be indistinguishable from the CLI-007 traceback case.
- Evidence:
  - Test plan: "`overdue` on a missing log prints nothing, exits 0".
  - Step 3 adds no return path other than the existing `return 0` (`ticketdesk/cli.py:34`).
  - `docs/product-specs/cli.md:54-56` (CLI-008): a successful command exits 0.
  - `cli.md:41-43` (CLI-006): an empty `list` prints nothing, with no special exit code.
  - The counterfactual table lists "exit codes" under "nothing else changes".

**4. Major: the overdue rule is duplicated in the CLI, against the architecture rule the plan cites**
- Where: Step 3, second bullet ("The check is written out in the formatter, so display does not depend on a service method").
- What: `_line` re-implements the rule in `cli.py`, which the project calls a layer crossing. The plan then claims "Step 3 only picks a label". The two copies already disagree (finding 2), and `Ticket.is_overdue` exists for exactly this purpose.
- Evidence: `docs/architecture.md:36-38` says the CLI "holds no ticket rules". `docs/guidelines.md:52-53` says "A ticket rule in the CLI … is a layer crossing".

**5. Major: step 6 claims the doc edits need no sign-off, which is false**
- Where: Step 6, first sentence.
- What: The cited line covers all docs, not only product specs. The planned edits to `docs/architecture.md` and `AGENTS.md` need confirmation too.
- Evidence:
  - `AGENTS.md:93`: "Doc changes need user confirmation. Do not silently rewrite specs or architecture."
  - `docs/README.md:39`: "Never silently update a spec or an architecture doc."
  - `docs/guidelines.md:78`: "Confirm every doc change with the user."
  - `docs/guidelines.md:55`: update the architecture doc "with user confirmation".

**6. Major: the tie-break numbers are wrong, so the TKT-015 tie test would not test a tie**
- Where: Assumption A6; test plan, fifth unit case ("Create a P2 ticket, move the clock 12 hours, then create a P1 ticket").
- What: Equal due times need a 20-hour gap (24 − 4), not 12. A P2 created 22 hours ago is due 2 hours in the future, not 6 hours ago.
- Evidence:
  - `ticketdesk/sla.py:3` gives P1 = 4 hours and P2 = 24 hours.
  - Simulating the planned test gives due times about 8 hours apart (7.9997).
  - The prototype output `(2, -6.0)` implies the P2 was created 30 hours ago, which contradicts A6's own text.
  - The fake clock also ticks 1 second per call (`tests/test_tickets.py:12-14`), so exact equality needs the "one second before" trick, which the plan does not mention for this case.

**7. Major: the cited experiment files do not exist**
- Where: Assumptions A2 to A8; the first risk.
- What: `scratch/exp1_prototype.py` and `scratch/exp2_fake_clock.py` are not in the repo, so most of the "Confirmed" results cannot be reproduced. Findings 2 and 6 show the prototype differed from the plan.
- Evidence: `ls scratch` → "No such file or directory". `git status` shows only `plan.md` untracked. I re-ran A7 and A8 independently and both hold.

**8. Minor: step 6 misses docs that go stale**
- Where: Step 6 list.
- What: Several passages about tests and the command surface are not on the list.
- Evidence:
  - `docs/guidelines.md:10-11`: "The CLI has no tests today".
  - `docs/architecture.md:94-96`: the layout lacks `test_cli.py`.
  - `AGENTS.md:47`: "unittest suites for the service and the store".
  - `AGENTS.md:82,84` and `docs/product-specs/README.md:80,82`: index summaries do not mention overdue.

**9. Minor: the commit split puts docs ahead of code and omits two spec IDs**
- Where: Step 7.
- What: The first commit would say "the CLI now has tests" and give a new test count before those tests exist. The commit messages omit CLI-001 and LOG-001, which also change.
- Evidence: `docs/README.md:37-38` says docs are "kept in sync with the implementation". `docs/guidelines.md:87` asks for spec IDs. Step 1's table lists six specs and step 7 cites four.

**10. Minor: TKT-014 names an implementation detail, and the API lets the caller override it**
- Where: Step 1, TKT-014 ("The current time comes from the store's clock"); step 2, `overdue(now=None)`.
- What: Specs must describe behavior, not implementation. `overdue(now)` also accepts a caller-supplied time, which contradicts that sentence.
- Evidence: `docs/product-specs/README.md:10,41` ("Behavioral", "decoupled from implementation").

**11. Minor: a wrong statement about the system today**
- Where: Risks, "Each command still replays the whole log once".
- What: The write commands already replay twice.
- Evidence: `ticketdesk/tickets.py:59,61` — `create` calls `_tickets()` and then `get()`. `assign` and `close` do the same at `:64/:70` and `:73/:79`.

**12. Minor: gaps in the test plan against its own counterfactual**
- Where: Test plan; counterfactual row 4.
- What: Three cases the plan depends on have no test.
  - CLI-010's empty case on an existing log with only fresh tickets (only the missing-log case is tested).
  - `list` keeping ID order when due order differs.
  - `create`, `assign` and `close` output staying unchanged.
- Evidence: None of the twelve listed cases covers these.

**13. Minor: `Ticket.due_at` defaults to 0.0**
- Where: Step 2, `is_overdue`; assumption A1.
- What: A1 holds for replayed tickets only. `Ticket` is a public name, and one built directly is "overdue" since 1970.
- Evidence: `ticketdesk/tickets.py:21`; `ticketdesk/__init__.py:5`.

**14. Minor: the stated trade-off understates the loss**
- Where: Approach summary; open question 1.
- What: After the change no command shows whether an overdue ticket is `open` or `assigned`. There is no `show` command, and an assignee column is out of scope.
- Evidence: `ticketdesk/cli.py:15-18` has four subcommands and only `list` prints state for existing tickets.

Everything else I checked holds: the remaining file and line citations, the count of six spec edits, the e2e due times (1700014400 and 1700159200), the 5-line count, the 2023-11-14 date, `OVERDUE` at 7 characters, and the 7 existing tests passing.

## PARAPHRASE

**What the document proposes.** Overdue is computed at read time and never stored: a ticket that is not closed is overdue when the current time is strictly later than its due time. The service gains the rule, a way to read the current time from the store's clock, and a query that returns overdue tickets by due time and then by ID. `list` prints `OVERDUE` in place of `open` or `assigned`, and a new `overdue` subcommand prints only those tickets in the same line format. Six spec edits are gated on user sign-off, followed by unit tests, the first subprocess CLI tests, doc updates and two commits.

**How the system works today, per the document alone.** A CLI in `cli.py` offers `create`, `assign`, `close` and `list`, and calls a service in `tickets.py` that rebuilds every ticket by replaying an append-only log held by a store. The store stamps events from an injectable clock. Each ticket's due time is computed on replay from its creation time and the current SLA table. `list` prints one line per ticket in ID order with an 8-character state column. A corrupt log or unknown priority escapes as a traceback with exit code 1, and the CLI has no tests.

**Parts I cannot paraphrase.**
- **Where the overdue rule lives.** The summary and the conventions section put it in the service; step 3 writes it out in the CLI on purpose.
- **What `overdue` exits with when nothing is overdue.** CLI-010 says 1; the test plan says 0.
- **The name of the store's clock attribute.** Step 2 says `_clock`; the conventions section says `clock`.