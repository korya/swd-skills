## FINDINGS

I checked the plan against the code and docs, and ran its Step 2 logic in a throwaway copy outside the repo. The existing 7 tests pass. **Don't sign this off yet:** as written, both `list` and `overdue` crash, and once that is fixed, `overdue` lists closed tickets.

**1. `is_overdue` never checks for closed tickets**
- Severity: Blocker
- Where: Step 2, line 83. It contradicts line 13, TKT-014 (lines 57-58) and the test at line 203.
- What: The method body is only `return now > self.due_at`. `ticketdesk overdue` would therefore list every closed ticket past its due time, although the request says only overdue tickets.
- Evidence: Line 13 says "true when the ticket is not closed and `now` is later". In my run, with the clock name fixed, `overdue()` returned `[(2, 'open'), (1, 'closed')]`.

**2. `now()` reads an attribute that does not exist**
- Severity: Blocker
- Where: Step 2, lines 88 and 97. It contradicts line 187.
- What: The plan says the store keeps its clock in the private attribute `_clock`. The attribute is the public `clock`. Step 3 calls `svc.now()` in both commands, so `list` and `overdue` would both crash, even on an empty log.
- Evidence: `ticketdesk/store.py:16` is `self.clock = clock`. Calling `_clock()` gives `AttributeError: 'EventStore' object has no attribute '_clock'`. Line 187 says `store.clock()`, and line 116 uses `self.store.clock.now`.

**3. The exit code for an empty `overdue` result contradicts itself and the specs**
- Severity: Blocker
- Where: Step 1, CLI-010 (lines 70-71), against the test plan, line 213
- What: The proposed spec says an empty result exits with code 1. The test expects 0, and Step 3 adds no code that returns 1. The user would be signing off on spec text that the implementation and tests violate.
- Evidence: CLI-008 (`docs/product-specs/cli.md:56`) says a successful command exits 0. CLI-006 (`cli.md:42-43`) says an empty `list` just prints nothing, and it exits 0 when run. Exit 1 is also what a corrupt-log traceback returns today (`cli.md:50-52`). The choice is not raised in the open questions, and line 252 promises exit codes do not change.

**4. The overdue rule is duplicated in the CLI**
- Severity: Major
- Where: Step 3, lines 106 and 110
- What: `_line` rewrites the state and due-time check instead of calling `t.is_overdue(now)`, "so display does not depend on a service method". This puts a ticket rule in the CLI, and the two copies can drift. They already disagree: with finding 1, `overdue` would print lines labelled `closed`.
- Evidence: `docs/architecture.md:36-38` says the CLI "holds no ticket rules". `docs/guidelines.md:51-53` calls a ticket rule in the CLI a layer crossing. Line 186 of the plan claims "Step 3 only picks a label".

**5. Step 6 wrongly says its doc edits need no sign-off**
- Severity: Major
- Where: Step 6, line 127. The same narrowing appears in line 40.
- What: The plan says the confirmation rule covers only product specs. It covers all docs, and architecture is named explicitly. The plan would edit `docs/architecture.md` and `AGENTS.md` without asking.
- Evidence:
  - `AGENTS.md:93`: "Doc changes need user confirmation. Do not silently rewrite specs or architecture."
  - `docs/README.md:39`: "Never silently update a spec or an architecture doc."
  - `docs/guidelines.md:78`: "Confirm every doc change with the user." `guidelines.md:55` repeats this for architecture.

**6. The equal-due-time example is wrong, so the tie-break test fails**
- Severity: Major
- Where: A6 (line 151) and the test plan (line 205)
- What: A P1 created 12 hours after a P2 is not due at the same time. The offset must be 20 hours (24 − 4). The planned test would get the P1 (ID 2) first and fail its ID-order assertion. A6's other example is also wrong: a P2 created 22 hours ago is due in 2 hours, not 6 hours ago. It would have to be created 30 hours ago.
- Evidence: `ticketdesk/sla.py:3` has P1 at 4 and P2 at 24. With a 12-hour gap, my run showed the due times 8 hours apart. The need for a tie-break still stands.

**7. The cited experiments are not available, and one result does not match the plan's code**
- Severity: Minor
- Where: "Assumptions validated" (lines 142-163), line 21 and line 237
- What: `scratch/exp1_prototype.py` and `scratch/exp2_fake_clock.py` are not in the repo or its git history, so results marked "Confirmed" cannot be checked. A3 reports that a closed ticket is not overdue, which the Step 2 code cannot produce. The prototype therefore tested different code from what is proposed.
- Evidence: `ls scratch` reports no such directory, `git log --all -- scratch` is empty, and `git status` shows only `plan.md`. Compare line 148 with line 83.

