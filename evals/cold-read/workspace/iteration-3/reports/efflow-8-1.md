**Verdict: don't sign yet.** The spec table describes the right feature, but the step 2 code implements a different one in three ways, and the new spec ID collides with an existing one.

One housekeeping note: running `make lint` and `make test` created `__pycache__` directories in the repo; I removed them, and `git status` again shows only `plan.md`.

## FINDINGS

**1. Blocker — P3 overdue threshold is 48 h, the product says 72 h**
- Where: Step 2, first bullet (plan.md:38).
- What: The plan adds a second hours table, `OVERDUE_HOURS = {"P1": 4, "P2": 24, "P3": 48}`, so a P3 ticket shows OVERDUE 24 hours before its due time. It also duplicates the table the project keeps in one place, and ignores `Ticket.due_at`, which the plan's own A1 says every ticket already carries.
- Evidence: `ticketdesk/sla.py:3` has `SLA_HOURS = {"P1": 4, "P2": 24, "P3": 72}`; `tickets.md:44` says P3 is 72. `architecture.md:54-56` says a separate module "keeps the table in one place". plan.md:11 says "the SLA table … stay untouched", and plan.md:30 defines overdue against "its due time (TKT-005)".

**2. Blocker — boundary operator contradicts the plan's own spec and tests**
- Where: Step 2, second bullet (plan.md:39).
- What: `is_overdue` uses `now >= …`, so a ticket is overdue at the due time exactly. The proposed TKT-014, open question 3 and the unit test all say it is not.
- Evidence: plan.md:39 `now >= self.created_at + …` against plan.md:30 "At the due time exactly, it is not overdue" and plan.md:114. A6 (plan.md:74) reports `[]` at the due time, which the step 2 code cannot produce.

**3. Blocker — `overdue` sorts by creation time, not due time**
- Where: Step 2, third bullet (plan.md:40).
- What: The sort key is `(t.created_at, t.id)`. The request and the proposed TKT-015 require due time ascending, and creation order differs from due order across priorities.
- Evidence: plan.md:40 against plan.md:31 and the request ("oldest due first"). Example: a P3 created 73 h ago is due 1 h ago; a P1 created 6 h ago is due 2 h ago. Due order puts the P1 first; the plan's key puts the P3 first.

**4. Major — example E3 is miscalculated, and a test is built on it**
- Where: Assumption A4 (plan.md:72) and Test plan (plan.md:118, "matching E3").
- What: E3 claims the two tickets sort as `[2, 1]` by due time. They sort as `[1, 2]`, the same as ID order, so the example does not show what A4 says it confirms and the test would not tell a due-time sort from an ID sort.
- Evidence: P3 (ID 1) created 80 h ago is due 80 − 72 = 8 h ago. P1 (ID 2) created 6 h ago is due 6 − 4 = 2 h ago. Oldest due first is `[1, 2]`. It is still `[1, 2]` with the plan's 48 h figure (32 h ago against 2 h ago).

**5. Major — CLI-009 is already taken**
- Where: Step 1 table (plan.md:34), plan.md:98, and every later citation of CLI-009 (steps 5 and 8, test plan).
- What: The plan assigns the new `overdue` spec the ID CLI-009, which already exists. The next free number is CLI-010.
- Evidence: `docs/product-specs/cli.md:58` is "### CLI-009: Ticket ID is an integer". `docs/README.md:27-28` says "Never renumber … A new spec gets the next free number."

**6. Major — the plan assumes pytest; the project uses unittest and has no dependencies**
- Where: Step 5 (plan.md:51), step 7 (plan.md:58), conventions bullet (plan.md:90).
- What: The plan claims the suite runs under `pytest`, uses the `tmp_path` fixture, and verifies with `pytest -q`. CI and the Makefile run `unittest discover`, which cannot supply `tmp_path`, so the new CLI suite would error or go uncollected in CI. Step 7 also never runs `make test`, the command CI uses.
- Evidence: `AGENTS.md:22` says "Tests | `unittest`, `make test`". `Makefile:3` is `python3 -m unittest discover -s tests -q`. `ci.yml:12` runs `make test`. `python3 -m pytest -q` here gives `No module named pytest`. Existing tests use `tempfile.TemporaryDirectory` (`tests/test_tickets.py:19`).

