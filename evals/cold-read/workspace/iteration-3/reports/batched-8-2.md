Review is done: I read every cited file, ran the existing tests and recomputed the plan's examples. **Do not sign this off yet.** The plan's headline and spec text are sound, but step 2's code contradicts them in three ways, each of which gives wrong output. Nothing in the repo was changed.

## FINDINGS

**1. Blocker — P3 becomes overdue after 48 h, not 72 h**
- Where: Plan step 2, first two bullets (`OVERDUE_HOURS = {"P1": 4, "P2": 24, "P3": 48}`).
- What: The plan adds a second hours table whose P3 value disagrees with the real SLA. A P3 ticket aged 48–72 h would show `OVERDUE` a full day early.
- Evidence:
  - `ticketdesk/sla.py:3` has `SLA_HOURS = {"P1": 4, "P2": 24, "P3": 72}`, and TKT-005 (`docs/product-specs/tickets.md:44`) says P3 = 72.
  - Recomputed: a P3 aged 50 h is overdue under the plan's rule and not overdue under `due_at`.
  - `docs/architecture.md:54-56` says a separate module "keeps the table in one place".
  - The plan's own A1 shows `t.due_at` is already on every ticket (`tickets.py:36`), so step 2 has no need to recompute it.
  - The sweep's "Duplicate logic: no overdue code exists" misses that step 2 creates the duplicate.

**2. Blocker — `overdue` sorts by creation time, not due time**
- Where: Plan step 2, third bullet (`key=lambda t: (t.created_at, t.id)`).
- What: The request says "oldest due first" and the plan's own TKT-015 says "sorted by due time ascending". Since IDs follow creation order, this key just reproduces ID order.
- Evidence: Step 1 table row TKT-015 versus the step 2 code. Example: a P3 created 80 h ago (due 8 h ago) and a P1 created 20 h ago (due 16 h ago) should print P1 first; the plan's key prints P3 first.

**3. Blocker — the boundary is `>=` in code and "later than" in the spec**
- Where: Plan step 2, second bullet (`now >= self.created_at + ...`).
- What: The code marks a ticket overdue at its due time exactly. TKT-014, open question 3 and the first unit test all say it is not.
- Evidence:
  - Step 1 table: "At the due time exactly, it is not overdue."
  - Test plan: "not overdue … at the due time exactly."
  - A6 reports `[]` at the due time, which the code as written cannot produce, so the experiment ran against different code than the plan specifies.

**4. Major — CLI-009 is already taken**
- Where: Step 1 table row "`cli.md` CLI-009 (new)", step 8, test plan, conventions bullet for docs/README.md:27-28.
- What: The new spec collides with an existing ID. The next free number is CLI-010.
- Evidence: `docs/product-specs/cli.md:58` is "CLI-009: Ticket ID is an integer". `docs/README.md:27` says "IDs are stable. Never renumber."

**5. Major — the test plan uses pytest; the project is unittest with zero dependencies**
- Where: Step 5 (`tmp_path` fixture), step 7 (`pytest -q`), conventions bullet "the suite runs under `pytest`".
- What: The convention claim is false. The CLI tests would either not run in CI or break it.
- Evidence:
  - `Makefile:3` is `python3 -m unittest discover -s tests -q`; `AGENTS.md:22` says "Tests | `unittest`, `make test`"; `ci.yml:12` runs `make test`.
  - `python3 -m pytest --version` returns "No module named pytest".
  - `AGENTS.md:25` says "Dependencies | None".
  - unittest discovery does not collect pytest-style functions with fixtures, so CI would stay green while running none of them.
  - The plan also cites "Makefile:1-5" as evidence for pytest.

**6. Major — the A4/E3 example is wrong, and a test is built on it**
- Where: Assumptions table A4; test plan "returns a P1 ticket created later before a P3 ticket created earlier, matching E3".
- What: With the stated numbers, due-time order equals ID order, so the example does not show what it claims.
- Evidence: P3 created 80 h ago is due 8 h ago; P1 created 6 h ago is due 2 h ago. Sorted by due time that is `[1, 2]`, not `[2, 1]`. The reversal needs the creation gap under 68 h, for example P3 at 80 h and P1 at 20 h.

