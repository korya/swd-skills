FINDINGS

Twelve findings: three Blockers, three Majors, six Minors. All three Blockers sit in step 2, whose code contradicts the plan's own spec table. I ran everything in a throwaway copy; the repository is unchanged.

**1. Blocker — step 2 hard-codes a second SLA table with the wrong P3 value**
- Where: Plan step 2, first bullet (`OVERDUE_HOURS = {"P1": 4, "P2": 24, "P3": 48}`).
- What: P3 is 72 hours in the code and the spec, so the rule would flag P3 tickets as overdue 24 hours early. It also contradicts the plan's own TKT-014 row ("later than its due time (TKT-005)"), A1 ("every replayed ticket already carries its due time") and the Approach summary ("the SLA table … stay untouched").
- Evidence: `ticketdesk/sla.py:3` has `SLA_HOURS = {"P1": 4, "P2": 24, "P3": 72}` and `docs/product-specs/tickets.md:44` says `P3 | 72`. For a P3 ticket created 60 hours ago, the step 2 expression returns `True`, while `now > t.due_at` returns `False` (due in 12 hours).

**2. Blocker — step 2 uses `>=`, so a ticket is overdue at its due time exactly**
- Where: Plan step 2, second bullet (`now >= self.created_at + …`).
- What: The plan says the opposite in four places, so the boundary test in its own test plan would fail against its own code.
- Evidence: The TKT-014 row says "At the due time exactly, it is not overdue". Open question 3 assumes "only after it". The test plan says "not overdue … at the due time exactly". A6 reports `[]` at the due time. Evaluated at `created_at + 4h` for a P1 ticket, the step 2 expression returns `True`.

**3. Blocker — step 2 sorts `overdue` by creation time, not due time**
- Where: Plan step 2, third bullet (`key=lambda t: (t.created_at, t.id)`).
- What: The request is "oldest due first" and the plan's TKT-015 row says "sorted by due time ascending, then by ID". Creation order differs from due order whenever priorities mix.
- Evidence: Take a P3 created 80 hours ago (ID 1, due 8 hours ago) and a P1 created 20 hours ago (ID 2, due 16 hours ago). The plan's key gives `[1, 2]`; `(t.due_at, t.id)` gives `[2, 1]`. The `due_at` field already exists at `ticketdesk/tickets.py:21,36`.

**4. Major — the plan says the suite runs under pytest; it runs under unittest, and pytest is not installed**
- Where: Step 5 (`tmp_path` fixture), step 7 (`make lint && pytest -q`), and the first bullet of "Project conventions".
- What: The cited lines say unittest. A pytest-style `tests/test_cli.py` would never run under `make test` or CI, and step 7 cannot run as written. The plan also contradicts itself, since its baseline line says "`make test` ran 7 tests".
- Evidence:
  - `AGENTS.md:22` reads "Tests | `unittest`, `make test`" and `Makefile:3` runs `python3 -m unittest discover -s tests -q`.
  - `.github/workflows/ci.yml:11-12` runs only `make lint` and `make test`, with no install step.
  - `python3 -m pytest --version` returns "No module named pytest" on both the local 3.15.3 and 3.12.16.
  - I added a failing `def test_cli_overdue(tmp_path): assert False` to the copy; `make test` still reported "Ran 7 tests … OK".

**5. Major — CLI-009 is already taken**
- Where: Step 1 table ("`cli.md` CLI-009 (new)"), and every later reference: step 8, the `docs/README.md:27-28` bullet in "Project conventions", and the test plan.
- What: The next free CLI number is CLI-010. Using CLI-009 would overwrite or duplicate an existing spec, against the stable-ID rule the plan itself cites.
- Evidence: `docs/product-specs/cli.md:58` is "### CLI-009: Ticket ID is an integer". `docs/README.md:27-28` says "Never renumber … A new spec gets the next free number." TKT-014 and TKT-015 are free, since `tickets.md` ends at TKT-013.