**7. Major — the current time bypasses the project's injectable clock**
- Where: Approach summary (plan.md:9), step 3 third bullet (plan.md:46), A5 (plan.md:73).
- What: The CLI calls `time.time()` directly. The project already solves "what time is it" with the store's injectable clock, and the plan's choice leaves hand-written logs as the only way to test the CLI. The exact-boundary case then cannot be tested through the CLI at all.
- Evidence: `ticketdesk/store.py:14` has `def __init__(self, path, clock=time.time)`. `architecture.md:49-50` says the injectable clock "keeps tests deterministic". `architecture.md:68-69` says times come "from the store's clock, never from the caller". The plan itself rates A5 "Risky" and calls it "the only black-box seam".

**8. Minor — false statement about today's CLI**
- Where: Step 3, fourth bullet (plan.md:47).
- What: The plan says a missing subcommand reaches the `list` branch today because subparsers are not marked required. They are, and it exits 2. The plan's own A7 says so too.
- Evidence: `cli.py:14` has `add_subparsers(dest="cmd", required=True)`. Running `python3 -m ticketdesk.cli --log /tmp/x` prints "the following arguments are required: cmd" and exits 2.

**9. Minor — the cited experiment scripts do not exist**
- Where: A3 to A8 (plan.md:71-76).
- What: `scratch/exp1_crafted_log.py` and `scratch/exp2_clock_and_argparse.py` are not in the repository, so E1 to E5 and the Python 3.12.16 rerun cannot be checked. E3 and E4 also disagree with the plan as written (findings 2 and 4).
- Evidence: `ls scratch` gives "No such file or directory"; `git ls-files` lists no scratch files.

**10. Minor — the subprocess tests call `python`, which may not exist**
- Where: Step 5 (plan.md:51).
- What: The tests run `python -m ticketdesk.cli`. On this machine there is no `python` binary, only `python3`. The tests also depend on running from the repo root, because the package is not installed.
- Evidence: `which python` gives "python not found". `Makefile:3` uses `python3`.

**11. Minor — the doc update list misses lines the change makes stale**
- Where: Step 6 (plan.md:53-56).
- What: Several doc lines that describe the CLI as untested or list the commands are not in the update list.
- Evidence:
  - `guidelines.md:10-11`: "The CLI has no tests today."
  - `AGENTS.md:47`: "unittest suites for the service and the store".
  - `AGENTS.md:82` and `product-specs/README.md:80`: `tickets.md` summaries with no mention of overdue.
  - `architecture.md:42-43`: the list of rules the service owns.

**12. Minor — the commit split leaves the CLI spec edits in the wrong commit**
- Where: Step 8 (plan.md:60-63).
- What: The first commit is "the specs and the service rule" but cites only TKT-014 and TKT-015. The second cites CLI-001, CLI-006, CLI-009 and LOG-001. It is unclear which commit carries the `cli.md` and `event-log.md` edits.
- Evidence: plan.md:61 against plan.md:62.

Everything else I checked holds: the remaining file and line citations, the 7-test baseline, the `OVERDUE` padding in A3, the count of six spec changes, and the end-to-end script's expected output (correct with the 72 h figure).

## PARAPHRASE

**What the document proposes.** Overdue is computed when tickets are read and is never stored as a state or an event. `list` keeps its ID order and line shape but prints `OVERDUE` in the state column for any non-closed ticket past its due time. A new `overdue` subcommand prints the same line format for overdue tickets only, ordered by due time and then ID. The rule goes in `tickets.py`, the CLI reads the wall clock once per command and picks the label, and six spec edits must be signed off before any code is written. Tests are new unit cases plus a first CLI suite that runs the tool by subprocess against hand-written logs.

**How the existing system works, according to the document alone.** A CLI in `cli.py` has four subcommands and calls a ticket service in `tickets.py`. The service rebuilds every ticket by replaying an append-only event log held by `store.py`, with no process running between invocations. Each replayed ticket has a creation time, a priority and a due time, computed from an hours-per-priority table in `sla.py`. States are `open`, `assigned` and `closed`, event kinds are `created`, `assigned` and `closed`, and `list` prints ID-ordered lines with the state padded to 8 characters without appending anything. There are 7 passing tests, none for the CLI, and CI runs on Python 3.12.

**Parts I cannot paraphrase consistently.**
- **The overdue rule and the sort order.** The document states each twice with different meanings (findings 1 to 3), so which one the author intends is not recoverable from the text.
- **How tests run.** The document says pytest; the cited files say unittest.
- **What happens today with no subcommand.** Step 3 says it falls into `list`; A7 says it exits 2.