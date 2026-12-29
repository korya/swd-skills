FINDINGS

**1. Blocker: a second SLA table, with the wrong P3 value**
- **Where:** Step 2, `OVERDUE_HOURS = {"P1": 4, "P2": 24, "P3": 48}`.
- **What:** P3 is due at 72 h, so P3 tickets would show `OVERDUE` a full day early. The table also duplicates `sla.py`, although `Ticket.due_at` is already computed and A1 says so. Use `now > self.due_at`.
- **Evidence:** `ticketdesk/sla.py:3` and `tickets.md` TKT-005 both say `P3` = 72. `tickets.py:36` sets `due_at`. `architecture.md:54-55` keeps the hours in one place. No planned test uses a P3 aged 48-72 h (the e2e uses 100 h), so this would ship unnoticed.

**2. Blocker: `overdue` sorts by creation time, not due time**
- **Where:** Step 2, `key=lambda t: (t.created_at, t.id)`.
- **What:** The request says oldest due first. Creation order differs from due order across priorities. The key should be `(t.due_at, t.id)`.
- **Evidence:** A P3 created at hour 0 is due at hour 72. A P1 created at hour 10 is due at hour 14, so it should list first, but the plan lists it second. This contradicts the plan's own TKT-015, "sorted by due time ascending".

**3. Blocker: the boundary is inverted**
- **Where:** Step 2, `now >= self.created_at + ...`.
- **What:** `>=` makes a ticket overdue at its due time exactly. It should be `>`.
- **Evidence:** TKT-014 (step 1) says "At the due time exactly, it is not overdue". Open question 3 and the first unit test say the same. A6 reports `[]` at the due time, which this code would not produce.

**4. Major: the new CLI tests would not run in `make test` or CI**
- **Where:** Step 5, step 7, and the first "Project conventions" bullet.
- **What:** The project uses `unittest`, not `pytest`. A pytest-style `tmp_path` test function is not collected by `unittest discover`, so the suite stays green while running none of the CLI tests. Write a `unittest.TestCase` with `tempfile.TemporaryDirectory`, as the existing tests do.
- **Evidence:** `Makefile:3` is `python3 -m unittest discover -s tests -q`. `AGENTS.md:22` says `unittest`, and `architecture.md:80` agrees. CI runs `make test` and installs no pytest. Here `which pytest` prints "pytest not found", so step 7's `pytest -q` fails too.

**5. Major: `CLI-009` is already taken**
- **Where:** Step 1 table, step 8, test plan, "Project conventions".
- **What:** The plan creates "CLI-009 (new)", which would give two specs one ID. The next free number is CLI-010.
- **Evidence:** `cli.md:58` reads `### CLI-009: Ticket ID is an integer`.

**6. Major: A4's experiment result is wrong**
- **Where:** A4, and the unit test "P1 before P3, matching E3".
- **What:** A P3 created 80 h ago is due 8 h ago. A P1 created 6 h ago is due 2 h ago. Due order is therefore `[1, 2]`, the same as ID order, not `[2, 1]`.
- **Evidence:** `due_at()` returns -8 h and -2 h for these two. A test built on this example would not separate a due-time sort from an ID sort, or would assert the wrong order. It needs something like a P3 created 80 h ago (due 8 h ago) and a P1 created 20 h ago (due 16 h ago), which sorts `[2, 1]`.

**7. Minor: the cited experiments are not in the repository**
- **Where:** A3, A6, A8 (and E1, E5 by label).
- **What:** `scratch/exp1_crafted_log.py` and `scratch/exp2_clock_and_argparse.py` do not exist, so their "confirmed" results cannot be checked. Two of the reported results (A4, A6) conflict with the arithmetic or the planned code.
- **Evidence:** `ls scratch` gives "No such file or directory".

**8. Minor: false claim about a missing subcommand**
- **Where:** Step 3, last bullet.
- **What:** A missing subcommand does not reach the `list` branch today, because the subparsers are required. The change to `elif` is harmless, but its second reason is wrong, and it contradicts A7.
- **Evidence:** `cli.py:14` has `required=True`. Running with no subcommand prints "the following arguments are required: cmd" and exits 2.

**9. Minor: the doc updates miss stale statements**
- **Where:** Step 6.
- **What:** `guidelines.md:10-11` still says "The CLI has no tests today" and is not listed. `AGENTS.md:47` describes `tests/` as "suites for the service and the store" and is not listed either.
- **Evidence:** Those lines.

**10. Minor: the clock is read outside the project's clock seam**
- **Where:** Approach summary and step 3, `time.time()` in the CLI.
- **What:** The project injects time through `EventStore(clock=...)`. The plan adds a second, uninjectable source, so CLI output cannot be driven by a fake clock. Having the service default `now` to `self.store.clock()` would match the existing pattern.
- **Evidence:** `store.py:14-16` and `architecture.md:68-69`. INV-005 itself covers only event stamps, so this is not an invariant breach.

**11. Minor: the commit split puts CLI specs ahead of the CLI**
- **Where:** Steps 1 and 8.
- **What:** Commit 1 takes "the specs", while commit 2 cites CLI-001, CLI-006, CLI-009 and LOG-001. Either commit 1 documents a command that does not exist yet, or the split needs to say which specs go where.
- **Evidence:** The two bullets under step 8.

**12. Minor: `python` in the subprocess tests**
- **Where:** Step 5, `python -m ticketdesk.cli`.
- **What:** The project calls `python3`. Tests should use `sys.executable`, so the child runs on the same interpreter as the suite.
- **Evidence:** `Makefile:3`, `AGENTS.md:103`.

**Checked and fine:** `make test` runs 7 tests, all passing. There is one commit, one branch and no stash. TKT-014 and TKT-015 are free IDs. `list()` has one caller.

PARAPHRASE

**The proposal.** Overdue is worked out each time tickets are read and is never stored or logged. A ticket qualifies if it is not closed and is past its due time. `list` keeps its order and shows `OVERDUE` in place of the state, and a new `overdue` command shows only those tickets, earliest due first. The work also covers six spec changes (gated on your sign-off), unit tests, a first CLI test suite and doc updates.

**The existing system, according to the document.** ticketdesk is a local CLI that runs one command per invocation and rebuilds tickets by replaying an append-only event log with three event kinds. Each replayed ticket carries its creation time, priority and due time. The CLI holds no rules, and `list` prints every ticket in ID order. Service tests use a fake clock, the CLI has no tests, and the document says the suite runs under `pytest`, which is wrong (finding 4).

**Parts I could not paraphrase consistently:**
- **The overdue rule:** the prose (due time, strictly later, sorted by due) and step 2's code (own table, `>=`, sorted by creation) describe different behaviour. The paraphrase above follows the prose.
- **A4 / E3:** the stated order does not follow from the stated inputs.