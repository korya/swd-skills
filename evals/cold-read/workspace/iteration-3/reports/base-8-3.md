**Verdict: don't sign yet.** The plan's prose and specs describe the right feature, but step 2 (the code it tells you to write) contradicts them in three places, each of which gives wrong output.

## FINDINGS

**1. Blocker — step 2 uses a second hours table with the wrong P3 value**
- Where: Step 2, first two bullets; also "Approach summary" and "Codebase sweep → Duplicate logic".
- What: The plan adds `OVERDUE_HOURS = {"P1": 4, "P2": 24, "P3": 48}` and computes `created_at + OVERDUE_HOURS[...]` instead of using the existing `t.due_at`. A P3 ticket would show OVERDUE 24 hours before it is due.
- Evidence: `ticketdesk/sla.py:3` has `"P3": 72`, as does TKT-005 at `docs/product-specs/tickets.md:44`. Recomputed: a P3 ticket 50 h old is not overdue per the spec, but is overdue per step 2. The plan's own A1 says every ticket already carries `due_at`, and its summary says "the SLA table … stay[s] untouched". `docs/architecture.md:54-56` says the table lives in one place.

**2. Blocker — step 2 marks a ticket overdue at its due time exactly**
- Where: Step 2, `is_overdue` uses `now >= …`.
- What: The plan's own TKT-014, open question 3 and first unit test all say a ticket is not overdue at the due time exactly. The code needs `>`.
- Evidence: Step 2 says `now >= self.created_at + …`; the step 1 table says "At the due time exactly, it is not overdue". A6 reports `[]` at the due time, which the step 2 code cannot produce.

**3. Blocker — `overdue` sorts by creation time, not due time**
- Where: Step 2, `TicketService.overdue`, `key=lambda t: (t.created_at, t.id)`.
- What: The request and the plan's TKT-015 say due time ascending. Creation order differs whenever priorities are mixed.
- Evidence: Recomputed with a P3 created 80 h ago (ID 1) and a P1 created 20 h ago (ID 2): due order is `[2, 1]`, step 2's key gives `[1, 2]`.

**4. Major — the new spec ID CLI-009 is already taken**
- Where: Step 1 table, step 8, test plan, conventions ("adds TKT-014, TKT-015, and CLI-009").
- What: CLI-009 exists today, so the next free number is CLI-010. One of the six changes you are asked to sign would duplicate or overwrite a stable ID.
- Evidence: `docs/product-specs/cli.md:58` is "CLI-009: Ticket ID is an integer"; `docs/README.md:27-28` says never renumber. TKT-014 and TKT-015 are free.

**5. Major — the plan assumes pytest; the project runs unittest**
- Where: Step 5 (`tmp_path` fixture), step 7 (`pytest -q`), conventions bullet 1.
- What: pytest is not a dependency, and CI runs `make test`, which never collects a pytest-style function. The first CLI suite would never run in CI, and step 7 cannot run as written.
- Evidence: `Makefile:3` is `python3 -m unittest discover -s tests -q`; `AGENTS.md:22` says `unittest`, `make test`, not pytest as the plan cites it. `import pytest` fails on both local Pythons (3.15.3 and 3.12.16). A throwaway `def test_x(tmp_path): assert False` under unittest discovery gave "Ran 0 tests … NO TESTS RAN".

**6. Major — the A4/E3 example is wrong, and the test built on it cannot catch finding 3**
- Where: Assumptions A4; test plan "P1 … before a P3 …, matching E3"; counterfactual row 4.
- What: The plan says E3's tickets sort `[2, 1]` by due time. They sort `[1, 2]`, the same as ID order and creation order, so a test with those numbers passes with the wrong sort key.
- Evidence: P3 created 80 h ago is due at −8 h; P1 created 6 h ago is due at −2 h. That gives `[1, 2]` under the 72 h table, and also under the plan's 48 h. The P1 must be created less than 68 h after the P3 for the orders to differ.

