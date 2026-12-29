**Verdict: do not sign off yet.** The spec table in step 1 is sound, but step 2's code contradicts it in three places, so the plan as written ships a wrong `overdue`. The prose and the code in this plan appear to have been written by two people who never met.

## FINDINGS

**1. Blocker: the overdue rule uses a second hours table with the wrong P3 value**
- Where: step 2, `OVERDUE_HOURS = {"P1": 4, "P2": 24, "P3": 48}`; also "Duplicate logic" in the codebase sweep.
- What: P3 is due after 72 h, not 48 h, so P3 tickets show `OVERDUE` a day early. The rule also ignores `Ticket.due_at`, which the plan's own A1 verifies already exists, and duplicates a table the architecture keeps in one place.
- Evidence: `ticketdesk/sla.py:3` has `"P3": 72`; `tickets.md:44` (TKT-005) says 72; `architecture.md:54-56` says "A separate module keeps the table in one place". Recomputed: a P3 created 60 h ago is not overdue per spec, but step 2's rule returns `True`. No listed test catches it: the e2e script uses 100 h, which is overdue under both tables.

**2. Blocker: `overdue` sorts by creation time, not due time**
- Where: step 2, `key=lambda t: (t.created_at, t.id)`.
- What: the request and the plan's own TKT-015 say due time ascending. Creation order is the same as ID order, so `overdue` would print in ID order.
- Evidence: TKT-015 row in step 1 ("sorted by due time ascending") against the step 2 sort key. `tickets.py:36` already provides `t.due_at`.

**3. Blocker: boundary is `>=` in code but "not overdue at the due time exactly" in the spec**
- Where: step 2, `now >= self.created_at + …`.
- What: the code marks a ticket overdue at the exact due second. TKT-014, open question 3 and the first unit test case all say it is not.
- Evidence: step 1 TKT-014 ("At the due time exactly, it is not overdue") against step 2. Recomputed for a P1 at exactly +4 h: the spec says False, the rule returns True.

**4. Major: CLI-009 is already taken**
- Where: step 1 table "`cli.md` CLI-009 (new)"; step 8; test plan; conventions bullet on `docs/README.md:27-28`.
- What: the new spec must be CLI-010. As written it collides with an existing spec and breaks the stable-ID rule the plan itself cites.
- Evidence: `docs/product-specs/cli.md:58` is `### CLI-009: Ticket ID is an integer`. TKT-014 and TKT-015 are free.

**5. Major: the plan assumes pytest, but the project runs unittest and pytest is not installed**
- Where: step 5 (`tmp_path` fixture), step 7 (`pytest -q`), conventions bullet "[AGENTS.md:22-23, Makefile:1-5] the suite runs under `pytest`".
- What: the cited lines say the opposite. Step 7 cannot run, and a pytest-style `tests/test_cli.py` is silently skipped by `make test`, which is what CI runs.
- Evidence: `AGENTS.md:22` says "Tests | `unittest`, `make test`"; `Makefile:3` runs `python3 -m unittest discover -s tests -q`; `ci.yml:12` runs `make test`. `python3 -m pytest` fails with "No module named pytest" on both 3.15.3 and 3.12.16. A `def test_x(tmp_path)` file under unittest discovery in a temp dir gave "Ran 0 tests". Adding pytest also conflicts with `architecture.md:76` (no dependencies); existing tests use `tempfile.TemporaryDirectory` (`tests/test_tickets.py:19`).

**6. Major: A4's example is wrong, and a test is built on it**
- Where: A4 / E3 in "Assumptions validated"; unit test case "P1 created later before P3 created earlier, matching E3".
- What: the E3 tickets sort `[1, 2]` by due time, not `[2, 1]`. A test asserting `[2, 1]` would fail against a correct implementation.
- Evidence: the P3 created 80 h ago is due at −8 h; the P1 created 6 h ago is due at −2 h. Ascending gives `[1, 2]` under the real table, the plan's 48 h table, and the plan's `created_at` key. The assumption itself holds for other inputs, such as a P3 created 80 h ago and a P1 created 20 h ago.

