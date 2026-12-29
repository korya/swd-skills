## FINDINGS

**Don't sign this yet.** Built as written, P3 tickets go OVERDUE a day early and `overdue` sorts by creation time instead of due time.

### 1
- **Severity:** Blocker
- **Where:** Plan step 2, `OVERDUE_HOURS`
- **What:** The plan adds a second SLA table with `P3: 48`, but the product says 72. Every P3 ticket would show OVERDUE 24 hours early, even though each ticket already carries a correct `due_at` that the rule should use.
- **Evidence:**
  - `ticketdesk/sla.py:3` has `"P3": 72`, and TKT-005 (`tickets.md:44`) agrees.
  - `tickets.py:36` already sets `t.due_at`, which the plan's own A1 confirms.
  - A second table also breaks "keeps the table in one place" (`architecture.md:54-56`).
  - The plan contradicts itself: TKT-014 says "due time (TKT-005)".
  - The test plan has no P3 threshold case, and the 100-hour-old e2e ticket is overdue under either number, so neither would catch this.

### 2
- **Severity:** Blocker
- **Where:** Plan step 2, `TicketService.overdue`
- **What:** The sort key is `(t.created_at, t.id)`, which is creation order. The request asks for oldest **due** first, so the key should be `(t.due_at, t.id)`.
- **Evidence:** A P3 created first and a P1 created a minute later: the P1 is due about 68 hours sooner but is listed second. This contradicts the plan's own TKT-015 ("sorted by due time ascending") and would fail its P1-before-P3 test.

### 3
- **Severity:** Blocker
- **Where:** Plan step 2, `is_overdue`
- **What:** The code uses `now >= due`, so a ticket is overdue at the due time exactly.
- **Evidence:** It contradicts TKT-014 in step 1 ("At the due time exactly, it is not overdue"), the first test case, open question 3 and A6's reported result. It should be `>`.

### 4
- **Severity:** Major
- **Where:** A4, and the test case "matching E3"
- **What:** The E3 result is arithmetically impossible. The P3 (80 h old) was due 8 h ago and the P1 (6 h old) was due 2 h ago, so due order is `[1, 2]`, the same as ID order, not `[2, 1]`.
- **Evidence:**
  - Computing it with `sla.due_at` gives `[1, 2]`. The planned `created_at` key also gives `[1, 2]`.
  - Even with 48 h the order is `[1, 2]`.
  - A test built on these ages can't tell a due-time sort from an ID sort. For P1 to be due first, it must be created less than 68 h after the P3.

### 5
- **Severity:** Major
- **Where:** Conventions bullet 1, step 5 (`tmp_path`), step 7 (`pytest -q`)
- **What:** The project uses `unittest`, not pytest. A pytest-style `tests/test_cli.py` would either fail to import or have its module-level test functions silently not collected by `make test`, which is what CI runs. It would also add a dependency.
- **Evidence:**
  - `Makefile:3` is `python3 -m unittest discover -s tests -q`.
  - `AGENTS.md:22`, which the plan cites for pytest, says `unittest`.
  - `ci.yml` installs no pytest, and it isn't installed locally either.
  - The existing tests use `tempfile.TemporaryDirectory`.

### 6
- **Severity:** Major
- **Where:** Step 1 table, `CLI-009 (new)`, and its uses in steps 6–8 and the test plan
- **What:** CLI-009 already exists. The new spec must be CLI-010.
- **Evidence:** `cli.md:58` is "CLI-009: Ticket ID is an integer". `docs/README.md:27-28` says IDs are stable and a new spec takes the next free number.

### 7
- **Severity:** Major
- **Where:** "Assumptions validated", A3, A6 and A8 (also E1–E5)
- **What:** The cited evidence scripts aren't in the repository, so those results can't be checked. Given finding 4, don't take them on trust. A6's "`[]` at the due time" also can't come from the `>=` rule in step 2.
- **Evidence:** `scratch/exp1_crafted_log.py` and `scratch/exp2_clock_and_argparse.py` don't exist. There is no `scratch/` directory, and a search of the repo's parent directory for `exp*.py` found nothing.

### 8
- **Severity:** Minor
- **Where:** Step 3, last bullet
- **What:** "Today a missing subcommand also reaches that branch, because the subparsers are not marked required" is false. The `elif` change is harmless, but its stated reason is half wrong.
- **Evidence:** `cli.py:14` has `required=True`. Running with no subcommand exits 2. A7 reports that same exit code.

### 9
- **Severity:** Minor
- **Where:** Step 3, `time.time()` in the CLI
- **What:** The project takes time from the store's injectable clock. The plan adds a second time source in the CLI. Having the service read `self.store.clock()` would follow the existing pattern, though the test clock advances on each read.
- **Evidence:** `store.py:14-16`. `architecture.md:68-69` says "Timestamps and due times are floats from the store's clock, never from the caller".

### 10
- **Severity:** Minor
- **Where:** Step 5 and the test plan, `python -m ticketdesk.cli`
- **What:** There is no `python` command on this machine. The tests should use `sys.executable`.
- **Evidence:** `which python` prints "python not found". The `Makefile` and `AGENTS.md:103` use `python3`.

### 11
- **Severity:** Minor
- **Where:** Step 6
- **What:** The doc update list misses statements that the change makes stale.
- **Evidence:**
  - `guidelines.md:10-11` says "The CLI has no tests today".
  - `AGENTS.md:47` describes `tests/` as suites "for the service and the store".

### 12
- **Severity:** Minor
- **Where:** Step 8
- **What:** The first commit is "the specs and the service rule", while the CLI specs are cited by the second. If all step 1 edits land first, the specs describe CLI behaviour that doesn't exist yet.
- **Evidence:** Step 8, first and second bullets.

**Checks run:** `make test` passed 7 tests. I skipped `make lint` because it writes bytecode into the repo. The other line citations I checked matched.

## PARAPHRASE

**The proposal:** "Overdue" would be computed when a command reads the tickets, never stored or logged, and would apply to any non-closed ticket past its due time. `list` keeps its order and shows `OVERDUE` in place of the state. A new `overdue` command prints only those tickets, oldest due first, in the same line format. The work also covers spec and doc updates (after your sign-off), service tests and the first CLI tests.

**The existing system, from the document alone:** A local CLI runs one command per invocation and rebuilds tickets by replaying an append-only event log with `created`, `assigned` and `closed` events. Each replayed ticket has a creation time, priority, state and due time (hours per priority from an SLA table). The CLI formats output, the service holds the rules, `list` sorts by ID, and the CLI has no tests.

**What I can't paraphrase:** how `OVERDUE_HOURS` relates to the existing SLA table. The document never states the current hours or says why a second table is needed, while also saying the SLA table stays untouched.