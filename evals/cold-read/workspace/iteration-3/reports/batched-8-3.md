Verification is done (nothing in the repo was changed); here is the review. Short version: don't sign this off yet. Step 2's code contradicts the plan's own spec text in three places, and the test tooling doesn't exist in this project.

## FINDINGS

**1. Blocker: the overdue rule uses a second, wrong SLA table**
- Where: Step 2, `OVERDUE_HOURS = {"P1": 4, "P2": 24, "P3": 48}`.
- What: P3 is 72 hours in the project, so a P3 ticket would show OVERDUE 24 hours before its due time. The table also duplicates `SLA_HOURS`, although A1 already confirms every ticket carries `due_at`.
- Evidence: `ticketdesk/sla.py:3` has `"P3": 72`, and TKT-005 at `docs/product-specs/tickets.md:44` says 72. Recomputed for a P3 ticket 60 hours old: step 2 says overdue, TKT-005 says not overdue. `docs/architecture.md:54-56` says the table lives in one place. The test plan names no P3 case between 48 and 72 hours, so a P1-only boundary test would not catch it.

**2. Blocker: `overdue` sorts by creation time, not due time**
- Where: Step 2, `key=lambda t: (t.created_at, t.id)`.
- What: The request and the plan's own TKT-015 say due time ascending. Creation order differs from due order whenever priorities differ.
- Evidence: Step 1 TKT-015 row ("sorted by due time ascending, then by ID") against the step 2 sort key. The counterfactual table credits step 2 with "oldest due time first".

**3. Blocker: the boundary is inverted (`>=` where the spec says strictly later)**
- Where: Step 2, `now >= self.created_at + ...`.
- What: At the due time exactly, the code says overdue. TKT-014, open question 3 and the first unit test case all say not overdue.
- Evidence: Step 1 TKT-014 row ("At the due time exactly, it is not overdue") against step 2. A6 reports `[]` at the due time, so that experiment cannot have run the step 2 code.

**4. Blocker: the E3 example behind A4 and the sort test is miscomputed**
- Where: A4, and the test plan case "returns a P1 ticket created later before a P3 ticket created earlier, matching E3".
- What: With the stated numbers, due order equals ID order, so the example does not show what it claims. A test built on it either fails against a correct implementation or asserts the wrong order.
- Evidence: P3 created 80 hours ago is due 8 hours ago; P1 created 6 hours ago is due 2 hours ago. Recomputed order by due time is `[1, 2]`, not `[2, 1]`. A valid fixture needs the P1 created less than 68 hours after the P3, for example P3 at 73 hours and P1 at 6 hours.

**5. Major: the plan assumes pytest, and the project uses unittest with no dependencies**
- Where: Step 5 (`tmp_path` fixture), step 7 (`pytest -q`), the first bullet under "Project conventions".
- What: The cited sources say the opposite of the claimed convention. CI would silently skip pytest-style tests, so the new CLI suite would never run.
- Evidence: `Makefile:3` is `python3 -m unittest discover -s tests -q`, and `AGENTS.md:22` says `unittest`. `AGENTS.md:25` says dependencies: none, and `.github/workflows/ci.yml:12` runs `make test`. pytest is not installed locally (`ModuleNotFoundError`). A pytest-style `def test_x(tmp_path)` under unittest discovery gave "Ran 0 tests". `AGENTS.md:88` requires `make lint && make test` before a push, not pytest.

**6. Major: CLI-009 is already taken**
- Where: Step 1 table, the test plan, step 8, and the "IDs are stable" convention bullet.
- What: The new `overdue` spec must be CLI-010. As written, the plan collides with or overwrites an existing spec.
- Evidence: `docs/product-specs/cli.md:58` is "CLI-009: Ticket ID is an integer". `docs/README.md:27-28` says a new spec gets the next free number. TKT-014 and TKT-015 are free.

**7. Major: reading the clock in the CLI conflicts with a stated architecture assumption, and the plan does not surface it**
- Where: Approach summary and step 3 (`time.time()` in `cli.py`); the conventions section.
- What: The project handles time with a clock injected into the store. The plan adds a second, non-injectable clock in the CLI and passes `now` from the caller, which is why A5 is "Risky" and CLI tests need hand-written logs.
- Evidence: `docs/architecture.md:68-69` says times are "floats from the store's clock, never from the caller". `ticketdesk/store.py:14` is `clock=time.time`. `docs/guidelines.md:26-28` requires surfacing architecture conflicts before implementing. INV-005 itself covers only event stamps, so this is a design conflict rather than an invariant break. The plan does not weigh the alternative of the service reading `self.store.clock()`.

