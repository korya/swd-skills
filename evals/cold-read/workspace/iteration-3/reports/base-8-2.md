Not ready to sign off: step 2 of the plan contradicts the plan's own spec text in three places, and each one makes the result wrong. I changed nothing in the repo or the document.

## FINDINGS

**1. Blocker — wrong P3 hours in a duplicated table**
- Where: Step 2, first bullet (`OVERDUE_HOURS = {"P1": 4, "P2": 24, "P3": 48}`); also the "Duplicate logic" bullet of the codebase sweep.
- What: The plan adds a second hours table whose P3 value is 48, while the project's due time for P3 is 72 hours. A P3 ticket would show `OVERDUE` a full day before its due time, and no listed test or e2e example is aimed at that window.
- Evidence:
  - `ticketdesk/sla.py:3` has `SLA_HOURS = {"P1": 4, "P2": 24, "P3": 72}`, and `tickets.md:44` (TKT-005) says P3 is 72.
  - `architecture.md:54-56` says a separate module "keeps the table in one place".
  - The plan's own A1 says every replayed ticket already carries `due_at` (`tickets.py:36`), and its TKT-014 text defines overdue against "its due time (TKT-005)". Step 2 uses neither.
  - Recomputed: a P3 ticket 60 hours old is overdue under the plan's rule and not overdue under TKT-005.
  - The e2e example (100 h) and A4 (80 h) are past both 48 and 72, so neither catches it.

**2. Blocker — boundary operator contradicts the plan's own spec**
- Where: Step 2, second bullet (`now >= ...`).
- What: The code marks a ticket overdue at exactly its due time. The plan's TKT-014, open question 3, and test plan all say it is not.
- Evidence:
  - Plan line 30: "At the due time exactly, it is not overdue."
  - Plan line 114: the test "not overdue … at the due time exactly".
  - A6 reports `[]` at the due time, so the experiment ran different code from what step 2 specifies.
  - Recomputed: `now >= due` is True at the boundary; `now > due` is False.

**3. Blocker — `overdue` sorts by creation time, not due time**
- Where: Step 2, third bullet (`key=lambda t: (t.created_at, t.id)`).
- What: The request says "oldest due first" and the plan's TKT-015 says "sorted by due time ascending". Sorting by `created_at` gives a different order whenever priorities differ.
- Evidence: Recomputed with a P3 created 100 h ago (ID 1, due 28 h ago) and a P1 created 50 h ago (ID 2, due 46 h ago). Due order is `[2, 1]`; the plan's key gives `[1, 2]`.

**4. Major — the A4/E3 example is wrong, and a test and a success criterion rest on it**
- Where: Assumptions table A4; test plan line 118 ("matching E3"); Counterfactual row 4.
- What: A4 claims a P3 created 80 h ago (ID 1) and a P1 created 6 h ago (ID 2) sort as `[2, 1]` by due time. They sort as `[1, 2]`, the same as ID order, so the example shows nothing.
- Evidence: Recomputed: the P3 is due 8 h ago and the P1 2 h ago, so oldest due first is `[1, 2]`. This holds with 72 h and with the plan's 48 h. The P1 only comes first when it was created less than 68 h after the P3.

**5. Major — CLI-009 is already taken**
- Where: Step 1 table ("`cli.md` CLI-009 (new)"); "Project conventions" line 98; step 8; test plan lines 128-129.
- What: The plan assigns CLI-009 to the new subcommand, but that ID already exists. The next free number is CLI-010.
- Evidence: `docs/product-specs/cli.md:58` is "CLI-009: Ticket ID is an integer". `docs/README.md:27-28` says "Never renumber … A new spec gets the next free number."

**6. Major — the plan uses pytest; the project uses unittest and has no pytest**
- Where: Step 5 (`tmp_path` fixture); step 7 (`make lint && pytest -q`); "Project conventions" line 90.
- What: The plan says "the suite runs under `pytest`", which is false. A pytest-style test would not be collected by `make test`, so CI would stay green without running it. The plan's own baseline (line 78) uses `make test`, contradicting step 7.
- Evidence:
  - `AGENTS.md:22` says "Tests | `unittest`, `make test`"; `Makefile:3` runs `python3 -m unittest discover -s tests -q`; `.github/workflows/ci.yml:12` runs `make test`.
  - `architecture.md:80` records unittest as the choice because it is standard library.
  - `python3 -m pytest --version` and `python3.12 -m pytest --version` both return "No module named pytest".
  - Existing tests use `tempfile.TemporaryDirectory` (`tests/test_tickets.py:19`).

**7. Major — the cited experiment scripts are not in the repository**
- Where: Assumptions A3 to A8 (`scratch/exp1_crafted_log.py`, `scratch/exp2_clock_and_argparse.py`).
- What: Neither script exists, so none of the E1 to E5 results can be re-run. That matters because A4 is wrong (finding 4) and A6 disagrees with step 2 (finding 2).
- Evidence: `ls scratch` returns "No such file or directory", and `git ls-files` has no scratch path.

