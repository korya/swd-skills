Do not sign this off yet: the plan's step 2 code is wrong in two places, and its new CLI-010 spec contradicts its own tests on the exit code.

I checked every citation, recomputed the numbers, and ran the step 2 code in memory against a temporary log. `make lint` and `make test` pass today (7 tests). They left `__pycache__` folders in the repo, which I removed; `git status` again shows only `plan.md`.

## FINDINGS

**1. Blocker — `is_overdue` ignores closed tickets**
- Where: Step 2, code block, `Ticket.is_overdue`.
- What: The body is `return now > self.due_at` with no state check, though its docstring, the approach summary and TKT-014 all say "not closed". `ticketdesk overdue` would list closed tickets that are past due, printed with state `closed`.
- Evidence: Running the step 2 code, a P1 ticket closed after its due time gives `overdue() after close: [(1, 'closed')]`. The e2e line "`overdue   # only #3`" after `close 2` would also show #2.

**2. Blocker — `now()` reads an attribute that does not exist**
- Where: Step 2, `return self.store._clock()` and the sentence "The store keeps its clock in the private attribute `_clock` (`ticketdesk/store.py:16`)".
- What: The attribute is public and named `clock`. Every `list` and `overdue` call would crash.
- Evidence: `ticketdesk/store.py:16` is `self.clock = clock`. Running the plan's `now()` gives `'EventStore' object has no attribute '_clock'`. The plan contradicts itself: the conventions section says `now()` "calls `store.clock()`", and step 4 sets `self.store.clock.now`.

**3. Blocker — CLI-010 exit code contradicts the test plan, the code and CLI-008**
- Where: Step 1, CLI-010 text: "With no overdue tickets it prints nothing and exits with code 1."
- What: The step 3 code and the test plan both exit 0 for an empty result, so the spec offered for sign-off does not match what would be built. The choice is not listed as an open question.
- Evidence:
  - Test plan: "`overdue` on a missing log prints nothing, exits 0, and creates no file (CLI-010, LOG-006)".
  - Step 3 adds no return path other than the existing `return 0` (`ticketdesk/cli.py:34`).
  - `docs/product-specs/cli.md:56` (CLI-008) says a command that succeeds exits 0.
  - The risks section says a corrupt log also exits 1, so exit 1 would mean both "nothing overdue" and "crashed".
  - The counterfactual row claims "Nothing else changes: … exit codes".

**4. Major — the overdue rule is duplicated in the CLI, against the layer rule**
- Where: Step 3, second bullet ("The check is written out in the formatter, so display does not depend on a service method") and the sentence citing `docs/architecture.md:36-38`.
- What: `_line` re-implements the rule (`t.state in ("open", "assigned") and now > t.due_at`) instead of calling `Ticket.is_overdue`. The project forbids ticket rules in the CLI, and the cited lines say the opposite of what the plan uses them for.
- Evidence:
  - `docs/architecture.md:36-38`: "It holds no ticket rules. A rule enforced here would be invisible to any future interface".
  - `docs/guidelines.md:52-53`: "A ticket rule in the CLI … is a layer crossing".
  - `docs/guidelines.md:54` asks for this to be raised before implementing; it is not in the open questions.
  - The plan's own conventions section claims "Step 3 only picks a label".
  - The two copies already disagree (finding 1): `list` would show a late-closed ticket as `closed` while `overdue` lists it.

**5. Major — step 6 wrongly exempts architecture and AGENTS edits from sign-off**
- Where: Step 6, "These edits need no sign-off, because `AGENTS.md:93` limits the confirmation rule to product specs"; also the headline's "six spec edits".
- What: The cited rule covers all docs and names architecture explicitly. Three edits to `docs/architecture.md` and five to `AGENTS.md` would land unconfirmed.
- Evidence:
  - `AGENTS.md:93`: "Doc changes need user confirmation. Do not silently rewrite specs or architecture."
  - `docs/README.md:39`: "Never silently update a spec or an architecture doc."
  - `docs/guidelines.md:55`: update `architecture.md` "with user confirmation".
  - `docs/guidelines.md:78`: "Confirm every doc change with the user."

**6. Major — the tie-break test does not produce a tie**
- Where: Test plan, "Create a P2 ticket, move the clock 12 hours, then create a P1 ticket (TKT-015)"; assumption A6.
- What: P2 is due at +24 h and P1 created 12 h later is due at +16 h, so the due times differ and the P1 ticket sorts first. The offset must be 20 hours (24 − 4). A6's example is also wrong.
- Evidence:
  - Recomputed with the fake clock: P2 due `1700086401.0`, P1 due `1700057601.0`, order `[2, 1]`, not the ID order the test expects.
  - A6 says a P2 created 22 hours ago is "due 6 hours ago"; −22 + 24 = +2, two hours in the future.
  - The prototype output `(2, -6.0)` needs a P2 created 30 hours ago, so A6 does not describe the run it cites.

