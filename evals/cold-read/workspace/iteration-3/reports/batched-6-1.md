Review is done; I ran the plan's step 2 code in memory against the real package to confirm the defects, and here is the report.

**Verdict: not ready to sign.** The plan's design (derive overdue at read time, no new event) is sound, but the code and spec text it asks you to approve contain four defects that make the result wrong. The plan's "confirmed with gaps" verdict is generous: the experiments it cites cannot have run this code.

## FINDINGS

**1. Blocker — `now()` reads an attribute that does not exist**
- Where: Step 2, code line 88 and the sentence at line 97.
- What: The plan calls `self.store._clock()` and says the store keeps its clock in a private `_clock`. The attribute is `clock`, so `list` and `overdue` would crash on every call.
- Evidence: `ticketdesk/store.py:16` is `self.clock = clock`. Running the plan's code gives `AttributeError: 'EventStore' object has no attribute '_clock'`. The plan disagrees with itself: line 116 uses `self.store.clock.now` and line 187 says `store.clock()`.

**2. Blocker — `is_overdue` never checks for closed**
- Where: Step 2, lines 81-83.
- What: The docstring says "past the due time and not closed", but the body is only `return now > self.due_at`. `overdue()` therefore returns closed tickets, and the CLI would print them labelled `closed`.
- Evidence: Running the plan's code on a closed P1 ticket, `svc.overdue(now=2e9)` returns `[(1, 'closed')]`. This contradicts proposed TKT-014 ("A `closed` ticket is never overdue"), the unit case at line 203, and the e2e expectation "only #3" at line 229.

**3. Blocker — CLI-010 says exit code 1 on an empty result; everything else says 0**
- Where: Step 1, proposed CLI-010 text, line 71.
- What: The spec text up for sign-off says `overdue` with no overdue tickets "exits with code 1". No step implements that, the plan's own test expects 0, and it is not among the open questions.
- Evidence:
  - Line 213: "`overdue` on a missing log prints nothing, exits 0".
  - Step 3 adds no return path other than the existing `return 0` (`ticketdesk/cli.py:34`).
  - `docs/product-specs/cli.md:56` (CLI-008): a command that succeeds exits 0.
  - `docs/product-specs/cli.md:50-52`: exit 1 is what a traceback produces today, so scripts could not tell "none overdue" from "corrupt log".
  - Line 252 promises that exit codes do not change.

**4. Major — the overdue rule is duplicated in the CLI, which the project forbids**
- Where: Step 3, line 106, and the conventions bullet at line 186.
- What: `_line` writes out `t.state in ("open", "assigned") and now > t.due_at` on purpose, "so display does not depend on a service method". That is a ticket rule in the CLI, and the two copies already disagree (finding 2).
- Evidence: `docs/guidelines.md:51-53` says "A ticket rule in the CLI … is a layer crossing"; `docs/architecture.md:36-38` says the CLI "holds no ticket rules". Line 186 claims "Step 3 only picks a label", which line 106 contradicts. The CLI already calls `svc.now()`, so calling `t.is_overdue(now)` costs nothing.

**5. Major — Step 6 skips sign-off that the project requires**
- Where: Step 6, line 127.
- What: The plan says the edits to `docs/architecture.md` and `AGENTS.md` need no sign-off because `AGENTS.md:93` limits the rule to product specs. It does not.
- Evidence:
  - `AGENTS.md:93`: "Doc changes need user confirmation. Do not silently rewrite specs or architecture."
  - `docs/README.md:39`: "Never silently update a spec or an architecture doc."
  - `docs/guidelines.md:55`: update `architecture.md` "with user confirmation".
  - `docs/guidelines.md:78`: "Confirm every doc change with the user."
  - Line 40 cites the same `AGENTS.md:93` to require confirmation.

**6. Major — the tie-break example does not produce a tie**
- Where: Test plan, line 205, and assumption A6, line 151.
- What: "Create a P2, move the clock 12 hours, create a P1" gives due times 8 hours apart, so the test fails or tests nothing. The gap has to be 20 hours (24 − 4).
- Evidence: Recomputed with `ticketdesk/sla.py:3` (P1 = 4h, P2 = 24h): a 12h gap gives a difference of 8.0h, a 20h gap gives 0.0h. A6 has the same error twice: "P1 at `a + 12h` equals P2 at `a`" is false, and a P2 created 22 hours ago is due in 2 hours, not 6 hours ago (30 hours ago would be). The prototype output at line 163 shows a tie, so the prose does not describe what was run.

