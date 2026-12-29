## FINDINGS

**1. The service rule omits the closed check, so `overdue` lists closed tickets**
- Severity: Blocker
- Where: Step 2, `Ticket.is_overdue` (lines 81-83)
- What: The method returns only `now > self.due_at`, although its docstring says "past the due time and not closed". `overdue()` filters on nothing else, so every closed ticket past its due time is listed forever. It would print with state `closed`, because the Step 3 formatter does check state.
- Evidence:
  - It contradicts line 13 ("true when the ticket is not closed and…"), the proposed TKT-014 ("A `closed` ticket is never overdue"), the unit case at line 203, and the e2e comment "only #3" at line 229.
  - With this code, the last e2e `overdue` call would also print #2, which was just closed.

**2. `now()` reads an attribute that does not exist**
- Severity: Blocker
- Where: Step 2, lines 88 and 97
- What: The code calls `self.store._clock()`, and the text says the store keeps its clock in the private attribute `_clock`. The attribute is public and named `clock`. Both `list` and `overdue` would crash with `AttributeError`.
- Evidence:
  - `ticketdesk/store.py:16` is `self.clock = clock`.
  - The plan contradicts itself: line 187 says `store.clock()` and line 116 uses `self.store.clock.now`.

**3. The exit code for an empty `overdue` contradicts the plan's own tests and existing specs**
- Severity: Blocker
- Where: Step 1, CLI-010 text (lines 70-71)
- What: The proposed spec exits 1 when nothing is overdue. The test plan expects 0, and Step 3 describes no code that returns 1. The user would be signing off on spec text that the implementation and tests violate.
- Evidence:
  - Line 213: "`overdue` on a missing log prints nothing, exits 0".
  - `docs/product-specs/cli.md:56` (CLI-008): "A command that succeeds exits with code 0". An empty `list` also exits 0 (I ran it on a missing log).
  - Exit 1 is also what a corrupt-log traceback gives today (`cli.md:50-51`), so scripts could not tell "nothing overdue" from "log broken".
  - The choice is not raised in the open questions.

**4. The overdue rule is duplicated in the CLI, against the architecture**
- Severity: Major
- Where: Step 3, `_line` (line 106) and line 110
- What: The formatter re-implements the rule as `t.state in ("open", "assigned") and now > t.due_at`, deliberately, "so display does not depend on a service method". This puts a ticket rule in the CLI and creates two definitions, which already disagree (finding 1). It should call `t.is_overdue(now)`.
- Evidence:
  - `docs/architecture.md:36-38`: the CLI "holds no ticket rules". The plan cites these same lines as support.
  - `docs/guidelines.md:52-53`: "A ticket rule in the CLI… is a layer crossing."
  - Line 186 claims "Step 3 only picks a label", and line 12 says the service gets the rule.

**5. The equal-due-time test does not create equal due times**
- Severity: Major
- Where: Test plan line 205; assumption A6 (line 151)
- What: The offset between a P2 and a P1 with the same due time is 20 hours, not 12. The test as described never reaches the tie-break. It would also fail on order: the P1 is due 8 hours before the P2, so ID order would not result.
- Evidence:
  - `ticketdesk/sla.py:3` has P1 = 4 and P2 = 24. P2 at `a` is due `a+24h`. P1 at `a+12h` is due `a+16h`.
  - A6's example is also wrong. A P2 created 22 hours ago is due in 2 hours, not 6 hours ago. It would have to be created 30 hours ago.

**6. Step 6 wrongly exempts non-spec docs from user confirmation**
- Severity: Major
- Where: Step 6, line 127
- What: The plan says these edits need no sign-off because `AGENTS.md:93` limits the rule to product specs. That line says the opposite, so the plan would edit `architecture.md` and `AGENTS.md` without the required confirmation. These edits belong in the Step 1 gate.
- Evidence:
  - `AGENTS.md:93`: "**Doc changes need user confirmation.** Do not silently rewrite specs or architecture."
  - `docs/README.md:39`: "Never silently update a spec or an architecture doc."
  - `docs/guidelines.md:55` and `:78`: "Confirm every doc change with the user."