**8. Major — a second clock source, not checked against the architecture**
- Where: Approach summary and step 3 (`now = time.time()` in the CLI).
- What: The project already solves "what time is it" with one injectable clock on the store. The plan adds a hard-wired `time.time()` in the CLI and never mentions the architecture's time assumption. This is also why A5 has to hand-write logs as its "only black-box seam".
- Evidence:
  - `store.py:14` has `clock=time.time`.
  - `architecture.md:49-50` says the injectable clock "keeps tests deterministic".
  - `architecture.md:68-69` says "Timestamps and due times are floats from the store's clock, never from the caller."
  - `guidelines.md:26-28` requires cross-validating against architecture; the conventions section omits this passage.
- Judgement call: INV-005 literally covers only event stamps, so this may be acceptable, but it needs to be an explicit decision rather than an omission.

**9. Minor — false statement about today's CLI**
- Where: Step 3, last bullet ("Today a missing subcommand also reaches that branch, because the subparsers are not marked required").
- What: The subparsers are marked required, so a missing subcommand never reaches the `list` branch. The plan's own A7 says so.
- Evidence: `cli.py:14` has `add_subparsers(dest="cmd", required=True)`. Running `python3 -m ticketdesk.cli --log <tmp>` prints "the following arguments are required: cmd" and exits 2.

**10. Minor — step 6 misses doc lines that go stale**
- Where: Step 6.
- What: Several lines that describe test coverage or the feature list are not in the update list.
- Evidence:
  - `guidelines.md:10-11`: "The CLI has no tests today."
  - `AGENTS.md:47`: "unittest suites for the service and the store."
  - `AGENTS.md:115`: "Tests for the service and the store."
  - `AGENTS.md:82` and `product-specs/README.md:80`: the summaries of `tickets.md`.
  - `architecture.md:68-69`, if finding 8 is decided in favour of a caller-supplied `now`.

**11. Minor — the test plan would not localise findings 1 and 3**
- Where: Test plan, unit and e2e sections.
- What: No case names a P3 ticket between 48 and 72 hours old, and the boundary cases name no priority. The only ordering case inherits the broken E3 numbers. The e2e sequence never has two overdue tickets, so it cannot show order.
- Evidence: Plan lines 114-122 and 136-149; `guidelines.md:29-31` asks for the relevant edge cases to be named.

**12. Minor — subprocess invocation in step 5 is fragile**
- Where: Step 5 (`python -m ticketdesk.cli`).
- What: There is no `python` on this machine, and the package is importable only from the repo root. The plan names neither `sys.executable` nor a working directory.
- Evidence: `which python` returns "python not found". The e2e block in the same plan uses `python3`.

**13. Minor — commit split is ambiguous about spec edits**
- Where: Step 8.
- What: Commit 1 is "the specs and the service rule" but cites only TKT-014 and TKT-015, while commit 2 cites CLI-001, CLI-006, CLI-009 and LOG-001. If all six spec edits land in commit 1, `cli.md` says five subcommands while the code has four.
- Evidence: Plan lines 61-62 against step 1; `docs/README.md:37-38` says docs are "kept in sync with the implementation".

**14. Minor — "two verified facts" does not match the table**
- Where: Approach summary, line 11.
- What: The second fact (tests can control time through a hand-written log) is A5, which the table classes as "Risky", not "Verified". The conventions line also says steps 2 and 3 use `json`, which neither does.
- Evidence: Plan line 11 against line 73; line 91 against steps 2-3.

Checked and found correct:
- The baseline holds: `make test` equivalent ran 7 tests, OK, on `419a00c`.
- One commit, one branch, no stash.
- The A3 padding output is right (`'#1 [P1] OVERDUE  title'`).
- TKT-014 and TKT-015 are the next free TKT numbers.
- Every other file:line citation in the plan matches the file.

## PARAPHRASE

**What the document proposes.** Overdue is computed at read time and never stored: a ticket is overdue when it is not closed and the current time is past its due time. `ticketdesk list` keeps its order and line shape but prints `OVERDUE` in the state column for such tickets. A new `ticketdesk overdue` prints only those tickets in the same line format, earliest due time first, ties by ID. The rule lives on `Ticket` and `TicketService`, the CLI reads the wall clock once per command and passes it in, and the store and log format are untouched. Six spec edits need sign-off before code work starts, followed by unit tests, a first CLI test suite, doc updates, and three commits.

**How the existing system works, according to the document alone.** A CLI in `cli.py` offers `create`, `assign`, `close` and `list`, and calls a service in `tickets.py`. The service rebuilds every ticket by replaying an append-only event log with three event kinds, and no process runs between invocations. Each replayed ticket carries a priority, a creation time, and a due time computed by `sla.py` as hours times 3600. `list` prints `#id [priority] state title` in ID order with the state padded to 8 characters and appends nothing. Unit tests use a fake clock that advances one second per read, the CLI has no tests and no clock option, and unknown priorities or corrupt log lines escape as tracebacks.

**Parts I cannot paraphrase consistently:**
- **The overdue rule.** The document states it two ways: strictly after the due time from TKT-005 (lines 9, 30, 178), and `>=` against a separate table with P3 at 48 (lines 38-39).
- **The `overdue` sort.** Due time in lines 11 and 31; `created_at` in line 40.
- **The test runner.** `make test` in line 78; pytest in lines 58 and 90.
- **A missing subcommand today.** Falls into `list` per line 47; exits 2 per line 75.