**7. Major — the cited experiment scripts do not exist**
- Where: Assumptions A3–A8 (`scratch/exp1_crafted_log.py`, `scratch/exp2_clock_and_argparse.py`).
- What: Neither file is in the repo, so E1–E5 cannot be re-run. Two of their reported results (A4, A6) contradict the plan, as in findings 3 and 6.
- Evidence: cite-dump reports both as MISSING; `git status` shows only `plan.md` untracked.

**8. Minor — false claim about how the CLI behaves today**
- Where: Step 3, last bullet ("the subparsers are not marked required").
- What: They are marked required, and the plan's own A7 says so. The `elif` change is harmless, but its stated reason is wrong.
- Evidence: `cli.py:14` has `required=True`. Running `python3 -m ticketdesk.cli` with no subcommand gives "the following arguments are required: cmd", exit 2.

**9. Minor — a second clock source, not checked against the architecture**
- Where: Approach summary and step 3 (`time.time()` in the CLI).
- What: The project already handles time with an injectable clock on the store. The plan adds a non-injectable wall-clock read in the CLI and does not discuss the architecture's time assumption.
- Evidence:
  - `docs/architecture.md:68-69`: "Timestamps and due times are floats from the store's clock, never from the caller."
  - `store.py:14` has `clock=time.time`.
  - `guidelines.md:26-28` requires this cross-check.
  - Consequence visible in A5: the only way to test the CLI is a hand-forged log.

**10. Minor — "the only black-box seam" is overstated**
- Where: A5, step 5, e2e script.
- What: Fixtures hand-write JSON events. They could instead be written with `EventStore(path, clock=fake).append(...)`, which keeps the LOG-005 line format honest and uses the project's existing seam.
- Evidence: `store.py:14-23`; `tests/test_tickets.py:20` already does this.

**11. Minor — step 6 misses doc lines the change makes stale**
- Where: Step 6.
- What: Three lines go stale and are not listed.
- Evidence:
  - `docs/guidelines.md:10-11`: "The CLI has no tests today."
  - `AGENTS.md:47`: "unittest suites for the service and the store".
  - `AGENTS.md:82`: the tickets.md summary has no mention of overdue.

**12. Minor — commit split leaves specs and code out of sync**
- Where: Step 8.
- What: Commit 1 carries "the specs" while commit 2 cites the CLI spec IDs, so it is unclear which commit changes `cli.md`. Architecture and AGENTS updates land last, so earlier commits contain docs that contradict the code.
- Evidence: Step 8 bullets versus `docs/README.md:37-38` ("kept in sync with the implementation").

**13. Minor — `python -m` will not run on this machine**
- Where: Step 5, A5.
- What: Only `python3` exists here; the subprocess tests should use `sys.executable`.
- Evidence: `which python` returns "python not found"; `AGENTS.md:103` uses `python3`.

Checked and correct:
- The baseline: 7 tests, OK.
- TKT-014 and TKT-015 are free IDs.
- The column-width claim in A3.
- The e2e script's expected output.
- The single caller of `svc.list()`.
- The falsifier reasoning from LOG-001, LOG-002 and LOG-009.
- The count of six spec changes.

## PARAPHRASE

**What the document proposes.** Overdue is computed at read time and never stored: a ticket is overdue when it is not closed and the current time is past its due time. `list` keeps its order and line shape but prints `OVERDUE` in the state column for such tickets. A new `overdue` subcommand prints only those tickets in the same format, earliest due first, with ID as tie-break. The CLI reads the clock once per command and passes it to a rule in `tickets.py`. Six spec edits need sign-off before any code, and the change adds unit tests plus the first CLI subprocess tests.

**How the system works today, per the document alone.** A CLI with `create`, `assign`, `close` and `list` calls a ticket service, which rebuilds every ticket by replaying an append-only JSON-lines log on each command. Each replayed ticket carries its creation time, priority and a due time derived from an hours-per-priority table. `list` prints `#id [priority] state title` in ID order with the state padded to 8 characters. Tests inject a fake clock that advances one second per read; the CLI has no tests, and unknown priorities or corrupt log lines escape as tracebacks.

**Parts I could not paraphrase consistently.**
- The overdue rule itself: the document gives two versions, the spec text (after due time, 72 h for P3, sort by due time) and the step 2 code (at due time, 48 h, sort by creation time).
- The test runner: the document says pytest, the repo says unittest.
- Whether a missing subcommand falls through to `list`: step 3 says yes, A7 says no.