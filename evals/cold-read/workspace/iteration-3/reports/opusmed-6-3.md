**Not ready for sign-off.** I found 3 Blockers, 4 Majors and 8 Minors. As drafted, the code crashes. With the crash fixed, `overdue` lists closed tickets.

I ran the project's tests (7 pass), the plan's e2e fixture, and the Step 2 snippets in memory. The repository and the plan are unchanged.

## FINDINGS

### 1. `now()` reads an attribute that does not exist
- **Severity:** Blocker
- **Where:** Step 2, lines 88 and 97
- **What:** The snippet calls `self.store._clock()`, and the text says the store keeps its clock in a private `_clock`. The attribute is public and named `clock`. Both `list` and `overdue` would crash.
- **Evidence:**
  - `ticketdesk/store.py:16` is `self.clock = clock`.
  - Running the call gives `AttributeError: 'EventStore' object has no attribute '_clock'`.
  - The plan contradicts itself: line 187 says `store.clock()`, and line 116 uses `self.store.clock.now`.

### 2. `is_overdue` leaves out the "not closed" check
- **Severity:** Blocker
- **Where:** Step 2, lines 81-83
- **What:** The body is only `return now > self.due_at`, so `overdue()` returns every closed ticket whose due time has passed. The CLI would print those lines with the state `closed`.
- **Evidence:**
  - Line 13 ("true when the ticket is not closed and…"), the method's own docstring, and the proposed TKT-014 (line 58) all require the check.
  - I closed a ticket and ran the plan's logic with a late `now`. It returned `[(1, 'closed'), (2, 'open')]`.

### 3. The exit code for an empty `overdue` contradicts the tests and CLI-008
- **Severity:** Blocker
- **Where:** Step 1, CLI-010 (lines 70-71), against the test plan (line 213)
- **What:** The spec text up for sign-off says no overdue tickets means exit code 1. The test plan says exit 0. Exit 1 would treat the healthy case as a failure, and scripts could not tell it from the corrupt-log traceback, which also exits 1. No open question raises this.
- **Evidence:**
  - `docs/product-specs/cli.md:56` (CLI-008): "A command that succeeds exits with code 0".
  - `list` on a missing log prints nothing and exits 0.
  - Plan line 240 gives exit code 1 for a corrupt log.
  - Step 3 describes no code that would return 1.

### 4. The overdue rule is duplicated in the CLI
- **Severity:** Major
- **Where:** Step 3, lines 106 and 110; conventions, line 186
- **What:** `_line` writes out `t.state in ("open", "assigned") and now > t.due_at` instead of calling `t.is_overdue(now)`. That puts a ticket rule in the CLI and creates two definitions that can drift. They already differ (finding 2).
- **Evidence:**
  - `docs/architecture.md:36-38`: "It holds no ticket rules." The plan cites these lines as support for the duplicate.
  - `docs/guidelines.md:51-53` calls a ticket rule in the CLI a layer crossing.
  - Line 12 puts the rule in the service, and line 186 claims Step 3 "only picks a label".

### 5. Step 6 wrongly says its doc edits need no sign-off
- **Severity:** Major
- **Where:** Step 6, line 127
- **What:** The plan says the confirmation rule covers only product specs. The project requires confirmation for every doc change and names architecture explicitly. Step 6 edits `docs/architecture.md` and `AGENTS.md`, so the gate in Step 1 is too narrow.
- **Evidence:**
  - `AGENTS.md:93`: "**Doc changes need user confirmation.** Do not silently rewrite specs or architecture."
  - `docs/guidelines.md:78`: "Confirm every doc change with the user."
  - `docs/README.md:39` and `docs/guidelines.md:55` say the same for architecture docs.

### 6. The tie-break example is wrong, so its test would fail
- **Severity:** Major
- **Where:** Test plan, line 205; assumption A6, line 151
- **What:** P2 is due after 24 hours and P1 after 4, so a P1 must be created **20** hours after a P2 to tie, not 12. With 12 hours the due times differ, and the P1 (ID 2) sorts first. The test expects ID order, so it fails against correct code.
- **Evidence:**
  - `ticketdesk/sla.py:3`: `{"P1": 4, "P2": 24, "P3": 72}`.
  - A 12-hour gap gives order `[2, 1]`, with due times 8 hours apart. A 20-hour gap gives equal due times and order `[1, 2]`.
  - A6's other example also fails. A P2 created 22 hours ago is due in 2 hours, not 6 hours ago. It would have to be created 30 hours ago.

### 7. The cited experiments are not in the repository
- **Severity:** Major
- **Where:** "Assumptions validated" (A2-A8), prototype output (lines 155-164), and the first risk
- **What:** `scratch/exp1_prototype.py` and `scratch/exp2_fake_clock.py` do not exist, so results marked "Confirmed" cannot be checked. The evidence also does not match the plan's own code and numbers.
- **Evidence:**
  - `ls scratch` reports no such directory, and `git status` shows only `plan.md` as untracked.
  - A3 says a closed ticket is not overdue, and the prototype output omits closed ticket #3. The Step 2 code would include it.
  - The output shows #2 at -6.0 hours, which the ages stated in A6 cannot produce.
  - I independently confirmed A1, A7, A8, and that `list` works on a hand-written log (A5).

