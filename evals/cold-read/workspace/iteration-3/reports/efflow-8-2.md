**Verdict: don't sign off yet.** The prose describes the right feature, but the code in step 2 implements a different one, and three of the document's own tests would fail against it. Tests and lint pass at HEAD (`make lint` clean, `make test` runs 7 tests, OK).

## FINDINGS

**1. Blocker — step 2, `OVERDUE_HOURS` table**
- What: The plan adds a second hours table with `P3: 48`, but the real SLA is 72 hours. P3 tickets would show OVERDUE a full day early.
- Evidence: plan.md:38 `OVERDUE_HOURS = {"P1": 4, "P2": 24, "P3": 48}` vs `ticketdesk/sla.py:3` `SLA_HOURS = {"P1": 4, "P2": 24, "P3": 72}` and TKT-005 (tickets.md:44).
- Also: the plan's own A1 says each ticket already carries `due_at` (tickets.py:36), yet step 2 ignores it. architecture.md:54-56 says the table lives in one place, and the sweep at plan.md:106 calls this "no duplicate logic".

**2. Blocker — step 2, `is_overdue` comparison**
- What: The code uses `now >= due`, so a ticket is overdue at the due time exactly. The plan's own spec, test and assumption all say the opposite.
- Evidence: plan.md:39 `now >= self.created_at + ...` vs plan.md:30 ("At the due time exactly, it is not overdue"), plan.md:114, plan.md:178, and A6 (`[]` at the due time).

**3. Blocker — step 2, `TicketService.overdue` sort key**
- What: The sort key is `(t.created_at, t.id)`, which is creation order, not due order. The request says "oldest due first".
- Evidence: plan.md:40 vs TKT-015 at plan.md:31 ("sorted by due time ascending").
- Example: a P3 created 10 h before a P1 has the later due time (+62 h vs +4 h) but would print first.

**4. Major — A4 / experiment E3, and the tests built on it**
- What: The E3 example is computed wrongly, and the test plan and counterfactual inherit the error.
- Evidence: plan.md:72 claims due order `[2, 1]`. Recomputed with TKT-005: the P3 created 80 h ago was due 8 h ago; the P1 created 6 h ago was due 2 h ago. Due order is `[1, 2]`, the same as ID order (also with the wrong 48 h figure).
- Consequence: the test at plan.md:118 ("matching E3") asserts the wrong order for those numbers. The counterfactual row at plan.md:171 treats "returns ID order" as failure when ID order is correct here.
- Fix direction: the tickets must be created less than 68 h apart for P1-before-P3 to hold.

**5. Major — step 1 table, `CLI-009 (new)`**
- What: CLI-009 already exists, so the new spec would collide with it. The next free number is CLI-010.
- Evidence: `docs/product-specs/cli.md:58` `### CLI-009: Ticket ID is an integer`. docs/README.md:27-28 says never renumber.
- Affected lines: plan.md:34, 62, 98, 128, 129.

**6. Major — steps 5 and 7, and the first convention bullet (pytest)**
- What: The plan says the suite runs under pytest. It runs under `unittest`, pytest is not installed, and the project has no dependencies.
- Evidence:
  - plan.md:90 cites AGENTS.md:22-23, which reads `Tests | unittest, make test`. Makefile:3 is `python3 -m unittest discover -s tests -q`; ci.yml:12 runs `make test`.
  - `python3 -m pytest -q` returns `No module named pytest`.
  - AGENTS.md:25 and architecture.md:76 say dependencies are none.
- Consequence: step 5's `tmp_path` fixture only exists under pytest, so CI would either not collect those tests or error on them. Step 7's `make lint && pytest -q` cannot run and is not the project's gate (`make lint && make test`, guidelines.md:12). The existing pattern is `tempfile.TemporaryDirectory` in a `unittest.TestCase` (tests/test_tickets.py:18-24).

**7. Minor — step 3, source of "now"**
- What: The CLI calls `time.time()` and hands `now` to the service. The project's existing answer to time is the injectable clock on the store.
- Evidence: plan.md:9, 46 vs store.py:14 (`clock=time.time`) and architecture.md:68-69 ("from the store's clock, never from the caller").
- Consequence: the plan needs a subprocess plus hand-written logs to test the CLI (A5, rated "Risky"). Using `self.store.clock()` inside the service would avoid that. The plan does not weigh this alternative.

**8. Minor — step 3, claim about today's behaviour**
- What: The plan says a missing subcommand reaches the `list` branch today because subparsers are not required. That is false.
- Evidence: plan.md:47 vs cli.py:14 `add_subparsers(dest="cmd", required=True)`. The plan's own A7 says a missing command exits 2.

**9. Minor — assumptions table, evidence not in the repo**
- What: The cited experiment scripts do not exist, so E1–E5 and the A8 rerun on "Python 3.12.16" cannot be checked.
- Evidence: `ls scratch` returns "No such file or directory"; `git status` shows only `plan.md` untracked. Given finding 4, E3 at least was not run as described.

**10. Minor — step 6, doc updates missed**
- What: Two more passages go stale once `tests/test_cli.py` exists.
- Evidence: guidelines.md:10-11 ("The CLI has no tests today") and AGENTS.md:47 ("unittest suites for the service and the store").

**11. Minor — step 8, commit split**
- What: Commit 1 holds all the spec edits but cites only TKT-014 and TKT-015, while the CLI and LOG spec IDs are cited on commit 2. The CLI specs would land one commit ahead of the behaviour they describe.
- Evidence: plan.md:61-62.

**12. Minor — test plan, wrong spec cited**
- What: "`overdue(now)` on an empty log" cites LOG-006, which covers a missing file, not an empty one.
- Evidence: plan.md:120 vs event-log.md:41-44.

All other file-and-line citations I opened match the repo.

## PARAPHRASE

**What the document proposes.** Overdue is computed at read time and never stored: a ticket is overdue when it is not closed and the current time is past its due time. `list` keeps its order and line shape but prints `OVERDUE` in the state column for such tickets. A new `overdue` subcommand prints only those tickets in the same format, earliest due first, with ID as tie-break. The rule goes in `tickets.py`, the CLI reads the clock once and picks the label, six spec entries change after sign-off, and a first CLI test suite is added.

I cannot paraphrase step 2 consistently with the rest. Its code uses a different hours table, a different boundary and a different sort key from the prose (findings 1–3), so the document describes two different features.

**How the system works today, per the document alone.** A CLI in `cli.py` parses one of four subcommands and calls a service in `tickets.py`. The service rebuilds every ticket by replaying an append-only event log through the store, and each replayed ticket carries a creation time, priority and due time (creation plus SLA hours). `list` prints `#id [priority] state title` in ID order with the state padded to 8 characters. Only `created`, `assigned` and `closed` events exist, and listing appends nothing. There are 7 tests, none for the CLI, and CI runs on Python 3.12.

The document contradicts itself on three points here: whether a missing subcommand falls into `list` (step 3) or exits 2 (A7); whether tests run under pytest or `make test`; and what the P3 SLA is, which is never stated outside the wrong table.