Review is done: the plan is not ready to sign off. It has three Blockers, and two of them are in the code it tells the implementer to write. I changed nothing in the repo; the existing 7 tests pass.

## FINDINGS

**1. Blocker — Step 2, `Ticket.is_overdue`**
- **What:** The method body is `return now > self.due_at`, with no closed check, so `overdue()` returns closed tickets that are past due. The docstring, the Approach summary and TKT-014 all say a closed ticket is never overdue.
- **Evidence:** `plan.md:81-83` against `plan.md:13` and `plan.md:58`. Applying the plan's code in memory to a closed, past-due P1 gives `[(1, 'closed')]`. `ticketdesk overdue` would then print that ticket with the label `closed`, because the CLI formatter runs its own check.

**2. Blocker — Step 2, `TicketService.now()`**
- **What:** `now()` calls `self.store._clock()`, and the plan says the store keeps its clock in the private attribute `_clock`. The attribute is `clock`, so `list` and `overdue` would both crash.
- **Evidence:** `ticketdesk/store.py:16` is `self.clock = clock`. Calling `store._clock()` gives `AttributeError: 'EventStore' object has no attribute '_clock'`. The plan also contradicts itself: `plan.md:187` says `now()` calls `store.clock()`, and step 4 sets `self.store.clock.now`.

**3. Blocker — Step 1, proposed CLI-010 text**
- **What:** The spec text up for sign-off says that with no overdue tickets the command "prints nothing and exits with code 1". Nothing else in the plan implements or tests that, and it conflicts with the existing specs.
- **Evidence:**
  - `plan.md:71` against `plan.md:213`, where the test expects `overdue` on a missing log to exit 0 and cites CLI-010.
  - Step 3 adds no non-zero return, and `main()` ends in `return 0` at `ticketdesk/cli.py:34`.
  - CLI-008 at `docs/product-specs/cli.md:54-56` says a successful command exits 0.
  - CLI-006 prints nothing for an empty list and does not error.
  - `plan.md:252` claims exit codes do not change.

**4. Major — Step 3, `_line(t, now)` formatter**
- **What:** The formatter writes out the overdue rule in the CLI "so display does not depend on a service method". That is a ticket rule in the CLI, which the project names as a layer crossing. It also creates a second copy of the rule that already disagrees with the service copy (finding 1).
- **Evidence:** `plan.md:106` against `docs/architecture.md:36-38` ("It holds no ticket rules") and `docs/guidelines.md:51-53`. The plan's own conventions section at `plan.md:186` claims "Step 3 only picks a label". Calling `t.is_overdue(now)` from the formatter would satisfy both.

**5. Major — Step 6, "These edits need no sign-off"**
- **What:** The plan says `AGENTS.md:93` limits the confirmation rule to product specs. It does not, so the gate in step 1 and the "six spec edits" headline both understate what the user must approve.
- **Evidence:**
  - `AGENTS.md:93`: "Doc changes need user confirmation. Do not silently rewrite specs or architecture."
  - `docs/README.md:39`: "Never silently update a spec or an architecture doc."
  - `docs/guidelines.md:55`: update `architecture.md` "with user confirmation".
  - `docs/guidelines.md:78`: "Confirm every doc change with the user."
  - Step 6 edits `docs/architecture.md:12` and `:68-69`.

**6. Major — Test plan tie-break case and assumption A6**
- **What:** The arithmetic for equal due times is wrong. The gap between the P2 and P1 creation times must be 20 hours (24 − 4), not 12. As written, the test produces no tie, and the P1 ticket (ID 2) sorts first, so an "ID order" assertion fails against a correct implementation.
- **Evidence:**
  - `plan.md:205`: P2 at `a` is due `a+24h`; P1 at `a+12h` is due `a+16h`.
  - `plan.md:151`: a P2 created 22 hours ago is due 2 hours in the future, not 6 hours ago. It would not be overdue at all, which contradicts the prototype output at `plan.md:159` and `:163`. That output needs the P2 created 30 hours ago.

**7. Minor — Assumptions A2 to A8 and first risk, cited experiments**
- **What:** `scratch/exp1_prototype.py` and `scratch/exp2_fake_clock.py` do not exist in the repository, so seven "Confirmed" rows and the prototype output cannot be reproduced. Given finding 6, the prototype's stated inputs are doubtful.
- **Evidence:** The cite dump reports both as `MISSING`; `git status` shows only `plan.md` untracked. I could confirm A1, A7 and A8 independently from the code and by running the CLI.