**7. Minor: false statement about today's argparse behaviour**
- Where: step 3, "Today a missing subcommand also reaches that branch, because the subparsers are not marked required."
- What: the subparsers are marked required, and the plan's own A7 says a missing command exits 2. The `else` to `elif` change is still harmless.
- Evidence: `cli.py:14` has `add_subparsers(dest="cmd", required=True)`. Running `python3 -m ticketdesk.cli --log …` with no command prints "the following arguments are required: cmd" and exits 2.

**8. Minor: experiment evidence is missing and A6 does not match the design**
- Where: A3 to A8, citing `scratch/exp1_crafted_log.py` and `scratch/exp2_clock_and_argparse.py`.
- What: neither script exists, so the evidence cannot be reproduced. A6 reports `[]` at the due time, which step 2's `>=` would not produce. Setting `clk.now = due_at - 1` only matters if the service reads the store's clock, yet the plan passes `now` explicitly; that is my inference.
- Evidence: `ls scratch` gives "No such file or directory". I confirmed A3's two strings, the baseline (lint passes, 7 tests OK), and exit 2 for no command and `bogus` on today's four subcommands. The fifth subparser, the crafted-log run and the 3.12 re-run remain unreproduced.

**9. Minor: the CLI becomes a second time source, not checked against the architecture**
- Where: approach summary and step 3 (`now = time.time()` in `cli.py`).
- What: the project's one clock seam is the store's injectable clock. The plan neither uses it nor says why not, though `guidelines.md:26-28` asks for that cross-check. It may be a fine choice; it is an undisclosed one.
- Evidence: `store.py:14` has `clock=time.time`; `architecture.md:68-69` says "Timestamps and due times are floats from the store's clock, never from the caller".

**10. Minor: step 6 misses stale doc lines**
- Where: step 6.
- What: other lines also go stale once CLI tests and `overdue` exist.
- Evidence: `guidelines.md:10-11` ("The CLI has no tests today"); `AGENTS.md:47` ("unittest suites for the service and the store"); the summaries at `AGENTS.md:82,84` and `product-specs/README.md:80,82` list "listing" and "subcommands" without overdue.

**11. Minor: commit split leaves spec and code out of step**
- Where: step 8.
- What: commit 1 lands all six spec changes, including CLI-001 "five subcommands", while the CLI code arrives in commit 2. Commit 2 cites CLI spec IDs whose text landed in commit 1.
- Evidence: step 8 bullets 1 and 2 against `guidelines.md:85` ("One logical change per commit").

**12. Minor: `python` is not a command on this machine**
- Where: step 5, "runs `python -m ticketdesk.cli`".
- What: the subprocess call should use `sys.executable`.
- Evidence: `which python` gives "python not found"; the Makefile uses `python3`.

All other file and line citations checked out, as did the count of six spec changes and the e2e script's expected output.

## PARAPHRASE

**What the document proposes.** Overdue is computed at read time from the current time and the ticket's due time; it is never stored as a state or an event. `list` keeps its order and line shape but prints `OVERDUE` in the state column for non-closed tickets past due. A new `overdue` subcommand prints the same lines, filtered to overdue tickets and sorted by due time, then ID. The rule lives in `tickets.py`, the CLI reads the clock once and picks the label, and work starts only after sign-off on six spec edits. It adds unit tests, a first CLI test suite by subprocess, and doc updates.

**How the existing system works, per the document alone.** A three-layer CLI tool: `cli.py` parses one command per invocation, `TicketService` in `tickets.py` rebuilds tickets by replaying an append-only log from `store.py`, and an SLA table gives hours per priority. Each replayed ticket carries a creation time, priority and due time, and has one of three states: open, assigned or closed. `list` prints one line per ticket in ID order with the state padded to 8 characters, and appends nothing. There are 7 tests, none for the CLI, and CI runs on Python 3.12.

**Parts I cannot paraphrase from the document alone:**
- **Missing subcommand.** Step 3 says it falls into `list`; A7 says it exits 2.
- **Test runner.** The conventions section says pytest; the baseline line says `make test`.
- **P3 hours.** The document never states the existing SLA values, so its 48 cannot be checked against anything inside it.
- **Step 2 as a whole.** Its code and step 1's spec text describe different rules for the table, the boundary and the sort.