**7. The cited experiment evidence cannot be checked, and part of it conflicts with the code**
- Severity: Minor
- Where: Assumptions table and prototype output (lines 142-164); line 238 of the risks
- What: `scratch/exp1_prototype.py` and `scratch/exp2_fake_clock.py` are not in the repository, yet most "Confirmed" results rest on them. The output shows P2 #2 at -6.0 hours, which cannot come from A6's stated "created 22 hours ago".
- Evidence: `ls scratch` gives "No such file or directory", and `git status --ignored` shows only `plan.md`. By the SLA table, a P2 created 22 hours ago is at +2.0 hours.

**8. Step 6 misses docs that the change makes stale**
- Severity: Minor
- Where: Step 6, lines 129-134
- What: Several statements about test coverage are not on the edit list.
- Evidence:
  - `docs/guidelines.md:10-11`: "The CLI has no tests today."
  - `docs/architecture.md:94-96`: the layout lists only the two current test files.
  - `AGENTS.md:47`: "unittest suites for the service and the store".
  - `AGENTS.md:115`: "Tests for the service and the store". The plan edits line 114 of this bullet but not this part.

**9. The commit split makes the first commit's docs untrue**
- Severity: Minor
- Where: Step 7, line 139
- What: The first commit holds all spec and doc text, and the second holds code and tests. At the first commit, the docs claim an `overdue` command, CLI tests, and a new test count that do not exist yet.
- Evidence: Step 6 (lines 131-134) against `docs/README.md:37-38`, which says docs are "kept in sync with the implementation".

**10. The cost claim is wrong about today's system**
- Severity: Minor
- Where: Risks, line 241
- What: "Each command still replays the whole log once and reads the clock once more" is true only of `list` and `overdue`. The write commands replay twice, and they gain no clock read.
- Evidence:
  - `ticketdesk/tickets.py:59` and `:61`: `create` calls `_tickets()`, then `get()`. `assign` (lines 64, 70) and `close` (lines 73, 79) call `get()` twice.
  - Line 77 of the plan says the write commands read the clock no more often than today.

**11. The tie-break test would not detect a missing tie-break**
- Severity: Minor
- Where: Test plan line 205
- What: Even with the offset corrected to 20 hours, the tickets are created in ID order. Python's sort is stable, so sorting by `due_at` alone would also pass. A hand-written log with the higher ID first would exercise the rule.
- Evidence: `_tickets()` returns a dict in event order (`ticketdesk/tickets.py:31-37`), and the proposed `overdue()` sorts that dict's values.

**12. The commit citations omit two changed specs**
- Severity: Minor
- Where: Step 7, line 140; also line 190
- What: Step 1 also changes CLI-001 and LOG-001, but the list of IDs to cite in commits leaves them out.
- Evidence: Table rows at lines 47 and 50, against `AGENTS.md:96` ("Reference spec IDs in commit messages…").

**Checked and sound:** The other file and line citations I checked match. The seven existing tests pass. The e2e due times (1700014400 and 1700159200), their order, and the final count of 5 lines are correct. `OVERDUE` is 7 characters and fits the column.

## PARAPHRASE

**What the document proposes.** Whether a ticket is overdue would be worked out each time tickets are read, by comparing the due time with the store's clock, and nothing would be written to the log. In `list`, `OVERDUE` would take the place of `open` or `assigned` on late tickets. A new `overdue` command would print the same line format for late tickets only, earliest due first, with ties broken by ID. Six spec edits need the user's approval before any code; service tests, the first CLI tests, and doc updates follow.

I cannot paraphrase three parts with confidence, because the document disagrees with itself:
- **Closed tickets in `overdue`:** the prose and spec exclude them, but the code includes them.
- **Where the rule lives:** the summary and conventions say the service, but Step 3 writes it again in the CLI.
- **Exit code when nothing is overdue:** the spec text says 1, but the tests say 0.

**How the existing system works, from the document alone.** `ticketdesk` is a command-line tool with four commands: create, assign, close, and list. Changes are stored as events in an append-only log, and the service rebuilds every ticket by replaying it. Each ticket's due time is its creation time plus a number of hours set by its priority, computed during replay from the current SLA table. The store stamps events from a clock that tests can replace. `list` prints one line per ticket with ID, priority, a padded state column, and title; rule errors go through `TicketError`, while a corrupt log or unknown priority still ends in a traceback.

The document alone does not give the SLA hours as a table or say what the attribute holding the clock is called: it uses both `_clock` and `clock`.