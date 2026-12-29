FINDINGS

**1. Overdue rule omits the "not closed" check**
- Severity: Blocker
- Where: Step 2 code, `plan.md:81-83`; compare lines 13, 57-58, 203 and 262.
- What: `is_overdue` returns only `now > self.due_at`. `overdue()` filters on that alone, so every closed ticket past its due time is listed. This contradicts the plan's own summary, its docstring, TKT-014 and the request.
- Evidence: I applied the plan's filter to a P1 closed on time, 9 hours after creation of the log entry. It returned `[(1, 'closed')]`. The Step 3 formatter does check state, so `ticketdesk overdue` would print lines reading `closed`. In the plan's e2e sequence, #2 would still appear after `close 2`, where line 229 expects "only #3". A3's "After close it is not [overdue]" cannot describe this code.

**2. `now()` reads an attribute that does not exist**
- Severity: Blocker
- Where: Step 2, `plan.md:88` and `plan.md:97`.
- What: The plan calls `self.store._clock()` and says the store keeps its clock in the private attribute `_clock` at `ticketdesk/store.py:16`. The attribute is public and named `clock`. As written, both `list` and `overdue` would crash.
- Evidence: `ticketdesk/store.py:16` is `self.clock = clock`. Calling `_clock()` gives `AttributeError("'EventStore' object has no attribute '_clock'")`. The plan itself uses the right name at line 116 (`self.store.clock.now`) and line 187 (`store.clock()`).

**3. Empty `overdue` result: exit code 1 contradicts existing specs and the plan's own test**
- Severity: Blocker
- Where: Step 1, CLI-010 text, `plan.md:70-71`; compare Step 3 (lines 103-111) and line 213.
- What: CLI-010 says that no overdue tickets means exit code 1. The test plan expects `overdue` on a missing log to exit 0, citing CLI-010. Step 3 has no code that returns 1. The user would sign off on a spec that the code and tests violate.
- Evidence:
  - CLI-008 (`docs/product-specs/cli.md:54-56`) says a successful command exits 0.
  - CLI-006 (`cli.md:42-43`) and an actual run show that an empty `list` prints nothing and exits 0.
  - Exit code 1 currently occurs only for a traceback (`cli.md:50-52`), so "nothing overdue" would share a code with "corrupt log".
  - The open questions do not raise this choice.

**4. The overdue rule is duplicated in the CLI, against the architecture**
- Severity: Major
- Where: Step 3, `plan.md:106` and `plan.md:110`; compare lines 12 and 186.
- What: `_line` re-implements the rule (`t.state in ("open", "assigned") and now > t.due_at`) "so display does not depend on a service method". This is a ticket rule in the CLI. The two copies already disagree about closed tickets (finding 1). The formatter should call `t.is_overdue(now)`.
- Evidence:
  - `docs/architecture.md:36-38` says of the CLI: "It holds no ticket rules". The plan cites this passage as support.
  - `docs/guidelines.md:51-53` calls a ticket rule in the CLI a layer crossing.
  - `plan.md:186` claims "Step 3 only picks a label", which line 106 contradicts.

**5. The plan bypasses required sign-off for architecture and other docs**
- Severity: Major
- Where: Step 6, `plan.md:127`.
- What: The plan says its edits to `docs/architecture.md` and `AGENTS.md` need no sign-off because `AGENTS.md:93` limits confirmation to product specs. That line says the opposite.
- Evidence:
  - `AGENTS.md:93`: "Doc changes need user confirmation. Do not silently rewrite specs or architecture."
  - `docs/README.md:39`: "Never silently update a spec or an architecture doc."
  - `docs/guidelines.md:78`: "Confirm every doc change with the user." `docs/guidelines.md:55` repeats this for architecture.

**6. Equal-due-time arithmetic is wrong, so the planned tie test fails**
- Severity: Major
- Where: A6, `plan.md:151`; unit test, `plan.md:205`.
- What: P1 is 4 hours and P2 is 24 hours, so a tie needs a 20-hour gap, not 12. After 12 hours the P1 is due 8 hours before the P2. The test would then get the P1 (ID 2) first and fail its ID-order assertion.
- Evidence:
  - `ticketdesk/sla.py:3`. Running the scenario gave a due-time gap of 28,800 s and order `[2, 1]` at 12 hours, and a gap of 0 and order `[1, 2]` at 20 hours.
  - A6's other example is also wrong. A P2 created 22 hours ago is due in 2 hours, not 6 hours ago. It would have to be created 30 hours ago, which is what the `-6.0` in the prototype output implies.
  - The implementer must also allow for the fake clock's one-second increment to hit an exact tie.

