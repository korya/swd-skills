The review is done: the plan is not ready to sign off. Step 2's code contradicts the plan's own spec text in three places, and the test tooling it names is not what the project runs.

One disclosure: my `make lint` run created `tests/__pycache__` and `ticketdesk/__pycache__`. I removed them, and `git status` is back to only `plan.md` untracked.

## FINDINGS

**1. Blocker: second hours table with the wrong P3 value**
- Where: step 2, first and second bullets; also "Codebase sweep: Duplicate logic".
- What: Step 2 adds `OVERDUE_HOURS = {"P1": 4, "P2": 24, "P3": 48}` and computes overdue from it. The real P3 target is 72 hours, so P3 tickets would show OVERDUE 24 hours early. It also ignores `t.due_at`, which the plan's own A1 verified is already on every ticket.
- Evidence:
  - `ticketdesk/sla.py:3` has `SLA_HOURS = {"P1": 4, "P2": 24, "P3": 72}`, and TKT-005 (`docs/product-specs/tickets.md:44`) says P3 is 72.
  - The plan's TKT-014 text (line 30) defines overdue against "its due time (TKT-005)", and line 11 says "the SLA table … stay untouched".
  - `docs/architecture.md:54-56` says a separate module "keeps the table in one place".
  - Recomputed: a 60-hour-old P3 ticket is overdue under the plan's rule and not overdue under TKT-005.
  - No planned test is sure to catch it: the end-to-end script uses a 100-hour-old P3, which is past both 48 and 72, and the unit boundary cases name no priority.

**2. Blocker: boundary operator contradicts the plan's own spec**
- Where: step 2, `Ticket.is_overdue` (line 39).
- What: The code uses `now >= …`, which makes a ticket overdue at its due time exactly. The plan's spec text, its open-question assumption, and its test plan all say the opposite.
- Evidence:
  - Line 39: `now >= self.created_at + …`.
  - Line 30: "At the due time exactly, it is not overdue."
  - Line 178: "only after it".
  - Line 114: test "not overdue … at the due time exactly".
  - A6 (line 74) reports `[]` at the due time, so that experiment ran against different code than step 2 describes.

**3. Blocker: `overdue` sorts by creation time, not due time**
- Where: step 2, `TicketService.overdue` (line 40).
- What: The sort key is `(t.created_at, t.id)`. The request says "oldest due first" and the plan's TKT-015 says "sorted by due time ascending". The two orders differ whenever priorities differ.
- Evidence:
  - Line 40 against line 31.
  - Example: a P3 created 10 hours before a P1 sorts first by creation time, but is due 58 hours later.
  - The `Ticket` dataclass already has `due_at` (`ticketdesk/tickets.py:21`).

**4. Blocker: the example that justifies and tests the sort is miscalculated**
- Where: A4 (line 72), unit test at line 118, counterfactual row at line 171.
- What: A4 claims a P3 created 80 hours ago (ID 1) and a P1 created 6 hours ago (ID 2) sort as `[2, 1]` by due time. They sort as `[1, 2]`, the same as ID order. The test "matching E3" would therefore assert a wrong order, or prove nothing.
- Evidence:
  - Recomputed with `ticketdesk.sla.due_at`: the P3 was due 8 hours ago and the P1 2 hours ago, giving `[1, 2]`.
  - The order is `[1, 2]` under the plan's 48-hour table and by creation time too, so these numbers cannot distinguish any of the candidate sorts.
  - The counterfactual's proof of failure, "the P1-before-P3 test returns ID order", is what a correct implementation returns for these inputs.
  - A P1 sorts ahead of an earlier P3 only when it was created less than 68 hours after it.

**5. Major: the plan assumes pytest; the project uses unittest and has no dependencies**
- Where: step 5 (line 51), step 7 (line 58), first convention bullet (line 90).
- What: The plan says "the suite runs under `pytest`", uses the pytest `tmp_path` fixture, and verifies with `pytest -q`. The project runs `unittest` discovery, CI runs `make test`, and pytest is not installed. Pytest-style tests would be skipped silently by CI, so the first CLI suite would be green without running.
- Evidence:
  - `Makefile:3` is `python3 -m unittest discover -s tests -q`.
  - `AGENTS.md:22` reads `Tests | unittest, make test`, which is the line the plan cites for pytest.
  - `.github/workflows/ci.yml:11-12` runs `make lint` and `make test`.
  - `AGENTS.md:25` says dependencies: none.
  - `python3 -m pytest --version` returns "No module named pytest".
  - Existing tests use `tempfile.TemporaryDirectory` (`tests/test_tickets.py:19`).
  - `docs/guidelines.md:12` prescribes `make lint && make test`, not what step 7 runs.

**6. Major: CLI-009 is already taken**
- Where: step 1 table (line 34), and every later reference to CLI-009 (lines 62, 98, 128, 129).
- What: The plan adds "CLI-009 (new)" and claims new IDs take the next free number. CLI-009 exists; the next free number is CLI-010. TKT-014 and TKT-015 are correct.
- Evidence: `docs/product-specs/cli.md:58` is "CLI-009: Ticket ID is an integer". `docs/README.md:27-28` says "IDs are stable. Never renumber."