**7. Major — the experiment scripts are not in the repository**
- Where: Assumptions table A2 to A8, the prototype output block, and the first risk.
- What: `scratch/exp1_prototype.py` and `scratch/exp2_fake_clock.py` do not exist, so seven "Confirmed" results cannot be reproduced. Given findings 1, 2 and 6, the prototype cannot have run the code in step 2.
- Evidence: `ls scratch` gives "No such file or directory", and `git ls-files` lists nothing under `scratch/`. I reproduced A7 and A8 by hand; both hold. A3, A4, A5, the prototype output and the SLA experiment remain unverified.

**8. Minor — exact text is missing for three of the six spec edits**
- Where: Step 1 table, rows CLI-001, CLI-006, LOG-001; open question 9 ("approve the spec text … as drafted").
- What: Only the new specs have drafted text. CLI-006, which the headline calls the key format change, has a one-line description, so there is nothing exact to approve.
- Evidence: Compare the CLI-006 table row with `docs/product-specs/cli.md:41-43`.

**9. Minor — step 6 misses docs that go stale**
- Where: Step 6 list.
- What: Several passages that describe tests or the command surface are not listed.
- Evidence:
  - `docs/guidelines.md:10-11`: "The CLI has no tests today."
  - `docs/architecture.md:94-96`: the tests tree, which would lack `test_cli.py`.
  - `docs/architecture.md:18`: the service-to-store label "append(event) / replay()", which would lack the new clock read.
  - `AGENTS.md:47`: "unittest suites for the service and the store".
  - `AGENTS.md:115`: "Tests for the service and the store".
  - `AGENTS.md:82` and `docs/product-specs/README.md:80`: the `tickets.md` summaries, which would lack overdue.

**10. Minor — the commit split leaves docs ahead of the code**
- Where: Step 7.
- What: The first commit would describe an `overdue` command, CLI tests and a new test count that do not exist until the second. The commit messages also omit CLI-001 and LOG-001, which both change.
- Evidence: `docs/README.md:37-38` ("kept in sync with the implementation"); step 6 changes `AGENTS.md:102` in the docs commit; `docs/guidelines.md:87`.

**11. Minor — "replays the whole log once" is wrong for write commands**
- Where: Risks, "Cost stays the same. Each command still replays the whole log once".
- What: `create`, `assign` and `close` each replay at least twice today. The claim holds only for `list` and `overdue`.
- Evidence: `ticketdesk/tickets.py:59` and `:61` (`_tickets()` then `get()`), and `:64`/`:70`, `:73`/`:79`.

**12. Minor — one e2e fixture line breaks LOG-005 key order**
- Where: Test plan, e2e `printf`, third line.
- What: The keys run `at, id, kind, assignee`; LOG-005 requires alphabetical order, so `assignee` comes first. Replay still accepts it, but the fixture is not a line the store would write.
- Evidence: `docs/product-specs/event-log.md:38`; `ticketdesk/store.py:22` uses `sort_keys=True`.

**13. Minor — TKT-014 names an implementation detail**
- Where: Step 1, TKT-014, "The current time comes from the store's clock."
- What: The spec format asks for behavior, not mechanism. This may be acceptable, since INV-005 uses the same phrase.
- Evidence: `docs/product-specs/README.md:10` and `:41`.

Checked and correct:
- Every other file and line citation.
- The e2e due times (1700014400 and 1700159200) and the 5-line log count.
- The 2023-11-14 date for 1_700_000_000.
- `OVERDUE` at 7 characters, padded to 8.
- The test count of 7.
- One commit and one branch.
- No existing "overdue" code.
- The spec numbers TKT-014, TKT-015 and CLI-010 being the next free ones.

## PARAPHRASE

**What the document proposes.** Overdue is computed when tickets are read, by comparing each ticket's due time to the store's clock; nothing new is written to the log. `list` prints `OVERDUE` in place of `open` or `assigned` for such tickets. A new `overdue` subcommand prints only those tickets in the same line format, sorted by due time and then by ID. The work is gated on sign-off for six spec edits, followed by service code, CLI code, unit tests, the first subprocess CLI tests, doc updates and two commits.

**How the system works today, per the document alone.** A CLI in `cli.py` offers four subcommands (create, assign, close, list) and calls a service in `tickets.py`. The service rebuilds every ticket by replaying an append-only JSON-lines log held by a store, which stamps events from an injectable clock. Each ticket gets a due time on replay from an SLA table of hours per priority, so editing that table changes old tickets' due times. `list` prints one line per ticket with the state padded to 8 characters. The service has unit tests with a fake clock, the CLI has none, and corrupt logs or unknown priorities escape as tracebacks.

**Parts I could not paraphrase.**
- **Exit code of `overdue` with nothing to show:** the document says both 1 (CLI-010) and 0 (test plan).
- **Where the overdue rule lives:** the document says both "in the service" (step 2, conventions) and "written out in the formatter" (step 3).