**7. The "Confirmed" evidence cannot be checked and does not match the plan's code**
- Severity: Minor
- Where: Assumptions table and prototype output, `plan.md:144-164`; also line 237.
- What: The evidence relies on `scratch/exp1_prototype.py` and `scratch/exp2_fake_clock.py`, which are not in the repository. The reported results also cannot come from the Step 2 code, which crashes on `_clock` and includes closed tickets.
- Evidence: `ls scratch` returns "No such file or directory", and the only untracked file is `plan.md`. The prototype's sorted list excludes closed #3, which the Step 2 filter has no condition to exclude.

**8. The doc update list is incomplete**
- Severity: Minor
- Where: Step 6, `plan.md:129-134`.
- What: Several statements go stale but are not listed.
- Evidence:
  - `docs/guidelines.md:10-11`: "The CLI has no tests today."
  - `docs/architecture.md:94-96`: the test file listing lacks `test_cli.py`.
  - `AGENTS.md:47`: "unittest suites for the service and the store".
  - `AGENTS.md:115`: "Tests for the service and the store". Step 6 lists only lines 114 and 116 of that section.

**9. The first commit would contain false documentation**
- Severity: Minor
- Where: Step 7, `plan.md:139`.
- What: Commit one holds all spec and doc text, and commit two holds the code and tests. At commit one the docs would claim CLI tests, a new test count and a working `overdue` command, none of which exist yet. The test-related and "Done" edits belong with the code.
- Evidence: Step 6 edits at `plan.md:131-134`; `docs/README.md:37-38` requires docs "kept in sync with the implementation".

**10. The replay cost claim is wrong**
- Severity: Minor
- Where: Risks, `plan.md:241`.
- What: "Each command still replays the whole log once and reads the clock once more" is false for the write commands. They replay twice, and the plan adds no clock read to them. The conclusion that cost barely changes still holds for `list`.
- Evidence: `ticketdesk/tickets.py:59,61` (create) and `:64,70` (assign). Counting `replay()` calls gave 2 for each. `plan.md:77` also says the write commands read the clock no more often than today.

**11. TKT-014 puts an implementation detail in a feature spec**
- Severity: Minor
- Where: Step 1, `plan.md:59-60`.
- What: "The current time comes from the store's clock" describes how the system works, not observable behavior.
- Evidence: `docs/product-specs/README.md:10` and `:41` require specs to describe "what, not how". INV-005 mentions the store's clock, but invariants are explicitly exempt from the feature-spec format.

**Checks that passed:** The epoch date, both e2e due times, the final count of 5 log lines, the 8-character column fit and the current test count of 7 are correct. The existing suite passes. I did not run the installed entry point.

PARAPHRASE

**What the document proposes.** A ticket would count as overdue if it is not closed and the current time is strictly later than its due time. This is worked out on each read and never written to the log. `list` would show `OVERDUE` in place of `open` or `assigned`, and a new `overdue` command would print only those tickets in the same line format, sorted by due time and then ID. The user must first approve six spec changes. After that come the service and CLI code, unit and subprocess tests, doc updates and two commits.

**How the existing system works, according to the document alone.** ticketdesk is a Python standard-library command-line tool with `create`, `assign`, `close` and `list` commands. A service rebuilds all tickets by replaying an append-only JSON lines log, and a store reads and writes that log. The store stamps events using a replaceable clock. Each ticket's due time is its creation time plus a number of hours set by priority, recalculated from the current SLA table on every replay. Ticket rule errors map to a clean error message, while a corrupt log or an unknown priority still ends in a traceback.

**Parts I cannot paraphrase as one consistent proposal:**
- **Closed tickets in `overdue`:** the prose excludes them, but the code includes them.
- **Exit code when nothing is overdue:** the spec text says 1, but the test plan says 0.
- **Where the overdue rule lives:** the summary and conventions sections say the service, but Step 3 also writes it into the CLI.
- **The clock attribute's name:** the document uses both `_clock` and `clock`.