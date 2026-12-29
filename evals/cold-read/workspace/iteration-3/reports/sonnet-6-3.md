# FINDINGS

Three Blockers: as written, `list` would crash, `overdue` would include closed tickets, and the spec and tests disagree on the exit code. `make test` passes today (7 tests), and I changed nothing.

### 1
- **Severity:** Blocker
- **Where:** Step 2, `now()` and the paragraph below the code
- **What:** `now()` calls `self.store._clock()`, but the attribute is `clock`. Every `list` and `overdue` call would raise `AttributeError`, so the existing `list` command breaks too.
- **Evidence:** `ticketdesk/store.py:16` is `self.clock = clock`, and `hasattr(EventStore(...), '_clock')` returns `False`. The plan's own conventions section says `now()` "calls `store.clock()`".

### 2
- **Severity:** Blocker
- **Where:** Step 2, `Ticket.is_overdue`
- **What:** The code is `return now > self.due_at`, with no check for closed tickets. `overdue` would list every closed ticket past its due time, printed as `closed` because `_line` checks the state separately.
- **Evidence:** This contradicts the Approach summary ("true when the ticket is not closed and…"), the method's own docstring, TKT-014 and A3 ("After close it is not"). The prototype output leaves #3 out of `overdue`, so the prototype did not run this code.

### 3
- **Severity:** Blocker
- **Where:** Step 1, proposed CLI-010, last sentence
- **What:** The spec says that with no overdue tickets the command "exits with code 1". Step 3 implements no such path, and the request doesn't ask for it. You would be signing off a behaviour that the code and tests contradict.
- **Evidence:**
  - The test plan says "`overdue` on a missing log prints nothing, exits 0".
  - `cli.py:34` returns 0.
  - CLI-008 says a successful command exits 0, and an empty `list` does.
  - Exit 1 is also what a corrupt-log traceback returns (CLI-007 TODO), so a script couldn't tell "nothing overdue" from "broken".

### 4
- **Severity:** Major
- **Where:** Step 3, `_line`
- **What:** The overdue rule is written a second time in the CLI "so display does not depend on a service method". The two copies already disagree (finding 2). `_line` should call `t.is_overdue(now)`.
- **Evidence:**
  - `docs/architecture.md:36-38` says the CLI "holds no ticket rules". The plan cites these very lines in support of the duplicate.
  - `docs/guidelines.md:52-53` calls a ticket rule in the CLI a layer crossing.
  - The plan's conventions section claims "Step 3 only picks a label".

### 5
- **Severity:** Major
- **Where:** Test plan, same-due-time case; assumption A6
- **What:** The tie arithmetic is wrong. P2 is due after 24 h and P1 after 4 h, so the creation gap must be 20 h, not 12 h. The planned test would have no tie: P1 comes first by due time, and an ID-order assertion fails.
- **Evidence:**
  - With P2 created at `a` and P1 at `a+12h`, the due times are `a+24h` and `a+16h`.
  - A6's other example is also wrong. A P2 created 22 h ago is due 2 h from now, not 6 h ago. It would need to be 30 h old.

### 6
- **Severity:** Major
- **Where:** Step 6, "These edits need no sign-off"
- **What:** The claim is false. Step 6 would edit `docs/architecture.md` and `AGENTS.md` without your confirmation.
- **Evidence:**
  - `AGENTS.md:93` says "Doc changes need user confirmation. Do not silently rewrite specs **or architecture**."
  - `docs/README.md:39` says the same for architecture docs, and `docs/guidelines.md:55` and `:78` agree.

### 7
- **Severity:** Major
- **Where:** Approach summary; A2–A8; Risks, first bullet
- **What:** The experiment scripts cited as proof are not in the repository, so their results can't be checked. Findings 1, 2 and 5 contradict what they are said to show, so A3 and A6 shouldn't count as "Confirmed".
- **Evidence:** `ls scratch` returns "No such file or directory", and `git status` shows only `plan.md` as untracked. I did reproduce A8. The risk bullet's "P3 set to 1 hour made a fresh ticket overdue" also can't be true of a ticket less than an hour old.

### 8
- **Severity:** Minor
- **Where:** Test plan, e2e sequence and CLI `overdue` case
- **What:** In the e2e data, due order equals ID order (#2, then #3), so an implementation that sorts by ID still passes. The CLI fixture isn't specified enough to rule out the same problem.
- **Evidence:** #2 is due at 1700014400 and #3 at 1700159200. The arithmetic is right, but the data doesn't discriminate. Swapping the IDs would fix it. The unit test for due order does cover the service.

### 9
- **Severity:** Minor
- **Where:** Step 6
- **What:** The list misses places that adding `tests/test_cli.py` and the new behaviour make stale.
- **Evidence:**
  - `docs/architecture.md:94-96` lists the test files.
  - `AGENTS.md:47` and `:115` say the tests cover the service and the store.
  - The ticket-spec summaries at `AGENTS.md:82` and in the `docs/product-specs/README.md` index don't mention overdue.

### 10
- **Severity:** Minor
- **Where:** Step 1 table, CLI-001, CLI-006 and LOG-001 rows
- **What:** CLI-006 is the change you flag as blocking, but it is only described, with no replacement text to approve.
- **Evidence:** "Proposed text for the new specs" covers TKT-014, TKT-015 and CLI-010 only. CLI-006 currently reads `<state>` padded to 8 (`cli.md:41-43`).

### 11
- **Severity:** Minor
- **Where:** Proposed TKT-014, last sentence
- **What:** "The current time comes from the store's clock" puts an implementation detail into a behavioural spec.
- **Evidence:** `docs/product-specs/README.md` requires specs to be "decoupled from implementation".

# PARAPHRASE

**The proposal.** "Overdue" is computed when tickets are read, from each ticket's due time and the current time, and nothing is written to the log. `list` shows `OVERDUE` in place of `open` or `assigned`, and a new `overdue` command prints only those tickets, oldest due first, ties by ID. Spec text is approved before any code, followed by tests, doc updates and two commits.

**The existing system, according to the document.** A command-line tool replays an append-only event log on every command, and each ticket gets a due time from its creation time and priority. The store has an injectable clock that stamps events. The CLI offers `create`, `assign`, `close` and `list`, has no tests, and lets a corrupt log or unknown priority escape as a traceback.

**Parts I could not paraphrase:**
- **Empty `overdue` result:** CLI-010 says exit 1, while the test plan and success criteria imply exit 0.
- **Where the overdue rule lives:** the summary and conventions put it in the service, while Step 3 also writes it into the CLI.