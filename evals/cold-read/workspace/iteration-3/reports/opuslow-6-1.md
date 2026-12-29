FINDINGS

I checked the document by reading the code and docs, running the seven existing tests (all pass), running the parts of the e2e sequence that work today, and exercising the proposed snippets in memory. I changed nothing in the repository.

**1. Overdue rule ignores `closed`**
- **Severity:** Blocker
- **Where:** Step 2, lines 81-83
- **What:** `is_overdue` returns `now > self.due_at` with no state check. `ticketdesk overdue` would therefore list closed tickets, and the CLI formatter would print them as `closed`.
- **Evidence:**
  - Line 13 says "true when the ticket is not closed", the docstring on line 82 says "and not closed", and TKT-014 says "A `closed` ticket is never overdue".
  - I ran the snippet's logic on a P1 ticket that was closed and then went past due. It was selected: `[(1, 'closed')]`.
  - The unit test at line 203 and the e2e expectation "only #3" at line 229 would both fail.

**2. `now()` reads an attribute that does not exist**
- **Severity:** Blocker
- **Where:** Step 2, lines 88 and 97
- **What:** The plan says the clock is in the private attribute `_clock` and calls `self.store._clock()`. The attribute is public and named `clock`, so both `list` and `overdue` would crash.
- **Evidence:**
  - `ticketdesk/store.py:16` is `self.clock = clock`.
  - Calling `_clock()` gives `AttributeError("'EventStore' object has no attribute '_clock'")`.
  - The plan contradicts itself: line 187 says `store.clock()`, and line 116 uses `self.store.clock.now`.

**3. Exit code for an empty `overdue` is contradictory, and code 1 is the wrong choice**
- **Severity:** Blocker
- **Where:** Step 1, CLI-010 text, lines 70-71; test plan, line 213
- **What:** The spec put up for sign-off says no overdue tickets means exit code 1. The test plan expects exit 0 for a missing log. Step 3 never says how to return 1, and the open questions do not raise the choice.
- **Evidence:**
  - Line 71 says "prints nothing and exits with code 1". Line 213 says "prints nothing, exits 0".
  - `docs/product-specs/cli.md:56` (CLI-008) says a command that succeeds exits with code 0.
  - `list` with no tickets prints nothing (CLI-006) and exited 0 when I ran it on a missing log.
  - Exit code 1 is also what a corrupt-log traceback returns (`cli.md:50-52`), so scripts could not tell "nothing overdue" from a crash.

**4. The overdue rule is duplicated in the CLI, against the architecture**
- **Severity:** Major
- **Where:** Step 3, lines 106 and 110; line 186
- **What:** `_line` re-implements the overdue rule (`t.state in ("open", "assigned") and now > t.due_at`) instead of calling `t.is_overdue(now)`. The two copies can drift, and as drafted they already disagree on closed tickets.
- **Evidence:**
  - `docs/architecture.md:36-38`, which line 110 cites as support, says the CLI "holds no ticket rules".
  - `docs/guidelines.md:52-53` calls a ticket rule in the CLI a layer crossing.
  - Line 186 claims "Step 3 only picks a label", which conflicts with line 106.

**5. Doc edits are wrongly exempted from sign-off**
- **Severity:** Major
- **Where:** Step 6, line 127
- **What:** The plan says the `docs/architecture.md` and `AGENTS.md` edits need no sign-off because the rule covers only product specs. The rule covers all doc changes and names architecture explicitly.
- **Evidence:**
  - `AGENTS.md:93`: "**Doc changes need user confirmation.** Do not silently rewrite specs or architecture."
  - `docs/README.md:39-40`: "Never silently update a spec or an architecture doc."
  - `docs/guidelines.md:78`: "Confirm every doc change with the user." See also `guidelines.md:55`.

**6. Tie-break arithmetic is wrong, and so is the test built on it**
- **Severity:** Major
- **Where:** A6, line 151; test plan, line 205
- **What:** A P2 created 22 hours ago is due 2 hours from now, not 6 hours ago. A P1 created at `a + 12h` does not tie with a P2 created at `a`. The offset must be 20 hours, and for a P2 due 6 hours ago the creation time must be 30 hours ago.
- **Evidence:**
  - `ticketdesk/sla.py:3` sets P1 to 4 and P2 to 24. Running `due_at` gives P1 at -10h → -6h, and P2 at -22h → +2h. It also gives P1 at 12h → 16h, and P2 at 0 → 24h.
  - In the planned test the P1 (ID 2) is due 8 hours before the P2 (ID 1), so the expected ID order fails.
  - The test must also allow for the fake clock adding one second per call (`tests/test_tickets.py:12-14`), or the due times will not be exactly equal.

