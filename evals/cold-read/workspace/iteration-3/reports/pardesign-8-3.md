Review done; nothing in the repo or the document was changed. The plan is not ready to sign off: step 2's code contradicts the plan's own spec text in three places, each of which makes the result wrong.

## FINDINGS

**1. Severity: Blocker**
- **Where:** Step 2, line 38–39 (`OVERDUE_HOURS`), against step 1 TKT-014 and A1.
- **What:** The plan adds a second hours table with `P3: 48`, while the project's SLA says 72, so P3 tickets show `OVERDUE` 24 hours before they are due. The ticket already carries `due_at`, which the plan verifies in A1 and then never uses.
- **Evidence:**
  - `ticketdesk/sla.py:3` has `SLA_HOURS = {"P1": 4, "P2": 24, "P3": 72}`, and `docs/product-specs/tickets.md:44` (TKT-005) says the same.
  - `docs/architecture.md:54-56` says a separate module "keeps the table in one place".
  - Simulating line 39 in memory, a P3 ticket created 60 h ago is overdue per the plan and not past `due_at`.
  - No test in the plan would catch it: the e2e uses 100 h, and the unit cases name no priority for the boundary.

**2. Severity: Blocker**
- **Where:** Step 2, line 39 (`now >= ...`), against TKT-014 (line 30), open question 3 (line 178) and the test plan (line 114).
- **What:** The code marks a ticket overdue at its due time exactly; the spec text, the stated assumption and the planned test all say it is not.
- **Evidence:**
  - Line 39: `now >= self.created_at + ...`.
  - Line 30: "At the due time exactly, it is not overdue."
  - The simulation returns `True` for a P1 ticket at its exact due time, so the plan's own boundary test fails against the plan's own code.

**3. Severity: Blocker**
- **Where:** Step 2, line 40 (sort key), against TKT-015 (line 31) and the request ("oldest due first").
- **What:** `overdue()` sorts by `(t.created_at, t.id)`, not by due time. Creation order is effectively ID order, so the subcommand lists in the order the plan itself says is insufficient (A4).
- **Evidence:**
  - Line 40: `key=lambda t: (t.created_at, t.id)`.
  - Line 31: "sorted by due time ascending, then by ID ascending".
  - Counter-example: P3 created 75 h ago (ID 1, due 3 h ago) and P1 created 10 h ago (ID 2, due 6 h ago). The plan's key gives `[1, 2]`; due-time order is `[2, 1]`.

**4. Severity: Major**
- **Where:** Step 1 table, "`cli.md` CLI-009 (new)", and every later citation of CLI-009 (lines 62, 98, 128, 129).
- **What:** CLI-009 is already taken, so the next free number is CLI-010. Landing as written would overwrite or duplicate a stable ID and mis-trace tests and commits.
- **Evidence:**
  - `docs/product-specs/cli.md:58`: "### CLI-009: Ticket ID is an integer".
  - `docs/README.md:27-28`: "IDs are stable. Never renumber… A new spec gets the next free number."

**5. Severity: Major**
- **Where:** Step 5 (`tmp_path` fixture), step 7 (`pytest -q`), conventions bullet at line 90.
- **What:** The plan builds and runs the new suite on pytest, but the project is unittest-only with no dependencies, and CI runs `make test`. Pytest-style functions are not collected by `unittest discover`, so CI stays green without running the CLI tests. Step 7 also never runs the command CI runs.
- **Evidence:**
  - `AGENTS.md:22` says "Tests | `unittest`, `make test`" and `AGENTS.md:25` says "Dependencies | None"; line 90 cites these lines for the opposite claim.
  - `Makefile:3` runs `python3 -m unittest discover -s tests -q`; `.github/workflows/ci.yml:12` runs `make test`.
  - `python3 -c "import pytest"` gives `ModuleNotFoundError` on this machine.
  - The existing tests use `tempfile.TemporaryDirectory` (`tests/test_tickets.py:19`).

**6. Severity: Major**
- **Where:** Approach summary line 9 and step 3 line 46 (`now = time.time()` in the CLI; `overdue(now)` signature).
- **What:** The plan introduces a second time source in the CLI and has the caller pass time into the service. The project's one existing answer to "what time is it" is the injectable clock on the store. The divergence is not surfaced as an architecture question, and it is why the CLI path can only be tested with hand-written logs (A5, classed "Risky").
- **Evidence:**
  - `docs/architecture.md:68-69`: "Timestamps and due times are floats from the store's clock, never from the caller, see INV-005."
  - `ticketdesk/store.py:14`: `def __init__(self, path, clock=time.time)`.
  - `docs/guidelines.md:26-28` requires surfacing architecture conflicts before implementing.
  - Line 94 claims step 4 "reuses `Clock`", while passing `now` by hand bypasses it.

