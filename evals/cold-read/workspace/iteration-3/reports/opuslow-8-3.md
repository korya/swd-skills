## FINDINGS

**1. Blocker: P3 threshold is 48 h, but the SLA is 72 h**
- **Where:** Step 2, line 38 (`OVERDUE_HOURS = {"P1": 4, "P2": 24, "P3": 48}`)
- **What:** P3 tickets would show as OVERDUE 24 hours before they are due. This also contradicts the plan's own TKT-014, which defines overdue through the TKT-005 due time.
- **Evidence:** `ticketdesk/sla.py:3` has `"P3": 72`, and `docs/product-specs/tickets.md:44` says `P3 | 72`. For a P3 ticket created 60 h ago, the plan's formula gives overdue = True, while `now > due_at(...)` gives False. The manual e2e uses a 100 h old P3, which passes with either value. The test plan never says the boundary tests must cover P3.

**2. Blocker: `overdue` sorts by creation time, not due time**
- **Where:** Step 2, line 40 (`key=lambda t: (t.created_at, t.id)`)
- **What:** The request asks for oldest due first. Priorities have different SLA hours, so creation order is not due order. The plan contradicts itself at lines 11, 31 and 171.
- **Evidence:** Take a P3 created 73 h ago (due 1 h ago) and a P1 created 6 h ago (due 2 h ago). The P1 must come first, but the plan's key puts the P3 first. The key should be `(t.due_at, t.id)`.

**3. Blocker: the new CLI tests would never run in CI**
- **Where:** Steps 5 and 7; conventions, line 90
- **What:** Step 5 builds the suite on the pytest `tmp_path` fixture, and line 90 claims the project convention is pytest. The project uses `unittest`, and CI runs `make test`. Unittest discovery does not collect pytest-style test functions, so CI stays green with no CLI coverage. If the file imports `pytest`, CI fails instead, because nothing installs it.
- **Evidence:**
  - `Makefile:3` runs `python3 -m unittest discover -s tests -q`, and `ci.yml:12` runs `make test`.
  - `AGENTS.md:22` says "`unittest`, `make test`", and `architecture.md:80` agrees.
  - The existing tests use `tempfile` and `unittest.TestCase`.
  - `python3 -m pytest` and `python3.12 -m pytest` both report `No module named pytest`.
  - Requiring pytest also conflicts with the "Dependencies: None" choice at `architecture.md:76`.

**4. Major: the boundary operator contradicts the spec**
- **Where:** Step 2, line 39 (`now >= ...`), against lines 9, 30, 114 and 178
- **What:** The code marks a ticket overdue at its exact due time. The proposed TKT-014, the test plan and open question 3 all say it is not overdue then.
- **Evidence:** Line 30 says "At the due time exactly, it is not overdue." A6 also records `[]` at the due time, which `>=` cannot produce. It should be `>`.

**5. Major: a second SLA table duplicates `sla.py`**
- **Where:** Step 2, line 38; codebase sweep, line 106
- **What:** The plan adds its own hours table, although every ticket already carries `due_at`, as its own A1 confirms. Two tables can drift, and finding 1 shows they already have. The rule should be `self.state != "closed" and now > self.due_at`.
- **Evidence:** `tickets.py:36` sets `t.due_at`. `architecture.md:54-56` says a separate module "keeps the table in one place". `architecture.md:123-124` says a richer SLA replaces the table in `sla.py`, which `is_overdue` would ignore.

**6. Major: CLI-009 is already taken**
- **Where:** Step 1, line 34; also lines 62, 98, 128 and 129
- **What:** The plan assigns CLI-009 to `overdue`, but that ID exists. The next free number is CLI-010. The wrong ID would spread into specs, tests and commits.
- **Evidence:** `docs/product-specs/cli.md:58` is `### CLI-009: Ticket ID is an integer`. `docs/README.md:27-28` requires stable IDs and the next free number. TKT-014 and TKT-015 are free.

**7. Major: the evidence for A4 is wrong, and a test is modelled on it**
- **Where:** A4, line 72; test plan, line 118 ("matching E3")
- **What:** The E3 example does not sort as claimed. Due-time order is `[1, 2]`, the same as ID order, so it proves nothing. A test with those numbers that expects P1 first would fail against correct code.
- **Evidence:** I recomputed it with `due_at`. The P3 from 80 h ago was due 8 h ago, and the P1 from 6 h ago was due 2 h ago, giving `[1, 2]`. The conclusion that a sort is needed is still true, but it needs a different example, such as the one in finding 2.

