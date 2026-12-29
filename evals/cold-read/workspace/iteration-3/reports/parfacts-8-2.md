Not ready to sign: step 2's code contradicts the plan's own spec text in three places, and the test tooling it names doesn't exist in this repo. I changed nothing in the repo or the document.

## FINDINGS

**1. Blocker — wrong P3 hours in a duplicate table**
- Where: Step 2, first bullet (plan.md:38); also "Duplicate logic" in the codebase sweep (plan.md:106).
- What: `OVERDUE_HOURS` gives P3 48 h, but P3 is due at 72 h, so a P3 ticket would show `OVERDUE` a full day early. The table also duplicates `SLA_HOURS`, while the plan claims no duplicate logic and A1 says every ticket already carries `due_at`.
- Evidence: `ticketdesk/sla.py:3` has `SLA_HOURS = {"P1": 4, "P2": 24, "P3": 72}`; `tickets.md:44` (TKT-005) says P3 = 72; `tickets.py:36` already sets `t.due_at`. `architecture.md:54-56` says a separate module keeps the table in one place.

**2. Blocker — boundary is `>=`, spec text says strictly later**
- Where: Step 2, second bullet (plan.md:39).
- What: `now >= self.created_at + …` marks a ticket overdue at its due time exactly. The plan's TKT-014, open question 3, the test plan and A6 all say it is not overdue at that instant.
- Evidence: plan.md:30 "At the due time exactly, it is not overdue"; plan.md:114; plan.md:74 reports "`[]` at the due time", which the step 2 code cannot produce.

**3. Blocker — `overdue` sorts by creation time, not due time**
- Where: Step 2, third bullet (plan.md:40).
- What: The sort key is `(t.created_at, t.id)`, but the request and the plan's TKT-015 say due time ascending. The two orders differ whenever a P1 is created less than 68 h after a P3.
- Evidence: plan.md:31 "sorted by due time ascending, then by ID" against plan.md:40. Example: P3 created 80 h ago is due 8 h ago; P1 created 20 h ago is due 16 h ago. Due order is P1 first, creation order is P3 first.

**4. Major — A4's example is miscalculated, and a test is built on it**
- Where: Assumptions A4 (plan.md:72); test plan (plan.md:118); counterfactual row 4 (plan.md:171).
- What: For the E3 values, due-time order is `[1, 2]`, the same as ID order, not `[2, 1]`. The planned "P1 created later before P3 created earlier, matching E3" test would assert the wrong order against a correct implementation.
- Evidence: I rebuilt E3 against the real code: `1 P3 due h ago: 8.0`, `2 P1 due h ago: 2.0`, `by due_at: [1, 2]`. The P1 must be created less than 68 h after the P3 for the orders to differ.

**5. Major — CLI-009 is already taken**
- Where: Step 1 table (plan.md:34); also plan.md:62, 98, 128, 129.
- What: The plan adds CLI-009 as new, but that ID exists. The next free number is CLI-010, and every citation in the commits, tests and conventions needs to follow.
- Evidence: `docs/product-specs/cli.md:58` "### CLI-009: Ticket ID is an integer"; `docs/README.md:27-28` "Never renumber… A new spec gets the next free number."

**6. Major — the project uses unittest, not pytest**
- Where: Step 5 (plan.md:51), step 7 (plan.md:58), first conventions bullet (plan.md:90).
- What: The plan says the suite runs under `pytest` and uses the `tmp_path` fixture. The cited lines say unittest, and pytest is not installed. A pytest-style test file would not be collected by `make test` or CI, so the CLI would stay untested while the docs claim otherwise.
- Evidence:
  - `AGENTS.md:22` says "Tests | `unittest`, `make test`", and `Makefile:3` runs `python3 -m unittest discover -s tests -q`.
  - `.github/workflows/ci.yml:12` runs `make test`.
  - `import pytest` fails with `ModuleNotFoundError` on both local Pythons (3.15.3 and 3.12.16).
  - A probe file holding `def test_x(tmp_path): assert False` gives "Ran 0 tests" under unittest discovery.
  - `AGENTS.md:25` says "Dependencies | None".

**7. Major — false claim that a missing subcommand falls into `list`**
- Where: Step 3, last bullet (plan.md:47).
- What: The plan says the subparsers are not marked required, so a bare `ticketdesk` reaches the `else` branch. They are required, and the plan's own A7 says a missing command exits 2.
- Evidence: `ticketdesk/cli.py:14` has `add_subparsers(dest="cmd", required=True)`. Running with no subcommand prints "the following arguments are required: cmd" and exits 2.

**8. Minor — the scratch scripts behind A3 to A8 are not in the repo**
- Where: Assumptions table (plan.md:71-76).
- What: `scratch/exp1_crafted_log.py` and `scratch/exp2_clock_and_argparse.py` do not exist, so the cited evidence cannot be rerun as written. I reproduced A3, A5 and A7 independently and they hold; A4 does not (finding 4).
- Evidence: `ls scratch` gives "No such file or directory"; `git status` shows only `plan.md` untracked.

**9. Minor — step 6 misses other places that state the same facts**
- Where: Step 6 (plan.md:53-56).
- What: The plan removes "CLI is not covered by tests" from two files, but the same statement survives in three more places.
- Evidence: `docs/guidelines.md:10-11` "The CLI has no tests today"; `AGENTS.md:47` "unittest suites for the service and the store"; `AGENTS.md:115` "Tests for the service and the store".

**10. Minor — the architecture's time assumption is not addressed**
- Where: Step 3, third bullet (plan.md:46); conventions section.
- What: The CLI reads `time.time()` and passes it down, but the plan's conventions list never cites the architecture's assumption about where time comes from. Whether it applies to a read-time "now" is the design reviewer's call; the plan should say so either way.
- Evidence: `docs/architecture.md:68-69` "Timestamps and due times are floats from the store's clock, never from the caller, see INV-005."

**11. Minor — `python` is not on PATH here**
- Where: Step 5 (plan.md:51), A5 (plan.md:73).
- What: The plan's subprocess command is `python -m ticketdesk.cli`; this machine has only `python3`, which is what the repo uses everywhere.
- Evidence: `which python` gives "python not found"; `Makefile:3,5` use `python3`.

## What checked out

- **Citations:** every other file and line reference matches the code and docs.
- **Baseline:** 7 tests pass on 3.15.3 and 3.12.16 at `e7f9ef2`. I checked syntax with `ast.parse` rather than `make lint`, because `compileall` writes `.pyc` files.
- **Repo state:** one commit, one branch, no stash.
- **A3:** the padding gives `'#1 [P1] OVERDUE  title'` and `'#1 [P1] assigned title'`.
- **A7 and A8:** `bogus` exits 2, and the argparse quoting differs between Python versions as stated.
- **Corrupt log:** it gives a traceback with exit 1.
- **Free IDs and counts:** TKT-014 and TKT-015 are free, and the "six spec changes" count is right.
- **E2E script:** the expected outputs are correct for a 72 h P3.