**6. Major — the A4 / E3 example does not show what it claims**
- Where: "Assumptions validated" row A4, and the test-plan case "returns a P1 ticket created later before a P3 ticket created earlier, matching E3".
- What: With the plan's numbers, due-time order is `[1, 2]`, the same as ID order, not `[2, 1]`. A test built from E3 would fail against a correct implementation, or prove nothing.
- Evidence: P3 created 80 hours ago is due at −80 + 72 = −8 hours. P1 created 6 hours ago is due at −6 + 4 = −2 hours. Replaying that log in the copy gave `E3 by due: [1, 2] by id: [1, 2]`. The claim holds only if the P1 is created less than 68 hours after the P3 (for example 20 hours ago).

**7. Minor — step 3 misstates how a missing subcommand behaves today**
- Where: Step 3, last bullet ("Today a missing subcommand also reaches that branch, because the subparsers are not marked required").
- What: The subparsers are marked required, and a missing subcommand exits 2. The plan's own A7 says so.
- Evidence: `ticketdesk/cli.py:14` has `add_subparsers(dest="cmd", required=True)`. Running `python3 -m ticketdesk.cli` printed "error: the following arguments are required: cmd" and exited 2.

**8. Minor — the cited experiment scripts are not in the repository**
- Where: A3 to A8 (`scratch/exp1_crafted_log.py`, `scratch/exp2_clock_and_argparse.py`).
- What: The evidence for six assumptions cannot be re-run from the cited scripts. A4's reported result is wrong (finding 6), and A6's result cannot have come from the step 2 code (finding 2).
- Evidence: `ls scratch` returns "No such file or directory", and `git ls-files` lists no scratch files. Rebuilt by hand, A3, A5, A7 and A8 do reproduce, including the 3.12.16 version and the usage-quoting difference.

**9. Minor — step 6 misses doc lines that become false**
- Where: Step 6.
- What: Three more passages say the CLI is untested or that tests cover only the service and the store.
- Evidence: `docs/guidelines.md:10-11` says "The CLI has no tests today". `AGENTS.md:47` says "unittest suites for the service and the store". `AGENTS.md:115` says "Tests for the service and the store".

**10. Minor — step 5 calls `python`, which is not on this machine's PATH**
- Where: Step 5 (`python -m ticketdesk.cli --log <tmp>`).
- What: The subprocess call fails as written here. The project uses `python3` throughout.
- Evidence: `which python` returns "python not found". `Makefile:3,5` and `AGENTS.md:103-106` use `python3`.

**11. Minor — the Approach summary's "two verified facts" do not match the assumptions table**
- Where: Approach summary, "The plan rests on two verified facts".
- What: The second fact (driving time through a hand-written log) is A5, which the table classes "Risky", not "Verified". The first names creation time (A2), although the rule in the TKT-014 row depends on due time (A1).
- Evidence: Table rows A1, A2 and A5 against the Approach summary sentence.

**12. Minor — one architecture passage on time sources is not addressed**
- Where: "Project conventions to follow", against step 3 (`now = time.time()` in the CLI).
- What: The architecture doc says times come from the store's clock, never from the caller. The plan neither cites this passage nor says why it does not apply to a read-time `now`. Whether it applies is a design call for the other reader.
- Evidence: `docs/architecture.md:68-69` says "Timestamps and due times are floats from the store's clock, never from the caller, see INV-005."

**Checked and correct**
- Every other file and line citation matches (AGENTS.md, docs/README.md, architecture.md, guidelines.md, event-log.md, cli.py, tickets.py, sla.py, tests/test_tickets.py, pyproject.toml, ci.yml).
- Baseline: `make lint` passes and `make test` runs 7 tests OK on `0753981`.
- Repo state: one commit, one branch, no stash; `svc.list()` has one caller and `Ticket(` one construction site.
- The count of six spec changes and the open-question cross-references are right.
- A3's padding output reproduces exactly.
- The end-to-end script's expected outputs are right under the 72-hour table and a strict `>`.