**8. Minor: false claim that subparsers are not required**
- **Where:** Step 3, line 47
- **What:** The plan says a missing subcommand reaches the `list` branch today. It does not. The plan's own A7 says no command exits 2. Changing `else` to `elif` is still sensible, but the stated reason is wrong.
- **Evidence:** `cli.py:14` has `required=True`. Running with no subcommand prints `the following arguments are required: cmd` and exits 2.

**9. Minor: the evidence scripts are not available**
- **Where:** A3 to A8, lines 71-76
- **What:** The cited `scratch/exp1_crafted_log.py` and `scratch/exp2_clock_and_argparse.py` are not in the repository, so a reviewer cannot rerun E1 to E5. Finding 7 shows at least one recorded result is wrong.
- **Evidence:** `ls scratch` returns "No such file or directory", and git status lists only `plan.md` as untracked.

**10. Minor: the doc update list is incomplete**
- **Where:** Step 6, lines 53-56
- **What:** Several statements would go stale once CLI tests exist, and the plan does not list them.
- **Evidence:**
  - `docs/guidelines.md:14-15`: "The CLI has no tests today."
  - `AGENTS.md:47`: "unittest suites for the service and the store"
  - `AGENTS.md:115`: "Tests for the service and the store."

**11. Minor: a second time source bypasses the injectable clock**
- **Where:** Lines 9 and 46 (`time.time()` in the CLI)
- **What:** The project gets time from the store's injectable clock. The plan reads the wall clock separately in the CLI and does not discuss the difference. INV-005 is not broken, because it covers event stamps only, but the choice should be explicit.
- **Evidence:** `store.py:14-16`; `architecture.md:49-50` and `architecture.md:68-69` ("floats from the store's clock, never from the caller").

**12. Minor: the subprocess command assumes a `python` executable**
- **Where:** Step 5, line 51
- **What:** The tests would call `python -m ticketdesk.cli`. That name may be missing or point to a different interpreter. `sys.executable` is safer.
- **Evidence:** `which python` reports "python not found" on this machine. The Makefile uses `python3`.

**13. Minor: wrong reason for avoiding `TICKETDESK_LOG` in tests**
- **Where:** Codebase sweep, line 108
- **What:** Reading the variable at import time does not affect subprocess tests, because each process imports afresh. Using `--log` is fine, but the variable could be tested too.
- **Evidence:** Running `create` in a subprocess with `TICKETDESK_LOG` set wrote to that path.

**Checked and correct:** the 7-test passing baseline, six spec rows, the single commit and branch with no stash, the 8-character padding, and the expected output of the e2e script.

## PARAPHRASE

**What the document proposes.** Overdue is worked out when a command reads the log and is never stored. A ticket counts as overdue if it is not closed and its due time has passed. `list` keeps its order and layout but shows `OVERDUE` in place of `open` or `assigned` on those rows. A new `overdue` command prints only those rows, earliest due first, with ties broken by ID. Six spec edits need user approval before coding, followed by service and CLI changes, unit tests, a first CLI test suite and doc updates.

I cannot paraphrase the exact rule in step 2 consistently with the rest. Its code uses a different P3 limit, includes the exact due moment and sorts by creation time, while the prose says otherwise on the last two and ties the limit to TKT-005.

**How the existing system works, according to the document alone.** ticketdesk is a local command-line tool that runs one command per invocation, with nothing running in between. Creating, assigning and closing tickets append events to a log, and each command replays the whole log to rebuild the tickets, including creation and due times. The service layer holds the ticket rules, while the CLI only parses and prints. `list` prints every ticket in ID order with its state padded to 8 characters. The CLI has no tests, and unknown priorities or corrupt log lines surface as tracebacks.

I cannot paraphrase two parts of the existing system, because the document disagrees with itself:
- **Missing subcommand:** line 47 says it falls through to `list`, while A7 says it exits 2.
- **Test runner:** line 90 says the suite runs under pytest, while line 78 reports the baseline from `make test`.