### 8. The list of doc updates is incomplete
- **Severity:** Minor
- **Where:** Step 6
- **What:** Several statements would become stale without being listed.
- **Evidence:**
  - `docs/guidelines.md:10-11`: "The CLI has no tests today."
  - `docs/architecture.md:94-96`: the test tree lacks `test_cli.py`.
  - `AGENTS.md:47` and `AGENTS.md:115`: tests are described as covering only the service and the store.
  - `AGENTS.md:82` and `docs/product-specs/README.md:80`: the `tickets.md` summaries do not mention overdue.

### 9. The first commit would describe things that do not exist yet
- **Severity:** Minor
- **Where:** Step 7, line 139
- **What:** The first commit holds all spec and doc text, including "the CLI now has tests", the new test count, and the `overdue` example. None of that is true until the second commit.
- **Evidence:**
  - Step 6, lines 131-134.
  - `docs/README.md:37` requires docs "kept in sync with the implementation".
  - `docs/guidelines.md:85-86` asks for separate commits for unrelated cleanup, not for a feature and its own docs.

### 10. Commit messages omit two changed specs
- **Severity:** Minor
- **Where:** Step 7, line 140; conventions, line 190
- **What:** The commits cite TKT-014, TKT-015, CLI-006 and CLI-010. Step 1 also changes CLI-001 and LOG-001.
- **Evidence:** Step 1 table, lines 47 and 50; `docs/guidelines.md:87`.

### 11. In `overdue`, the state column carries no information
- **Severity:** Minor
- **Where:** CLI-010 (line 70); open questions 1 and 2
- **What:** Every line of `overdue` reads `OVERDUE`, so the user cannot see which late tickets are still unassigned. The request asks for the `OVERDUE` label only in `list`, so `overdue` could print the real state. The plan admits the loss for `list` but not for `overdue`.
- **Evidence:** Line 22 mentions only `list`. Question 2 offers only a due time or an assignee column as alternatives.

### 12. Open question 1 overstates the cost of showing both
- **Severity:** Minor
- **Where:** Line 259
- **What:** It says keeping both "needs a new column on every line". A marker added only to overdue lines would also work, so the user is choosing from an incomplete set of options.
- **Evidence:** The line format at `ticketdesk/cli.py:30` is a plain f-string and allows a conditional suffix.

### 13. The falsifier is declared clear while its question is still open
- **Severity:** Minor
- **Where:** Lines 170-173, against open question 7 (line 265)
- **What:** One stated falsifier is "Overdue must survive an edit of the SLA table". The plan says it did not fire, then asks the user whether that exact behavior is acceptable. The answer could overturn the design.
- **Evidence:** The two passages above.

### 14. TKT-014 includes an implementation detail
- **Severity:** Minor
- **Where:** Step 1, lines 59-60
- **What:** "The current time comes from the store's clock" describes an internal component, not behavior a user can observe.
- **Evidence:** `docs/product-specs/README.md:10` and `:41` say specs describe "what, not how". INV-005 does mention the store's clock, but invariants follow different rules (`:46-53`).

### 15. No test covers tickets that exist but are not overdue
- **Severity:** Minor
- **Where:** Test plan, lines 206 and 211-213
- **What:** The empty-result cases use only an empty or missing log. The common case, a log with tickets but none overdue, has no CLI test for output and exit code. That is the case CLI-010 gets wrong (finding 3).
- **Evidence:** Neither the test lists nor the e2e sequence include it. The e2e sequence also never checks an exit code.

**What checked out:** the other file and line citations I checked match. The e2e due times (1700014400 and 1700159200) and the final count of 5 lines are also correct.

## PARAPHRASE

**What the document proposes.** Lateness is worked out whenever tickets are read, by comparing each ticket's due time with the current time, and nothing is saved to the log. In `list`, a late ticket that is not closed shows `OVERDUE` where its state would normally appear. A new `overdue` command prints only the late tickets in the same line format, earliest due time first and lower ID first on ties. Two new ticket specs, one new CLI spec and three spec edits need approval before coding, followed by service tests, the first CLI tests and doc updates.

**How the existing system works, from the document alone.** ticketdesk is a command-line tool with `create`, `assign`, `close` and `list`. Changes are stored as timestamped events in an append-only file, and each command rebuilds all tickets by replaying it. A ticket is open, assigned or closed, and its due time is its creation time plus a number of hours set by its priority. The CLI handles input and output, a service holds the ticket rules, and a store handles the file and supplies a replaceable clock. Ticket rule errors are reported cleanly, but a corrupt log or an unknown priority still ends in a traceback.

**Parts I could not paraphrase, because the document disagrees with itself:**
- **Where the overdue rule lives:** the service (lines 12 and 186) or the CLI formatter (line 106).
- **Whether `overdue` includes closed tickets:** the prose says no, the code says yes.
- **What an empty `overdue` returns:** exit code 1 (line 71) or 0 (line 213).
- **What the store's clock is called:** `_clock` (lines 88 and 97) or `clock` (lines 116 and 187).