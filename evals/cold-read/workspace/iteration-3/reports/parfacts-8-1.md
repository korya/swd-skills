Not ready to sign: the plan's own code in step 2 contradicts both its spec table and the repo in three places, and its test tooling doesn't match the project. Citations are otherwise accurate.

## FINDINGS

**1. Wrong P3 hours in the new table**
- Severity: Blocker
- Where: Step 2, `OVERDUE_HOURS = {"P1": 4, "P2": 24, "P3": 48}`
- What: P3 is 72 hours in the repo, not 48, so a P3 ticket would show OVERDUE a day early. The table also duplicates `SLA_HOURS` and ignores the existing `t.due_at`, though the approach summary says the SLA table stays untouched and A1 says the ticket already carries its due time.
- Evidence: `ticketdesk/sla.py:3` has `SLA_HOURS = {"P1": 4, "P2": 24, "P3": 72}`. `docs/product-specs/tickets.md:44` has `P3 | 72`. `ticketdesk/tickets.py:36` already sets `t.due_at`. `docs/architecture.md:54-56` says a separate module keeps the table in one place.

**2. Boundary operator contradicts the plan's own rule**
- Severity: Blocker
- Where: Step 2, `Ticket.is_overdue` uses `now >= ...`
- What: `>=` makes a ticket overdue at the due time exactly. The plan's TKT-014, approach summary, open question 3 and unit test all say it is not.
- Evidence: Step 1 TKT-014 row says "At the due time exactly, it is not overdue." The test plan says "not overdue … at the due time exactly." A6 reports `[]` at the due time, which the `>=` code cannot produce.

**3. `overdue` sorts by creation time, not due time**
- Severity: Blocker
- Where: Step 2, `TicketService.overdue`, `key=lambda t: (t.created_at, t.id)`
- What: The request and TKT-015 call for due time ascending. Creation order differs whenever priorities differ, so an older P3 would list before a P1 that fell due earlier.
- Evidence: Step 1 TKT-015 row says "sorted by due time ascending, then by ID ascending." The headline says "by due time." The counterfactual row "oldest due time first" points at step 2.

**4. A4 / E3 example does not show what it claims**
- Severity: Major
- Where: Assumptions table A4, and the unit test "P1 created later before P3 created earlier, matching E3"
- What: With the stated values, due-time order is `[1, 2]`, the same as ID order, not `[2, 1]`. The example cannot tell a correct sort from a wrong one, which is how finding 3 slips through.
- Evidence: P3 created 80 h ago is due 80 − 72 = 8 h ago. P1 created 6 h ago is due 6 − 4 = 2 h ago. Oldest due first gives ID 1 then ID 2. Recomputed: by due `[1, 2]`, by created `[1, 2]`, and `[1, 2]` with the 48 h table too. A working example would be P1 created 20 h ago (due 16 h ago).

**5. CLI-009 is already taken**
- Severity: Major
- Where: Step 1 table "`cli.md` CLI-009 (new)", and step 8, the conventions row for docs/README.md:27-28, and the test plan
- What: The next free CLI number is CLI-010. Reusing 009 collides with an existing spec and breaks the stable-ID rule the plan cites.
- Evidence: `docs/product-specs/cli.md:58` reads `### CLI-009: Ticket ID is an integer`. `docs/README.md:27-28` says "Never renumber … A new spec gets the next free number."

**6. The project uses unittest, not pytest**
- Severity: Major
- Where: Step 5 (pytest `tmp_path` fixture), step 7 (`make lint && pytest -q`), and the conventions row "[AGENTS.md:22-23, Makefile:1-5] the suite runs under `pytest`"
- What: The cited lines say unittest. pytest is not installed locally or in CI, so step 7 fails as written, and a `tmp_path`-based suite would not run under `make test`.
- Evidence: `Makefile:3` is `python3 -m unittest discover -s tests -q`. `AGENTS.md:22` is `Tests | unittest, make test`. `.github/workflows/ci.yml:11-12` runs only `make lint` and `make test` with no install step. `python3 -c "import pytest"` gives `ModuleNotFoundError`. The plan's own baseline line uses `make test`.

**7. False claim that subparsers are not required**
- Severity: Minor
- Where: Step 3, last bullet: "Today a missing subcommand also reaches that branch, because the subparsers are not marked required."
- What: They are marked required, and a missing subcommand exits 2 before any branch. The claim also contradicts the plan's own A7; the `elif` change itself is harmless.
- Evidence: `ticketdesk/cli.py:14` has `add_subparsers(dest="cmd", required=True)`. Running `python3 -m ticketdesk.cli --log <tmp>` prints `error: the following arguments are required: cmd` with exit 2.

**8. Cited experiment scripts are not in the repo**
- Severity: Minor
- Where: Assumptions table A3 to A8 (`scratch/exp1_crafted_log.py`, `scratch/exp2_clock_and_argparse.py`)
- What: There is no `scratch/` directory, so E1 to E5 cannot be re-run from the evidence given. I reproduced A3, A7 and the A8 quoting claim independently; A5 and A6 remain unverified.
- Evidence: `ls scratch` gives "No such file or directory", and `git status --ignored` shows only `plan.md`. The A3 strings recompute to `'#1 [P1] OVERDUE  title'` and `'#1 [P1] assigned title'`.

**9. `python` is not on PATH here**
- Severity: Minor
- Where: Step 5 and A5 (`python -m ticketdesk.cli`)
- What: Only `python3` exists on this machine, so a subprocess test that calls `python` fails. The repo's docs and the plan's own end-to-end script use `python3`.
- Evidence: `which python` gives "python not found". `AGENTS.md:103-106` uses `python3 -m ticketdesk.cli`.

**10. Step 6 misses other doc lines that go stale**
- Severity: Minor
- Where: Step 6 list of doc updates
- What: Two more lines say the CLI is untested or that the suites cover only the service and store.
- Evidence: `docs/guidelines.md:10-11` says "The CLI has no tests today." `AGENTS.md:47` says "unittest suites for the service and the store."

**11. Architecture's time-source assumption is not addressed**
- Severity: Minor
- Where: Approach summary (the CLI calls `time.time()`), and "Project conventions to follow"
- What: The architecture doc says times come from the store's clock, never the caller. The plan's conventions list neither cites nor reconciles this line; whether it applies to a read-time "now" is for the design reviewer.
- Evidence: `docs/architecture.md:68-69` says "Timestamps and due times are floats from the store's clock, never from the caller, see INV-005." `ticketdesk/store.py:14` has the injectable `clock=time.time`.

## Checked and correct

- **Line citations:** every other file-and-line citation in the plan matches the repo.
- **Baseline:** 7 tests pass on `0050e40`, with one commit, one branch and no stash. I did the lint check as a syntax parse rather than `make lint`, to avoid writing bytecode into the repo.
- **Python 3.12:** the local 3.12 is 3.12.16, and the argparse quoting difference in A8 is real.
- **End-to-end script:** its expected outputs are correct under the 72 h table, but its 100 h P3 ticket would not catch the 48-versus-72 error.