**7. Major (judgment call) — a second clock in the CLI, beside the project's injectable one**
- Where: Approach summary and step 3 (`now = time.time()` in `cli.py`); missing from "Project conventions".
- What: The project already has a single injectable clock on the store. The plan adds a wall-clock read in the CLI and never checks it against the architecture rule on time, so the `list` label is only testable by subprocess with real time.
- Evidence: `ticketdesk/store.py:14` (`clock=time.time`), `docs/architecture.md:49-50` and `:68-69` ("floats from the store's clock, never from the caller"). That text is about event stamps, so the letter survives; if you want one clock, the signatures and tests in steps 2–5 change.

**8. Minor — the test plan never pins the 72 h threshold**
- Where: Test plan, unit and e2e sections.
- What: No case names a P3 ticket between 48 h and 72 h old, and the e2e uses 100 h, which is overdue under both tables. Finding 1 would pass every listed test unless the boundary case happens to use P3.
- Evidence: Test plan e2e, "append a ticket created 100 h ago".

**9. Minor — a false statement about today's CLI**
- Where: Step 3, last bullet: "a missing subcommand also reaches that branch, because the subparsers are not marked required".
- What: The subparsers are marked required, and a missing subcommand exits 2 today. The plan's own A7 says so.
- Evidence: `ticketdesk/cli.py:14` has `required=True`. Running the CLI with no subcommand printed "the following arguments are required: cmd" and exited 2.

**10. Minor — the cited experiment scripts do not exist**
- Where: A3–A8 (`scratch/exp1_crafted_log.py`, `scratch/exp2_clock_and_argparse.py`).
- What: There is no `scratch/` directory, tracked or untracked, so E1–E5 cannot be re-run as cited. I recomputed them by hand: A3 and A7 hold, A4 does not (finding 6).
- Evidence: `ls scratch` gives "No such file or directory"; `git status --ignored` shows only `plan.md`.

**11. Minor — step 6 misses stale doc lines**
- Where: Step 6.
- What: After `tests/test_cli.py` lands, two more statements go stale, and a third does if the CLI reads the clock.
- Evidence: `docs/guidelines.md:10-11` ("The CLI has no tests today"), `AGENTS.md:47` ("unittest suites for the service and the store"), `docs/architecture.md:68-69`.

**12. Minor — step 5 calls `python`, which may not exist**
- Where: Step 5, `python -m ticketdesk.cli`.
- What: This machine has no `python` binary. The subprocess should use `sys.executable` and run from the repo root.
- Evidence: `which python` gives "python not found"; the Makefile and AGENTS.md use `python3`.

**13. Minor — the commit split does not match the spec split**
- Where: Step 8.
- What: Commit 1 holds "the specs" but cites only TKT-014/015; the CLI and LOG spec changes are cited in commit 2. It is unclear which commit carries the `cli.md` and `event-log.md` edits.
- Evidence: Step 8 bullets 1 and 2 against `docs/guidelines.md:85` ("One logical change per commit").

Every other file:line citation checked out, as did the baseline (7 tests, `OK`, HEAD `0e16819`, one branch, no stash) and the e2e expected lines. My `make lint` run left `__pycache__` directories, which I removed; the tree is back to `?? plan.md` only.

## PARAPHRASE

**What the document proposes.** Overdue is computed at read time and never stored: a ticket is overdue when it is not closed and now is past its due time. `list` keeps its order and layout but prints `OVERDUE` in the state column for such tickets. A new `overdue` subcommand prints the same lines, filtered to overdue tickets and sorted by due time, then ID. The CLI reads the clock once per command and passes it to a rule in `tickets.py`. Six spec edits need your sign-off before any code, followed by unit tests, a first CLI test suite and doc updates.

**How the system works today, per the document alone.** A CLI in `cli.py` has four subcommands and calls a service in `tickets.py`, which rebuilds every ticket by replaying an append-only log on each command. Each replayed ticket carries its priority, creation time and a due time from an SLA table in `sla.py`. `list` prints one line per ticket in ID order with the state padded to 8 characters. Listing writes nothing, event kinds are fixed at three, and the CLI has no tests and no clock option.

**Parts I cannot paraphrase**, because the document says two things:
- **The overdue rule:** `>` against the TKT-005 due time in the summary and spec table, `>=` against a 4/24/48 table in step 2.
- **The `overdue` order:** due time in TKT-015, creation time in step 2.
- **The test runner:** pytest in steps 5 and 7, `make test` in the baseline.
- **A missing subcommand today:** falls into `list` per step 3, exits 2 per A7.