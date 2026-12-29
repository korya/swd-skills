The plan is not ready to sign off: built as written, `overdue` crashes on its first clock read, and once that is fixed it lists closed tickets. I changed nothing; I ran the existing tests (7 pass) and a few read-only probes.

## FINDINGS

**1. Blocker — Step 2, `TicketService.now()`**
- What: `now()` calls `self.store._clock()`, but the store has no `_clock` attribute. Every `list` and `overdue` call would raise `AttributeError`.
- Evidence: `ticketdesk/store.py:16` is `self.clock = clock`. The plan claims "the private attribute `_clock` (`ticketdesk/store.py:16`)". The plan also contradicts itself: its conventions section says `now()` "calls `store.clock()`".

**2. Blocker — Step 2, `Ticket.is_overdue`**
- What: The code is `return now > self.due_at`, with no state check. `overdue()` filters on this alone, so closed past-due tickets appear in `ticketdesk overdue`, breaking "only overdue tickets" and the plan's own TKT-014.
- Evidence: The docstring on the same method says "past the due time and not closed". The approach summary says "true when the ticket is not closed". The plan's prototype log has `#3 closed, old P3 closed late`, which this code would return.

**3. Blocker — Step 1 CLI-010 text against the test plan and Step 3**
- What: The CLI-010 text for sign-off says that with no overdue tickets the command "prints nothing and exits with code 1". The test plan and the code path both give exit 0.
- Evidence: Test plan: "`overdue` on a missing log prints nothing, exits 0 … (CLI-010, LOG-006)". Step 3 adds a branch that falls through to `return 0` (`ticketdesk/cli.py:34`). The counterfactual table promises that exit codes do not change. Exit 1 is also what a traceback produces today (`docs/product-specs/cli.md:50-52`), so "nothing overdue" would look the same as a crash.

**4. Major — Step 3 `_line`, and the conventions section**
- What: The overdue rule is written a second time in the CLI ("The check is written out in the formatter, so display does not depend on a service method"). That is a ticket rule in the CLI, which the project forbids, and the plan claims the opposite about itself.
- Evidence: `docs/architecture.md:36-37`: "It holds no ticket rules." `docs/guidelines.md:52-53`: "A ticket rule in the CLI … is a layer crossing." The plan's conventions section says "Step 3 only picks a label". The two copies already disagree: `_line` checks the state and `is_overdue` does not (finding 2), so `overdue` would print lines labelled `closed`.

**5. Major — Step 6, "These edits need no sign-off"**
- What: The plan says `AGENTS.md:93` limits confirmation to product specs. It does not, so the plan would edit `AGENTS.md` and `docs/architecture.md` without the required sign-off.
- Evidence: `AGENTS.md:93`: "Doc changes need user confirmation. Do not silently rewrite specs or architecture." `docs/README.md:39`: "Never silently update a spec or an architecture doc." `docs/guidelines.md:78`: "Confirm every doc change with the user." `docs/guidelines.md:55` says the same for `architecture.md`.

**6. Major — Assumption A6 and the TKT-015 tie-break test**
- What: The arithmetic for equal due times is wrong, so the tie-break is never tested. The test as described would fail, or pass for the wrong reason if adjusted.
- Evidence: Recomputed with `due_at`:
  - A6 says a P1 created 10 hours ago and a P2 created 22 hours ago are "both due 6 hours ago". The P1 is due at −6h; the P2 is due at +2h, not yet overdue.
  - A6 says "P1 at `a + 12h` equals P2 at `a`". P1 is due at a+16h and P2 at a+24h. A tie needs a 20-hour gap.
  - The test plan repeats "move the clock 12 hours", and must also absorb the fake clock's +1 second per call (`tests/test_tickets.py:13`).
  - The prototype line `(1, -6.0), (2, -6.0)` cannot come from the inputs A6 describes.

**7. Major — "Assumptions validated", A2 to A8**
- What: The evidence cites `scratch/exp1_prototype.py` and `scratch/exp2_fake_clock.py`. Neither exists, so the "Confirmed" results cannot be reproduced, and A6 shows at least one is wrong.
- Evidence: `ls scratch` gives "No such file or directory"; `git status` shows only `plan.md` untracked. I reproduced A7 and A8 independently: `list` on a missing log exits 0 and creates no file, and `overdue` exits 2 with the quoted message. A3 cannot have run as described against this repo, given finding 1.

**8. Minor — Step 2 `overdue(now=None)` and Step 6 `architecture.md:68-69`**
- What: The service takes the current time from its caller, while the architecture doc says time comes "from the store's clock, never from the caller". The plan argues INV-005 covers events only, which is true of INV-005, but the architecture sentence is broader and the planned edit does not resolve it.
- Evidence: `docs/architecture.md:68-69` against the Step 2 signature `overdue(self, now=None)`.

**9. Minor — Step 1, TKT-014 text**
- What: "The current time comes from the store's clock" is an implementation detail inside a spec. The project requires specs to be behavioural and decoupled from implementation.
- Evidence: `docs/product-specs/README.md:10` and `:41`.

**10. Minor — Step 6, incomplete doc list**
- What: Several passages that the change makes stale are not listed.
- Evidence:
  - `docs/guidelines.md:10-11`: "The CLI has no tests today".
  - `docs/architecture.md:94-96`: the tests layout lacks `test_cli.py`.
  - `AGENTS.md:47`: "unittest suites for the service and the store".
  - `AGENTS.md:82` and `docs/product-specs/README.md:80`: the tickets summary lacks overdue.

**11. Minor — Step 7, two commits**
- What: The first commit lands specs and docs describing behaviour that does not exist until the second, including the new test count in `AGENTS.md:102`. The plan cites "one logical change per commit" for a split that makes the first commit false on its own.
- Evidence: `docs/guidelines.md:85`, and `docs/README.md:37-38`: docs are "kept in sync with the implementation".

**12. Minor — E2e sequence, hand-written `assigned` event**
- What: The fixture line's keys are not in alphabetical order, which the log format requires. Replay does not care, but the fixture is not a valid log line by spec.
- Evidence: `{"at": …, "id": 3, "kind": "assigned", "assignee": "dana"}` against `docs/product-specs/event-log.md:38`. The other numbers in the sequence check out: due times 1700014400 and 1700159200, and 5 log lines.

Everything else I checked holds: all other file and line citations, the six-spec count, the 7-test count, the 8-character padding, and the 2023-11-14 date.

## PARAPHRASE

**What the document proposes.** Compute "overdue" on every read by comparing each ticket's replayed due time with the current time from the store's clock; write nothing to the log. `list` swaps the state label for `OVERDUE` on open or assigned tickets strictly past due. A new `overdue` subcommand prints the same line format for overdue tickets only, sorted by due time, then by ID. Six spec edits go to the user for sign-off first; then come service code, CLI code, unit tests, the repo's first subprocess CLI tests, doc touch-ups, and two commits.

**How the system works today, per the document alone.** A CLI in `cli.py` has four subcommands and calls a service in `tickets.py`. The service rebuilds every ticket by replaying an append-only log through a store, and sets each due time from an SLA table in `sla.py` at replay. The store stamps events using an injectable clock, and a missing log reads as empty. `list` prints one line per ticket with an 8-character state column, and `svc.list()` has one caller. Service tests use a fake clock that advances one second per call; the CLI has no tests, and a corrupt log or an unknown priority escapes as a traceback.

**Parts I cannot paraphrase.**
- The store's clock attribute: the document says both `_clock` and `clock`.
- The exit code of `overdue` with nothing to show: the document says both 1 and 0.
- Where the overdue rule lives: the document says both "in the service only" and "written out in the formatter".