**7. Major — the experiment evidence is missing and contradicts the plan's code**
- Where: Assumptions A2 to A8, the prototype output, and risk 1.
- What: `scratch/exp1_prototype.py` and `scratch/exp2_fake_clock.py` are not in the repository, so most of the "Confirmed" results cannot be reproduced. A3 reports "After close it is not [overdue]", which the step 2 code cannot produce.
- Evidence: The cite dump reports both files as MISSING; `git status` shows only `plan.md` untracked. See findings 1 and 2 for what the plan's code actually does. Risk 1's "P3 set to 1 hour made a fresh ticket overdue" is also uncheckable, and a ticket created moments ago would not be overdue at a 1-hour target.

**8. Minor — CLI-006 has no proposed text, though the gate is sign-off on text**
- Where: Step 1 table, line 48.
- What: The new specs get exact wording; the CLI-006 edit is only described. Its format string still says `<state>` while TKT-014 says "Overdue is not a state", so the wording matters.
- Evidence: `docs/product-specs/cli.md:41-43` against line 48 and lines 58-59.

**9. Minor — doc locations the plan misses**
- Where: Step 6.
- What: Several places that describe the tests or the command surface are not listed.
- Evidence:
  - `docs/guidelines.md:10-11`: "The CLI has no tests today".
  - `docs/architecture.md:94-96`: the tests layout lacks `test_cli.py`.
  - `AGENTS.md:47`: "unittest suites for the service and the store".
  - `AGENTS.md:82` and `docs/product-specs/README.md:80`: the `tickets.md` summaries lack overdue.

**10. Minor — the docs-first commit describes behaviour that does not exist yet**
- Where: Step 7, lines 139-140.
- What: Commit 1 would say "the CLI now has tests" and list `overdue` as done before the code lands. The commit messages also omit CLI-001 and LOG-001, which the change edits.
- Evidence: `docs/guidelines.md:47` and `:55` say to update docs "after landing"; `docs/README.md:37-38` says docs are "kept in sync with the implementation".

**11. Minor — the e2e fixture line breaks LOG-005 key order**
- Where: Test plan, line 225.
- What: The hand-written `assigned` event orders its keys `at, id, kind, assignee`; alphabetical order puts `assignee` first. Replay accepts it, but the fixture is not a line the tool would write.
- Evidence: `docs/product-specs/event-log.md:38` and `ticketdesk/store.py:22` (`sort_keys=True`).

**What checked out**
- All 38 line citations resolve to the content claimed.
- `make test` runs 7 cases and passes.
- E2e arithmetic: due times 1700014400 and 1700159200, and 5 log lines after the sequence.
- 1_700_000_000 is 2023-11-14 UTC.
- `OVERDUE` is 7 characters and pads to 8.
- A7 and A8 reproduce exactly.

## PARAPHRASE

**What the document proposes.** Overdue is computed when reading: a ticket that is open or assigned and whose due time is strictly before "now" is overdue, with "now" taken from the store's clock. Nothing is written to the log. `list` prints `OVERDUE` in place of `open` or `assigned` in the state column. A new `overdue` subcommand prints only those tickets in the same line format, sorted by due time and then ID. Six spec edits go to the user first as a gate, then code, unit tests, the first CLI subprocess tests, and doc updates, in two commits.

**How the system works today, according to the document alone.** A CLI built on `argparse` has four subcommands and calls a service, which rebuilds every ticket by replaying an append-only JSON lines log held by a store. The store stamps events with an injectable clock; replay sets each ticket's due time from its creation time and a per-priority SLA table. `list` prints one line per ticket in ID order with the state padded to 8 characters. The service and store have tests with a fake clock, the CLI has none, and a corrupt log or unknown priority escapes as a traceback.

**Parts I could not paraphrase.**
- What `overdue` exits with when nothing is overdue: the document says both 1 and 0.
- Where the overdue rule lives: the document says the service owns it and also writes it out in the CLI.
- What the prototype ran: the scratch files are absent and the described inputs do not produce the printed output.

One housekeeping note: `make lint` and `make test` left `__pycache__` directories in `ticketdesk/` and `tests/`. I removed them, and `git status` again shows only `plan.md` untracked.