**7. The cited experiments are not available**
- **Severity:** Major
- **Where:** Assumptions A2-A8, lines 147-153; prototype output, lines 155-164; line 237
- **What:** `scratch/exp1_prototype.py` and `scratch/exp2_fake_clock.py` are not in the repository, so their "Confirmed" results cannot be checked. Some claims also do not match the code in the plan, so the experiments evidently did not test this draft.
- **Evidence:**
  - `ls scratch` returns "No such file or directory".
  - A3 reports that a ticket is not overdue after close. The step 2 code gives the opposite result (finding 1) and would crash first (finding 2).
  - A6's stated inputs cannot produce the reported `-6.0` for ticket 2 (finding 6).

**8. The list of docs to update is incomplete**
- **Severity:** Minor
- **Where:** Step 6, lines 129-134
- **What:** Several statements become stale and are not listed.
- **Evidence:**
  - `docs/guidelines.md:10-11`: "The CLI has no tests today."
  - `docs/architecture.md:94-96`: the layout names each test file and would lack `test_cli.py`.
  - `AGENTS.md:47`: "unittest suites for the service and the store".
  - `AGENTS.md:115`: "Tests for the service and the store". Step 6 edits only line 114 of that bullet.
  - The `tickets.md` summaries at `AGENTS.md:82` and `docs/product-specs/README.md:80` do not mention overdue.

**9. The commit split puts untrue doc text in the first commit**
- **Severity:** Minor
- **Where:** Step 7, line 139
- **What:** The first commit holds "spec and doc text" and the second holds code and tests. The first commit would claim that the CLI has tests, give a new test count, and list `overdue` as done before any of that exists.
- **Evidence:** Step 6, lines 131-134, against line 139. `docs/README.md:37-38` says docs are "kept in sync with the implementation".

**10. The cost claims are inaccurate**
- **Severity:** Minor
- **Where:** Risks, line 241
- **What:** "Each command still replays the whole log once and reads the clock once more" is false for the write commands, on both counts.
- **Evidence:**
  - `create` calls `_tickets()` and then `get()` (`ticketdesk/tickets.py:59,61`). I counted 2 replays. `assign` and `close` also call `get()` twice on success (`tickets.py:64,70,73,79`).
  - Line 77 says the write commands read the clock no more often than today.

**11. `now()` is not the only reader of the clock**
- **Severity:** Minor
- **Where:** Step 2, line 97
- **What:** The plan says `now()` "is the one place that reads it". `append` reads the same clock.
- **Evidence:** `ticketdesk/store.py:20`: `record["at"] = self.clock()`.

**12. The proposed TKT-014 text includes implementation detail**
- **Severity:** Minor
- **Where:** Step 1, lines 59-60
- **What:** "The current time comes from the store's clock" describes how the feature is built, not behavior a user can observe. Feature specs are meant to avoid that. INV-005 uses similar words, but it is an invariant and follows different rules.
- **Evidence:** `docs/product-specs/README.md:10` ("not how it is implemented") and line 41 ("decoupled from implementation").

PARAPHRASE

**What the document proposes.** A ticket would count as overdue when it is not closed and the current time is strictly later than its due time. This is worked out on each read and never written to the log. `list` would show `OVERDUE` in place of `open` or `assigned`, and a new `overdue` command would print only those tickets in the same line format, earliest due first and then by ID. The work starts with user sign-off on six spec edits, followed by service code, CLI code, unit and subprocess tests, doc updates, and two commits.

**How the existing system works, from the document alone.** ticketdesk is a command-line tool with `create`, `assign`, `close`, and `list` commands, built on an append-only JSON lines log. A service layer replays the log to rebuild each ticket, including a due time computed from its creation time and an hours-per-priority table. The store stamps events using an injectable clock, and a missing log behaves as empty. The CLI formats output and turns ticket errors into exit codes, though a corrupt log or unknown priority still escapes as a traceback.

**Parts I could not paraphrase with confidence:**
- **Exit code of an empty `overdue`:** the spec text says 1 and the test plan says 0.
- **Where the overdue rule lives:** lines 12 and 186 put it in the service, while line 106 writes it again in the CLI.
- **Whether a closed ticket can be overdue:** the prose says no, but the code says yes. I followed the prose.
- **The clock's name:** the document uses both `_clock` and `clock`.