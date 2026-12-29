I've finished reading the plan against the repo. The plan is not ready to sign off: step 2's code contradicts the plan's own spec rows in three places, and the test tooling isn't the project's.

## FINDINGS

**1. Blocker — duplicate SLA table with the wrong P3 value**
- Where: Step 2, first bullet (`OVERDUE_HOURS = {"P1": 4, "P2": 24, "P3": 48}`); also "Codebase sweep → Duplicate logic".
- What: The plan recomputes the due time from a second hours table whose P3 value is 48, while the project says 72. A P3 ticket would show OVERDUE a full day early. The plan's own TKT-014 row defines overdue against "its due time (TKT-005)", and A1 confirms every ticket already carries `due_at`.
- Evidence:
  - `ticketdesk/sla.py:3` has `SLA_HOURS = {"P1": 4, "P2": 24, "P3": 72}`, and `docs/product-specs/tickets.md:44` says P3 is 72.
  - `docs/architecture.md:54-56` says a separate module "keeps the table in one place".
  - `ticketdesk/tickets.py:36` already sets `t.due_at`.
  - No planned test names a priority for the boundary case, and the e2e script uses 100 h, which is overdue under both 48 and 72. The bug can pass the whole test plan.

**2. Blocker — `overdue` sorts by creation time, not due time**
- Where: Step 2, third bullet (`key=lambda t: (t.created_at, t.id)`).
- What: The request, the Headline, the TKT-015 row and A4 all say due-time order, but the code sorts by `created_at`. A4 exists precisely to argue that these orders differ.
- Evidence: Step 2 conflicts with the TKT-015 row ("sorted by due time ascending, then by ID ascending") and with A4 ("`overdue` needs its own sort").

**3. Blocker — boundary operator contradicts the spec the plan writes**
- Where: Step 2, second bullet (`now >= self.created_at + …`).
- What: `>=` makes a ticket overdue at its due time exactly. The TKT-014 row, open question 3 and the first unit-test case all say it is not.
- Evidence: Step 2 conflicts with the TKT-014 row ("At the due time exactly, it is not overdue"). A6 reports `[]` at the due time, so the experiment ran different code than the plan prescribes.

**4. Major — the sort test's oracle is wrong and cannot tell the two sorts apart**
- Where: A4 / E3; Test plan unit case 5 ("returns a P1 ticket created later before a P3 ticket created earlier, matching E3").
- What: With E3's numbers, the P3 ticket was due 8 h ago and the P1 ticket 2 h ago, so oldest-due-first is `[1, 2]`, not `[2, 1]`. Creation order is also `[1, 2]`, so the case neither matches its stated expectation nor catches finding 2.
- Evidence: I recomputed with the project's `due_at`: by due `[1, 2]`, by created `[1, 2]`. A discriminating case needs the creation gap under 68 h, for example P3 created 80 h ago and P1 created 20 h ago.

**5. Major — new spec ID `CLI-009` is already taken**
- Where: Step 1 table ("`cli.md` CLI-009 (new)"); step 8; Test plan citations; conventions bullet on docs/README.md:27-28.
- What: `CLI-009` already exists as "Ticket ID is an integer". The next free number is `CLI-010`. Every code comment, test and commit citing `CLI-009` for `overdue` would point at the wrong spec.
- Evidence: `docs/product-specs/cli.md:58` is `### CLI-009: Ticket ID is an integer`. `docs/README.md:27-28` says "IDs are stable. Never renumber… A new spec gets the next free number."

**6. Major — tests are planned on pytest; the project and CI run unittest with zero dependencies**
- Where: Step 5 (`tmp_path` fixture); step 7 (`pytest -q`); conventions bullet "the suite runs under `pytest`".
- What: The plan misstates the convention it cites and adds an undeclared dependency. CI runs `make test`, which is unittest discovery: a pytest-style function test is silently not collected there, and a `TestCase` method taking `tmp_path` errors.
- Evidence:
  - `AGENTS.md:22` says "Tests | `unittest`, `make test`"; `Makefile:3`; `.github/workflows/ci.yml:12`.
  - `docs/architecture.md:76,80` says "Dependencies | None" and "Tests | `unittest`"; `docs/guidelines.md:12` says `make lint && make test`.
  - `python3 -m pytest --version` returns `No module named pytest`.
  - The existing pattern is `tempfile.TemporaryDirectory` at `tests/test_tickets.py:19`.
  - The plan's own baseline line uses `make test`, which disagrees with step 7.

