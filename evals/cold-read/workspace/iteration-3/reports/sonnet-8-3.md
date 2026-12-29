FINDINGS

**Not ready to sign.** As written, the code in step 2 gives wrong overdue results in three separate ways. `make test` passes today (7 tests), so that baseline claim holds.

---

**1**
- **Severity:** Blocker
- **Where:** Step 2, `OVERDUE_HOURS`
- **What:** The plan says P3 is due after 48 hours, but the real target is 72. P3 tickets would show `OVERDUE` a full day early. The new table also duplicates `SLA_HOURS`, although every ticket already has `t.due_at`.
- **Evidence:** `ticketdesk/sla.py:3` and TKT-005 (`tickets.md`) both say `P3 = 72`. `tickets.py:36` already sets `t.due_at`, which the plan's own A1 confirms. `architecture.md:54-56` keeps the table in one place. Fix: compare `now > self.due_at` and drop the new table.

**2**
- **Severity:** Blocker
- **Where:** Step 2, `TicketService.overdue`
- **What:** It sorts by `(created_at, id)`, which is oldest *created* first. The request and TKT-015 ask for oldest *due* first.
- **Evidence:** Take a P3 created 75 h ago (due 3 h ago) and a P1 created 10 h ago (due 6 h ago). The P1 should come first, but the plan lists the P3 first. The sort key should be `(t.due_at, t.id)`.

**3**
- **Severity:** Blocker
- **Where:** Step 2, `is_overdue`
- **What:** `now >= due` marks a ticket overdue at its exact due time.
- **Evidence:** It contradicts TKT-014 in step 1 ("At the due time exactly, it is not overdue"), open question 3, the first unit test, and A6's result `[]` at the due time.

**4**
- **Severity:** Major
- **Where:** A4, and the test plan's "matching E3" case
- **What:** The E3 example is wrong. Its due-time order is `[1, 2]`, not `[2, 1]`, so it does not show that due order differs from ID order.
- **Evidence:**
  ```
  ID 1  P3  created -80h  +72h  →  due -8h   ← due first
  ID 2  P1  created  -6h   +4h  →  due -2h
  ```
  With the plan's 48 h it is -32h against -2h, still `[1, 2]`. A correct implementation would fail the described test. The Counterfactual row for "oldest due first" relies on this case too. Use numbers like those in finding 2.

**5**
- **Severity:** Major
- **Where:** Step 5, step 7, and the first "conventions" bullet
- **What:** The project uses `unittest`, not `pytest`. A `tmp_path`-style suite would not run under `make test` or in CI, so the new CLI tests would guard nothing. `pytest -q` also skips the required `make test`.
- **Evidence:** The cited `AGENTS.md:22` says "`unittest`, `make test`", and `Makefile:3` runs `unittest discover`. `ci.yml:12` runs `make test`, and `guidelines.md:12` requires `make lint && make test`. `python3 -m pytest` gives "No module named pytest". Use `unittest.TestCase` with `tempfile`, as the existing tests do.

**6**
- **Severity:** Major
- **Where:** Step 1 table, and every later use of `CLI-009`
- **What:** `CLI-009` is already taken. Reusing it breaks the stable-ID rule, and the user would be signing off a clashing spec.
- **Evidence:** `cli.md` has "CLI-009: Ticket ID is an integer". `docs/README.md:27-28` says a new spec takes the next free number, which is `CLI-010`.

**7**
- **Severity:** Major
- **Where:** "Assumptions validated", A3 to A8
- **What:** The cited experiment scripts are not in the repository, so their results cannot be checked. At least one reported result (E3) is wrong, so I would not rely on the others without a rerun.
- **Evidence:** `ls scratch` gives "No such file or directory", and `git status --porcelain --ignored` shows only `plan.md`.

**8**
- **Severity:** Minor
- **Where:** Step 3, last bullet
- **What:** "Subparsers are not marked required" is false. A missing subcommand never reaches the `else` branch. Changing it to `elif` is harmless, but that reason for it is wrong.
- **Evidence:** `cli.py:14` has `required=True`. The plan's own A7 says no command exits 2.

**9**
- **Severity:** Minor
- **Where:** Approach summary and step 3, `time.time()` in the CLI
- **What:** The project already has an injectable clock, `EventStore.clock`. Reading the time in the CLI adds a second time source that bypasses it, so a future interface would have to supply its own.
- **Evidence:** `store.py:14-16`, and `architecture.md:49-50` and `68-69`. Having the service call `self.store.clock()` follows the existing pattern. The fake clock ticks on each read, so call it once per command.

**10**
- **Severity:** Minor
- **Where:** Step 6
- **What:** Some docs that go stale are missing from the list.
- **Evidence:**
  - `guidelines.md:10-11` says "The CLI has no tests today".
  - `AGENTS.md:47` and `AGENTS.md:115` describe tests for the service and store only.

**11**
- **Severity:** Minor
- **Where:** Step 8
- **What:** The first commit holds all the spec changes, including CLI specs for behaviour that only arrives in the second commit. At that commit, specs and code disagree.
- **Evidence:** Step 8, bullets 1 and 2, against `docs/README.md:37-38` ("kept in sync with the implementation").

**12**
- **Severity:** Minor
- **Where:** Test plan, unit and end-to-end
- **What:** No named case checks the P3 threshold. The end-to-end P3 is 100 h old, so it passes with either 48 or 72 and would miss finding 1.
- **Evidence:** The test plan's case list and the `time.time() - 100*3600` line. Add a P3 that is between 48 and 72 hours old and expect it not to be overdue.

PARAPHRASE

**What the document proposes.** "Overdue" is worked out each time tickets are read, from the current time and the ticket's age, and is never stored or logged. `list` keeps its order and layout but prints `OVERDUE` in place of the state, and a new `overdue` command prints only those lines, intended to be oldest due first. Closed tickets are never overdue. The work includes spec changes that need your approval before coding, unit tests, the first CLI tests, and doc updates, in three commits.

**How the existing system works, going by the document alone.** ticketdesk is a local, one-command-per-run CLI that rebuilds tickets by replaying an append-only log with `created`, `assigned` and `closed` events. Each replayed ticket gets a creation time, a priority and a due time, computed from an SLA table. The service holds the rules, the CLI only formats, and `list` prints every ticket in ID order with its state padded to 8 characters. The service has tests with a fake clock, the CLI has none, and bad priorities or corrupt lines end in a traceback.

**What I could not paraphrase from the document.** It never says what hours the existing SLA table holds. It says the table stays untouched, then adds a second one without saying how the two relate. A reader of the plan alone could not catch the 48 against 72 error, which is why finding 1 deserves your attention first. ☕

> 💡 **SLA** (service-level agreement) target: the promised time limit for handling a ticket. Here it is a number of hours per priority.