**7. Major: the CLI becomes a time source, against a stated architecture assumption, and this is not surfaced**
- Where: approach summary (line 9), step 3 (line 46), the conventions section.
- What: The plan has `cli.py` call `time.time()` and pass `now` into the service. The architecture says times come from the store's clock, never from the caller, and the project's existing seam for time is the injectable `EventStore(clock=…)`. INV-005 literally covers event timestamps only, so this is a conflict to raise rather than a certain violation. The plan neither mentions it nor lists `architecture.md:68-69` for update.
- Evidence:
  - `docs/architecture.md:68-69`: "Timestamps and due times are floats from the store's clock, never from the caller, see INV-005."
  - `ticketdesk/store.py:14`: `def __init__(self, path, clock=time.time)`.
  - `docs/guidelines.md:26-28` requires surfacing architecture conflicts before implementing.
  - A6's wording ("set `clk.now = due_at - 1`") only makes sense if the service reads the store's clock, which is not the step 2 signature.

**8. Minor: false statement about today's CLI**
- Where: step 3, last bullet (line 47).
- What: "Today a missing subcommand also reaches that branch, because the subparsers are not marked required." Both halves are false. The `elif` change is still harmless.
- Evidence: `ticketdesk/cli.py:14` has `required=True`. Running `python3 -m ticketdesk.cli` with no subcommand prints "the following arguments are required: cmd" and exits 2. The plan's own A7 says the same.

**9. Minor: the experiment evidence cannot be checked**
- Where: A3 to A8 (lines 71-76).
- What: The two scratch scripts the assumptions rest on are not in the repository, so E1 to E5 and the 3.12 re-run are unverifiable. Given findings 2 and 4, at least A4 and A6 do not match the plan as written.
- Evidence: the cite dump reports `MISSING scratch/exp1_crafted_log.py` and `MISSING scratch/exp2_clock_and_argparse.py`. A3 alone I reproduced: `'#1 [P1] OVERDUE  title'` and `'#1 [P1] assigned title'`.

**10. Minor: step 6 misses stale doc lines**
- Where: step 6 (lines 53-56).
- What: The plan removes "CLI not covered by tests" from two places but leaves other statements that the change makes stale.
- Evidence:
  - `docs/guidelines.md:10-11`: "The CLI has no tests today."
  - `AGENTS.md:47`: "unittest suites for the service and the store".
  - `docs/product-specs/README.md:80` and the `AGENTS.md` at-a-glance row for `tickets.md` list the spec's contents without overdue.
  - `docs/architecture.md:68-69` if finding 7 is accepted as designed.

**11. Minor: commit split puts spec ahead of code**
- Where: step 8 (lines 60-63).
- What: Commit 1 carries "the specs" but only TKT IDs, and commit 2 carries the CLI code citing CLI and LOG IDs. If the `cli.md` edits land in commit 1, the spec describes a subcommand that does not exist at that commit. The plan does not say which commit holds the `cli.md` and `event-log.md` edits. The LOG-001 unit test (line 122) is in commit 1 while LOG-001 is cited only in commit 2.
- Evidence: lines 61-62 against the step 1 table.

Checked and correct: six spec changes counted, TKT-014 and TKT-015 are the next free numbers, the baseline is 7 tests passing with lint clean, `svc.list()` has one caller, `Ticket` is built only at `tickets.py:35`, the repo has one commit and one branch with no stash, and the end-to-end script's expected outputs hold for a correct implementation.

## PARAPHRASE

**What the document proposes.** Overdue is computed when a command runs and is never written to the log or added as a ticket state. The service gets a rule ("not closed and past due") and a method that returns overdue tickets sorted by due time, then ID. The CLI reads the wall clock once per command, shows `OVERDUE` in place of the state in `list`, and gains an `overdue` subcommand that prints the same line format for overdue tickets only. Six spec edits need sign-off before any code, followed by unit tests, a first subprocess CLI suite, doc updates, and three commits.

**How the system works today, according to the document alone.** A three-layer CLI tool: `cli.py` parses one of four subcommands per invocation and prints; `tickets.py` holds the rules and rebuilds every ticket by replaying an append-only JSON-lines log; `store.py` owns the file. Each replayed ticket carries its creation time, priority, and a due time of creation plus hours per priority. `list` prints tickets in ID order with the state padded to 8 characters. There are 7 tests for the service and store and none for the CLI, CI runs on Python 3.12, and unknown priorities and corrupt logs escape as tracebacks.

**Parts I cannot paraphrase consistently.**
- The overdue rule: the document gives two definitions (strictly after TKT-005's due time, or at-or-after creation plus a 4/24/48 table).
- The sort order of `overdue`: due time in the spec text, creation time in the code.
- The test runner: the document says pytest, and its cited sources say unittest.
- Whether a missing subcommand exits 2 today: step 3 and A7 disagree.