**7. Major — `now` comes from the caller, against the stated time assumption, and this is not surfaced**
- Where: Approach summary ("The CLI… reads the current time… with `time.time()`"); step 3, third bullet; Headline ("a flag that the service derives").
- What: The project already solves "which clock" with the store's injectable clock and states that time never comes from the caller. The plan adds a second, non-injectable clock in the CLI and does not list this as a conflict or an open question. For `list`, the CLI rather than the service invokes the rule per row, which is looser than the Headline claims.
- Evidence:
  - `ticketdesk/store.py:14` has `clock=time.time`.
  - `docs/architecture.md:68-69` says "floats from the store's clock, never from the caller".
  - `docs/guidelines.md:26-28` requires surfacing architecture conflicts before implementing.
  - The alternative of having the service read `self.store.clock()` is not discussed.

**8. Minor — false rationale for the `else` → `elif` change, contradicting A7**
- Where: Step 3, last bullet ("Today a missing subcommand also reaches that branch, because the subparsers are not marked required").
- What: The subparsers are marked required, and A7 itself says no command exits 2. The edit is harmless, but with no final `else` a future unhandled command would print nothing and exit 0.
- Evidence: `ticketdesk/cli.py:14` has `required=True`. Running `python3 -m ticketdesk.cli` with no command gives "the following arguments are required: cmd" and exit 2.

**9. Minor — experiment evidence is not in the repository**
- Where: A3–A8 (`scratch/exp1_crafted_log.py`, `scratch/exp2_clock_and_argparse.py`).
- What: The scripts behind six of the eight assumptions do not exist, so their results cannot be re-run. That matters given findings 3 and 4.
- Evidence: `ls scratch` returns "No such file or directory", and `git status` shows only `plan.md`.

**10. Minor — CLI tests invoke `python`, which may not exist**
- Where: Step 5 ("runs `python -m ticketdesk.cli`").
- What: The project uses `python3` everywhere and this machine has no `python`. The step should use `sys.executable` and state the working directory so the package imports.
- Evidence: `Makefile:3,5` uses `python3`; `which python` returns "not found".

**11. Minor — doc-update list is incomplete**
- Where: Step 6.
- What: Other passages go stale and are not in the sign-off list.
- Evidence:
  - `AGENTS.md:47` says "unittest suites for the service and the store".
  - `AGENTS.md:82` and `docs/product-specs/README.md:80` summarise `tickets.md` without overdue.
  - `docs/guidelines.md:10-11` says "The CLI has no tests today".
  - `docs/architecture.md:68-69` goes stale if finding 7 stands as designed.
  - The new count for `AGENTS.md:102` is not stated and depends on finding 6.

**12. Minor — commit split leaves specs ahead of code**
- Where: Step 8.
- What: Commit 1 is "the specs and the service rule", but its ID list is only TKT-014 and TKT-015. It is unclear whether the `cli.md` and `event-log.md` edits land there. If they do, the spec describes a five-command CLI that does not exist until commit 2.
- Evidence: Step 8, first bullet, against the step 1 table of six changes across three files; `docs/README.md:37-38` says docs are "kept in sync with the implementation".

## PARAPHRASE

**What the document proposes.** Overdue is computed on read and never stored: a ticket that is not closed and whose due time has passed is overdue. `ticketdesk list` keeps its order and line shape but prints `OVERDUE` in the state column for such tickets. A new `ticketdesk overdue` prints only those tickets in the same format, earliest due first with ID as tie-break. The rule goes in `tickets.py`, the CLI reads the wall clock once per command and passes it in, and the log and store are untouched. Work starts only after the user approves six spec edits, then adds unit tests, the first CLI subprocess suite, doc updates and three commits.

**How the existing system works, per the document alone.** One command runs per invocation with no process in between. The CLI (argparse, four subcommands) calls a ticket service, which rebuilds every ticket by replaying an append-only event log with three event kinds. Each replayed ticket carries creation time, priority and a due time computed from an SLA table of hours per priority. `list` prints tickets in ID order as `#id [priority] state title` with the state padded to 8 characters, and read commands append nothing. Tests inject a fake clock that advances one second per read, there are 7 of them, and the CLI has none.

**Parts I could not paraphrase.**
- **How overdue is actually computed.** The spec rows say "later than the due time from TKT-005"; step 2 says "at or after creation time plus a different table".
- **What order `overdue` returns.** Due time in the prose, creation time in the code.
- **What runs the tests.** The document says pytest, its baseline says `make test`, and its cited sources say unittest.