**8. Minor — E2e sequence and subprocess `overdue` case**
- **What:** The e2e fixture cannot tell due order from ID order. #2 is due before #3, so both orderings print the same thing. The plan's own failure evidence, "the output follows ID order when due order differs", is never exercised end to end.
- **Evidence:** `plan.md:223-227`: the due times 1700014400 (#2) and 1700159200 (#3) are computed correctly, but they are in the same order as the IDs. `plan.md:212` does not specify the fixture's order either.

**9. Minor — Step 7, commit split and cited IDs**
- **What:** Committing spec and doc text first leaves a commit whose docs describe behaviour, CLI tests and a test count that do not exist yet. The rule the plan cites asks for one logical change per commit and only separates unrelated cleanup. The commit messages also omit CLI-001 and LOG-001, which the plan changes.
- **Evidence:** `plan.md:139-140` against `docs/guidelines.md:85-87` and `docs/README.md:37-38` ("kept in sync with the implementation").

**10. Minor — Step 6, incomplete doc sweep**
- **What:** Other passages that go stale are not listed.
- **Evidence:**
  - `docs/guidelines.md:10-11`: "The CLI has no tests today."
  - `docs/architecture.md:94-96`: the `tests/` layout lacks `test_cli.py`.
  - `AGENTS.md:55` and `AGENTS.md:115`: tests "for the service and the store".
  - `docs/product-specs/README.md:80-82` and the `AGENTS.md` "Documents at a glance" rows: the summaries do not mention overdue.

**11. Minor — Risks, "Cost stays the same"**
- **What:** "Each command still replays the whole log once and reads the clock once more" is wrong on both counts. The write commands already replay twice, and only `list` and `overdue` gain a clock read; the plan says the latter itself in step 2.
- **Evidence:** `ticketdesk/tickets.py:59-61` (`create` calls `_tickets()` and then `get()`), `:64-70` and `:73-79` (`assign` and `close` call `get()` twice); `plan.md:77` against `plan.md:241`.

**12. Minor — Step 2 and the architecture time assumption**
- **What:** `overdue(now=None)` accepts a time from the caller, while the architecture says time is "never from the caller". The plan addresses INV-005 but not this sentence, and its step 6 edit to that line needs the sign-off from finding 5.
- **Evidence:** `plan.md:90-99` against `docs/architecture.md:68-69`.

**Checked and correct:**
- The test count is 7.
- There is one commit and one branch.
- 1 700 000 000 is 2023-11-14 UTC.
- `OVERDUE` is 7 characters and pads to `'OVERDUE '`.
- Both e2e due times and the 5-line `wc -l` are right.
- The A8 error message matches.
- `list` on a missing log exits 0 and creates no file.
- `svc.list()` has one caller.
- `Makefile:2-5` is as described.
- The six spec edits match the table.

## PARAPHRASE

**What the document proposes.** Overdue is computed at read time and never stored: a ticket that is not closed is overdue when the current time, read from the store's clock, is strictly later than its due time. The service gets the rule, a `now()` accessor and an `overdue()` query sorted by due time and then ID. The CLI gets an `overdue` subcommand and a shared line formatter that prints `OVERDUE` in place of `open` or `assigned`. Six spec edits are gated on user sign-off before any code, followed by service unit tests, the repo's first subprocess CLI tests, doc updates, and two commits.

**How the system works today, per the document alone.** A CLI built on `argparse` has four subcommands and calls a service, which rebuilds every ticket by replaying an append-only JSON lines log. Replay computes each due time from the creation time and the current SLA table. The store stamps events from an injectable clock, which the tests replace with a fake that advances one second per call. `list` prints one line per ticket in ID order with the state padded to 8 characters. The CLI has no tests, and a corrupt log or unknown priority escapes as a traceback.

**Parts I cannot paraphrase.**
- **Exit code of `overdue` with no results:** the document says 1 in the spec text and 0 in the tests.
- **Where the overdue rule lives:** the document says the service in the Approach and conventions sections, and the CLI formatter in step 3.
- **The store's clock attribute:** the document says `_clock` in step 2 and `clock` in step 4 and the conventions section.