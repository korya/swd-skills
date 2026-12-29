**Not ready to sign.** As written, `list` and `overdue` would both crash, `overdue` would include closed tickets once the crash was fixed, and the text up for sign-off contradicts its own test plan on the exit code. The existing 7 tests pass, and I changed nothing.

## FINDINGS

**1**
- **Severity:** Blocker
- **Where:** Step 2, the paragraph after the code, and "Project conventions" (store clock)
- **What:** The plan calls `self.store._clock()` and says the store keeps a private `_clock`. The attribute is the public `clock`, so `now()` raises `AttributeError` in both `list` and `overdue`. The conventions section says `store.clock()`, which contradicts Step 2.
- **Evidence:** `ticketdesk/store.py:14-16` has `self.clock = clock`. Running `hasattr` on an `EventStore` gives `clock True`, `_clock False`.

**2**
- **Severity:** Blocker
- **Where:** Step 2, `Ticket.is_overdue`
- **What:** The body is `return now > self.due_at`, with no closed check, although its docstring, the Approach summary and TKT-014 all require one. `overdue` would list every closed ticket past its due time, labelled `closed`.
- **Evidence:** `overdue()` filters only on `is_overdue`. The CLI's separate state check changes the label, not which tickets are selected. The e2e step "only #3" after `close 2` would fail, and A3's "After close it is not" cannot be true of this code.

**3**
- **Severity:** Blocker
- **Where:** Step 1, CLI-010, against Step 3 and the test plan
- **What:** CLI-010 says an empty `overdue` "exits with code 1". The test plan expects exit 0 on a missing log, and Step 3 adds nothing that would return 1. The user would be approving a spec that the code and tests contradict.
- **Evidence:** CLI-008 (`docs/product-specs/cli.md:56`) says a successful command exits 0. `cli.py:34` returns 0. The open questions never raise this choice. Exit 0 matches `list`.

**4**
- **Severity:** Major
- **Where:** Test plan, "Two tickets with the same due time", and assumption A6
- **What:** The arithmetic is wrong. A P2 created at `a` is due at `a+24h`, but a P1 created at `a+12h` is due at `a+16h`. The test would get `[#2, #1]` and never exercise the tie-break.
- **Evidence:**
  - `sla.py:3` sets P1 to 4h and P2 to 24h, so the gap must be **20 hours**.
  - A6's other example is also wrong: a P1 created 10h ago was due 6h ago, but a P2 created 22h ago is due **in 2h**. It would need to be 30h old.

**5**
- **Severity:** Major
- **Where:** Step 3, `_line`
- **What:** The plan writes the overdue rule a second time in the CLI, with a different condition (`state in ("open","assigned")`), "so display does not depend on a service method". This breaks the project's layering rule, and the two copies already disagree (finding 2). `_line` should call `t.is_overdue(now)`.
- **Evidence:** `docs/architecture.md:36-38` says the CLI "holds no ticket rules", and `docs/guidelines.md:52-53` calls this a layer crossing. The plan cites the first as support, and claims "Step 3 only picks a label".

**6**
- **Severity:** Major
- **Where:** Step 6, "These edits need no sign-off"
- **What:** This is false. All doc changes need user confirmation, including `architecture.md` and `AGENTS.md`. Following the plan would edit them without approval.
- **Evidence:**
  - `AGENTS.md:93` says "**Doc changes need user confirmation.** Do not silently rewrite specs or architecture."
  - `docs/guidelines.md:55` and `:78` and `docs/README.md:39` say the same.

**7**
- **Severity:** Minor
- **Where:** "Assumptions validated" and "Risks"
- **What:** The cited experiments `scratch/exp1_prototype.py` and `scratch/exp2_fake_clock.py` are not in the repository, so their results cannot be checked. Findings 1, 2 and 4 conflict with what the plan reports as confirmed.
- **Evidence:** `ls scratch` gives "No such file or directory", and `git status --ignored` shows only `plan.md`.

**8**
- **Severity:** Minor
- **Where:** E2e sequence, and the CLI `overdue` test
- **What:** In the e2e data, due order (#2, #3) is the same as ID order, so sorting by ID would also pass. The subprocess test does not define fixture data that would tell the two apart.
- **Evidence:** #2 is due at 1700014400 and #3 at 1700159200. The unit test "P3 then P1" does cover ordering at service level.

**9**
- **Severity:** Minor
- **Where:** Step 6, list of doc edits
- **What:** Several statements that will go stale are missing from the list.
- **Evidence:**
  - `docs/guidelines.md:11`: "The CLI has no tests today".
  - `docs/architecture.md:94-95`: the test file layout, which lacks `test_cli.py`.
  - `AGENTS.md:47` and `:115`: tests cover "the service and the store".

**10**
- **Severity:** Minor
- **Where:** Step 1, CLI-006 row
- **What:** The plan asks for sign-off on spec text but gives only a description of the CLI-006 change, not the new wording. This is the edit the plan itself calls out as blocking.
- **Evidence:** "The proposed text follows", but the text block holds only TKT-014, TKT-015 and CLI-010.

**11**
- **Severity:** Minor
- **Where:** Step 7, commit split
- **What:** The first commit holds the Step 6 doc text, such as "CLI now has tests", the new test count and an `overdue` example. None of that is true until the second commit.
- **Evidence:** Step 6 compared with Step 7. Those edits belong with the code.

## PARAPHRASE

**The proposal.** A ticket counts as overdue when it is not closed and the current time is strictly past its due time. This is worked out on each read and never written to the log. `list` shows `OVERDUE` in place of `open` or `assigned`, and a new `overdue` command prints the same kind of line for overdue tickets only, ordered by due time and then ID. Spec text goes to the user for approval first, followed by the service code, CLI, tests, docs and two commits.

**The existing system, from the document alone.** `ticketdesk` is a standard-library Python CLI with `create`, `assign`, `close` and `list`, backed by an append-only event log. The service rebuilds every ticket by replaying that log and computes its due time from the current `SLA_HOURS` table. The store has an injectable clock that stamps events. `list` prints ID, priority, an 8-character state and title; the service has fake-clock tests and the CLI has none.

**Parts I could not paraphrase:**
- **Exit code of an empty `overdue`:** the document says both 1 and 0.
- **How the service reaches the clock:** it says both `_clock` and `clock()`.