**8. The e2e sequence cannot detect wrong ordering**
- Severity: Minor
- Where: Lines 222-227
- What: #2 is due before #3, so due order and ID order are the same. An implementation that sorts by ID would pass. The unit test at line 204 does cover this, but the e2e check does not. The subprocess test at line 212 does not require a fixture where the orders differ either.
- Evidence: The due times recompute correctly as 1700014400 and 1700159200, both in ID order. Line 251 names "output follows ID order when due order differs" as the failure to catch.

**9. Step 6 misses other docs that become stale**
- Severity: Minor
- Where: Step 6, lines 129-134
- What: Several statements about CLI tests and the test layout are not in the update list.
- Evidence: `docs/guidelines.md:10-11` ("The CLI has no tests today"), `docs/architecture.md:94-96` (test file listing), `AGENTS.md:47` ("unittest suites for the service and the store") and `AGENTS.md:115` ("Tests for the service and the store").

**10. The first commit would describe things that do not exist yet**
- Severity: Minor
- Where: Step 7, line 139
- What: The first commit holds all the doc text, including "the CLI now has tests", the new test count and the "Done" line. The code and tests only arrive in the second commit, so the first is false on its own.
- Evidence: Lines 131-134 against line 139. `docs/guidelines.md:55` says to update the architecture doc "after landing".

**11. The replay cost claim is wrong**
- Severity: Minor
- Where: Risks, line 241
- What: "Each command still replays the whole log once and reads the clock once more" is true only of replay in `list` and `overdue`. The write commands replay twice, and they gain no extra clock read, as line 77 itself says.
- Evidence: I counted 2 replays each for `create`, `assign` and `close`, and 1 for `list`. See `ticketdesk/tickets.py:59-61`, `64-70` and `73-79`.

**12. TKT-014 puts an implementation detail in a product spec**
- Severity: Minor
- Where: Step 1, lines 59-60
- What: "The current time comes from the store's clock" describes how, not what. A tester cannot observe it from outside.
- Evidence: `docs/product-specs/README.md:10` and `:41` require specs to be decoupled from implementation. INV-005 does mention the store's clock, but it is an invariant, and those follow different rules (`README.md:46-53`).

**13. The replacement text for CLI-006 is not written out**
- Severity: Minor
- Where: Step 1, line 48
- What: The step says "the proposed text follows", but CLI-006 gets only a description. This is the one existing output format that changes, and the plan's headline calls it a blocking decision, so the user cannot approve exact wording.
- Evidence: Line 48 against the full text given for TKT-014, TKT-015 and CLI-010 (lines 54-72).

**14. A hand-written e2e event breaks the log format**
- Severity: Minor
- Where: Line 225
- What: The `assigned` event puts `assignee` last. The spec requires alphabetical keys, so it should come first. Replay still works, but the fixture is not a valid sample of the format.
- Evidence: LOG-005 (`docs/product-specs/event-log.md:38`). `json.dumps(..., sort_keys=True)` puts `assignee` before `at`.

**15. Two changed specs are missing from the citation list**
- Severity: Minor
- Where: Lines 140 and 190
- What: Step 1 also changes CLI-001 and LOG-001, but the commit messages cite only TKT-014, TKT-015, CLI-006 and CLI-010.
- Evidence: Lines 47 and 50, against the citation rule in `AGENTS.md:96`.

## PARAPHRASE

**What the document proposes.** Overdue would be worked out each time a command runs, by comparing the ticket's due time with the current time, and nothing would be saved to the log. `list` would show `OVERDUE` in place of `open` or `assigned` for late tickets. A new `overdue` command would print the same style of line for late tickets only, earliest due first and ties by ID. Six spec edits need the user's approval first, followed by service code, CLI code, unit tests, the first CLI tests and doc updates.

**How the existing system works, from the document alone.** ticketdesk is a command-line tool with `create`, `assign`, `close` and `list`. Changes are appended to a log file, and tickets are rebuilt by replaying it. Each ticket's due time is computed during replay from its creation time and a table of hours per priority, so editing the table changes old tickets too. The store has a replaceable clock that stamps events, the service holds the ticket rules, and the CLI handles formatting. A missing log counts as empty, while a corrupt one ends in a traceback.

**Parts I could not paraphrase, because the document disagrees with itself:**
- **Whether closed tickets can be overdue in the service:** the prose says no, but the code says yes.
- **What an empty `overdue` returns:** the spec text says 1, but the test says 0.
- **Where the overdue rule lives:** lines 12 and 186 say the service, but line 106 also writes it into the CLI.
- **What the clock attribute is called:** lines 88 and 97 say `_clock`, but line 187 says `clock`.