**8. Minor: false statement about today's CLI**
- Where: Step 3, last bullet ("the subparsers are not marked required").
- What: They are marked required, so a missing subcommand never reaches the `list` branch. The claim also contradicts the plan's own A7.
- Evidence: `ticketdesk/cli.py:14` has `required=True`. Running `python3 -m ticketdesk.cli` with no command exits 2 with a usage error. The `else` to `elif` change is harmless but its justification is wrong.

**9. Minor: the experiment scripts are not in the repo**
- Where: A3 to A8 (`scratch/exp1_crafted_log.py`, `scratch/exp2_clock_and_argparse.py`).
- What: Neither file exists, so the evidence cannot be re-run. Findings 3 and 4 show at least two results that do not match the plan's code or numbers.
- Evidence: `ls scratch` gives "No such file or directory". I reproduced A3 (`'#1 [P1] OVERDUE  title'`) and A7 (exit 2) independently. I could not check the "Python 3.12.16" claim in A8.

**10. Minor: the doc update list in step 6 misses places that go stale**
- Where: Step 6.
- What: Several lines that describe the test setup or the feature list are not named.
- Evidence:
  - `docs/guidelines.md:10-11`: "The CLI has no tests today".
  - `AGENTS.md:47`: "unittest suites for the service and the store".
  - `AGENTS.md:82` and `docs/product-specs/README.md:80`: tickets.md summaries without overdue.
  - `docs/architecture.md:68-69`: the time assumption, if finding 7 stands.
  - `AGENTS.md:22` and `docs/architecture.md:80`: the test framework, if pytest stays.

**11. Minor: the commit split leaves docs and code out of step**
- Where: Step 8.
- What: Commit 1 carries "the specs" while the CLI behaviour for CLI-001, CLI-006 and LOG-001 lands in commit 2. Commit 2 adds the CLI tests while "Not covered by tests: the CLI" stays until commit 3.
- Evidence: Step 8 against `docs/README.md:37-38` ("kept in sync with the implementation").

**12. Minor: small gaps in the test plan and one inaccurate convention note**
- Where: Test plan; the dependencies bullet under "Project conventions".
- What: No automated case covers a missing subcommand exiting 2, although CLI-001 requires it and A7 tested it by hand. The bullet says steps 2 and 3 use `json`, and neither does.
- Evidence: The test plan lists only `bogus`; steps 2 and 3 use `argparse` and `time` only.

Checked and correct:
- Baseline: 7 tests, OK, on `32ad427`.
- Repo state: one commit, one branch, no stash.
- Step 1 lists six spec changes, as the headline says.
- `svc.list()` has a single caller, at `cli.py:29`.
- The 8-character padding claim holds.
- The falsifier's reading of LOG-001, LOG-002 and LOG-009 is accurate.
- The expected outputs in the end-to-end script are right.

## PARAPHRASE

**What the document proposes.** Overdue is computed at read time and never stored: a ticket is overdue when it is not closed and the current time is past its due time. The service gets an `is_overdue(now)` rule and an `overdue(now)` query. The CLI reads the wall clock once per command, prints `OVERDUE` in the state column of `list` for such tickets, and gains an `overdue` subcommand that prints only those tickets in the same line format, by due time then ID. Six spec edits need sign-off first, then unit tests, a first subprocess CLI suite, doc updates and three commits.

**How the system works today, according to the document alone.** A CLI with `create`, `assign`, `close` and `list` calls a ticket service, which rebuilds every ticket by replaying an append-only JSON lines log through a store. Each replayed ticket carries its creation time, priority and a due time computed from an hours-per-priority table. `list` prints tickets in ID order with the state padded to 8 characters, and reads append nothing. Tests inject a fake clock into the store, the CLI has no tests, and unknown priorities or corrupt lines escape as tracebacks.

**Parts I cannot paraphrase consistently.** The document gives two answers on each of these:
- How tests run: pytest in steps 5 and 7, unittest in the files it cites.
- Whether a missing subcommand exits 2: step 3 says no, A7 says yes.
- Where the P3 threshold comes from: TKT-005's due time, or a new 48-hour table.