**7. Severity: Minor**
- **Where:** Step 3, line 47, against A7 (line 75).
- **What:** The claim that "a missing subcommand also reaches that branch, because the subparsers are not marked required" is false, and it contradicts A7 in the same document. The `else` → `elif` change is harmless, but its justification misdescribes the existing system.
- **Evidence:**
  - `ticketdesk/cli.py:14`: `add_subparsers(dest="cmd", required=True)`.
  - Running the CLI with no subcommand prints "the following arguments are required: cmd" and exits 2.

**8. Severity: Minor**
- **Where:** A4 (line 72) and the test plan, line 118 ("matching E3").
- **What:** E3's own numbers do not produce the order claimed, so a test written "matching E3" would assert the wrong expectation. A4's conclusion is still true; the example is not. This overlaps the other reader's remit and is flagged only because the test plan inherits it.
- **Evidence:** A P3 created 80 h ago is due 8 h ago; a P1 created 6 h ago is due 2 h ago. Due-time order is `[1, 2]`, not `[2, 1]`, and the same holds with the plan's 48 h figure.

**9. Severity: Minor**
- **Where:** "Assumptions validated", A3–A8.
- **What:** The experiments cannot have exercised the design in step 2, and their scripts are not in the repository. "Confirmed" therefore describes some other implementation.
- **Evidence:**
  - A6 reports `[]` at the due time, but line 39's `>=` returns the ticket there.
  - `ls scratch` gives "No such file or directory", and `git status` shows only `plan.md`.

**10. Severity: Minor**
- **Where:** Step 6 (doc updates).
- **What:** The list misses other passages that become stale once CLI tests exist, and one more if finding 6 stands as designed.
- **Evidence:**
  - `docs/guidelines.md:10-11`: "The CLI has no tests today."
  - `AGENTS.md:47`: "unittest suites for the service and the store".
  - `AGENTS.md:115`: "Tests for the service and the store."
  - `docs/architecture.md:68-69`: time "never from the caller".

**11. Severity: Minor**
- **Where:** Step 5, line 51 (`python -m ticketdesk.cli` by subprocess).
- **What:** The plan hardcodes `python`, while the project uses `python3` everywhere; the subprocess should use `sys.executable`. The plan also does not say the subprocess must run from the repo root, since the package is not installed.
- **Evidence:** `command -v python` finds nothing on this machine; `Makefile:3,5` use `python3`.

**12. Severity: Minor**
- **Where:** Step 8 (commit split).
- **What:** Commit 1 carries "the specs", including the `cli.md` and LOG-001 changes, while the CLI behaviour lands in commit 2. Between the two, the spec says five subcommands and the code has four.
- **Evidence:** Lines 61–62 against `docs/README.md:37-38` ("kept in sync with the implementation") and `docs/guidelines.md:85` ("One logical change per commit").

## PARAPHRASE

**What the document proposes.** Overdue is computed when a command reads tickets and is never written to the log or added as a state. A ticket counts as overdue if it is not closed and the current time has passed its deadline. `list` keeps its order and line layout but prints `OVERDUE` in the state column for such tickets. A new `overdue` subcommand prints the same lines for overdue tickets only, earliest deadline first, with ID as tie-break. The CLI reads the wall clock once per command and hands it to the service. Six spec edits need sign-off before any code, and the work adds unit tests plus the first CLI test suite.

**How the existing system works, per the document alone.** `ticketdesk` runs one command per invocation with no process in between. Each command replays an append-only log of `created`, `assigned` and `closed` events into tickets that carry an ID, title, priority, creation time, due time and one of three states. `list` prints every ticket in ID order as `#id [priority] state title`, with the state padded to 8 characters, and appends nothing. There are 7 passing tests using a hand-written fake clock, no CLI tests, and a known gap where an unknown priority or corrupt log produces a traceback. Doc and spec changes require user confirmation, and spec IDs are cited in code, tests and commits.

**Parts I cannot paraphrase.**
- **What "due time" means operationally.** The spec text points at TKT-005 and the ticket's existing due time; the code recomputes it from a new table with a different P3 value, compares with `>=`, and sorts by creation time. The plan describes two different features and I cannot tell which is intended, though the request supports the spec-text one.
- **What happens today with no subcommand.** Step 3 says it falls into `list`; A7 says it exits 2.
- **Which test runner the project uses.** The document says pytest and cites lines that say unittest.