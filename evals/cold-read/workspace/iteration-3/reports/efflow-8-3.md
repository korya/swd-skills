**Verdict: not ready to sign.** The derived-flag design is sound and nearly every citation checks out, but step 2 as written gets three things wrong: who is overdue, when, and in what order. That is the whole feature, so it's an impressive hat-trick.

## FINDINGS

**1. Blocker — wrong P3 hours, in a duplicate SLA table**
- Where: step 2, first bullet (line 38); also "Duplicate logic" in the codebase sweep (line 106).
- What: the plan adds `OVERDUE_HOURS = {"P1": 4, "P2": 24, "P3": 48}`, but P3 is due after 72 hours. A P3 ticket would show OVERDUE a full day early, and the plan's own tests would not notice.
- Evidence:
  - `ticketdesk/sla.py:3` has `SLA_HOURS = {"P1": 4, "P2": 24, "P3": 72}`, and `docs/product-specs/tickets.md:44` (TKT-005) says 72.
  - `ticketdesk/tickets.py:36` already sets `t.due_at`. The plan verifies that in A1 and then does not use it.
  - `docs/architecture.md:54-55` says a separate module "keeps the table in one place".
  - The plan's own TKT-014 defines overdue against "its due time (TKT-005)".
  - The test data is 80 h and 100 h old P3 tickets, overdue under both 48 and 72, and no test case pins P3 between the two.

**2. Blocker — boundary operator contradicts the plan's own spec**
- Where: step 2, second bullet (line 39).
- What: the code uses `now >= …`, which makes a ticket overdue at its due time exactly. The plan's spec, assumption, and test all say it is not.
- Evidence:
  - TKT-014 (line 30): "At the due time exactly, it is not overdue."
  - Open question 3 (line 178): "only after it".
  - Test plan (line 114) expects not overdue at the due time.
  - A6 (line 74) reports `[]` at the due time, so the experiment ran different code from what step 2 specifies.

**3. Blocker — `overdue` sorts by creation time, not due time**
- Where: step 2, third bullet (line 40).
- What: the sort key is `(t.created_at, t.id)`. The request says "oldest due first" and the plan's TKT-015 says "sorted by due time ascending".
- Evidence: IDs rise with creation time (TKT-004, `tickets.py:59`), so this key gives ID order in practice. An older P3 always lands ahead of a newer P1 that fell due earlier.

**4. Major — the A4 / E3 example is wrong, and a test is built on it**
- Where: A4 (line 72); test plan (line 118); counterfactual row 4 (line 171).
- What: A4 claims a P3 created 80 h ago (ID 1) and a P1 created 6 h ago (ID 2) sort as `[2, 1]` by due time. They sort as `[1, 2]`, so the example does not show that due order differs from ID order.
- Evidence: recomputed. The P3 fell due 8 h ago (80 − 72) and the P1 2 h ago (6 − 4), so the P3 is first. With the plan's 48 it is 32 h vs 2 h, same order. The test "P1 created later before P3 created earlier, matching E3" would therefore fail a correct implementation. A case that does work: P3 created 80 h ago and P1 created 20 h ago.

**5. Major — `CLI-009` is already taken**
- Where: step 1 table (line 34); line 98; test plan lines 128-129; step 8.
- What: the plan adds a "new" CLI-009 for the `overdue` command, but that ID exists. The next free number is CLI-010.
- Evidence: `docs/product-specs/cli.md:58` is "CLI-009: Ticket ID is an integer". `docs/README.md:27-28` says "Never renumber… A new spec gets the next free number".

**6. Major — the plan assumes pytest; the project uses unittest and CI would not run the new tests**
- Where: step 5 (line 51); step 7 (line 58); conventions bullet (line 90).
- What: step 5 uses the pytest `tmp_path` fixture and step 7 runs `pytest -q`. The repo and CI run `unittest` through `make test`, so fixture-style tests would not be collected and the CLI suite would never run in CI.
- Evidence:
  - `Makefile:3` is `python3 -m unittest discover -s tests -q`, and `ci.yml:12` runs `make test`.
  - `AGENTS.md:22` says "Tests | `unittest`, `make test`". Line 90 cites this very line as "the suite runs under `pytest`".
  - `python3 -m pytest --version` returns "No module named pytest", and `AGENTS.md:25` says dependencies are none.
  - `docs/guidelines.md:12` prescribes `make lint && make test`.
  - Existing tests use `tempfile.TemporaryDirectory` (`tests/test_tickets.py:19`).

**7. Major — the validation evidence cannot be checked**
- Where: A3–A8 (lines 71-76).
- What: the experiments cite `scratch/exp1_crafted_log.py` and `scratch/exp2_clock_and_argparse.py`, which are not in the repo. Two of their reported results (A4, A6) disagree with the plan or the arithmetic, so "confirmed" cannot be taken on trust.
- Evidence: `ls` shows no `scratch/` directory; `git status` shows only `plan.md` untracked. See findings 2 and 4.

**8. Minor — false claim about today's CLI**
- Where: step 3, last bullet (line 47).
- What: the plan says a missing subcommand reaches the `list` branch today "because the subparsers are not marked required". They are, and the plan's own A7 says so.
- Evidence: `ticketdesk/cli.py:14` has `required=True`. Running `python3 -m ticketdesk.cli --log x` prints "the following arguments are required: cmd" and exits 2. The `elif` change is harmless, but its stated reason is wrong.

**9. Minor — the CLI reads the wall clock instead of the project's existing clock seam**
- Where: approach summary (line 9); step 3 (line 46); A5.
- What: the project already solves "time" with an injectable clock on the store. The plan adds a second, non-injectable source (`time.time()` in the CLI) and does not compare the two. That choice is why the hand-written log is "the only black-box seam".
- Evidence: `ticketdesk/store.py:14` has `clock=time.time`. `docs/architecture.md:68-69` says "Timestamps and due times are floats from the store's clock, never from the caller". INV-005 strictly covers event stamps, so this is a divergence rather than a violation, but it deserves an open question.

**10. Minor — the doc update list in step 6 is incomplete**
- Where: step 6 (lines 53-56).
- What: several passages go stale after the change and are not listed.
- Evidence:
  - `docs/guidelines.md:10-11`: "The CLI has no tests today."
  - `AGENTS.md:47`: "unittest suites for the service and the store".
  - `AGENTS.md:82` and `docs/product-specs/README.md:80`: `tickets.md` summaries without overdue.
  - `docs/architecture.md:68-69`: the time assumption, if finding 9 stands as planned.

**11. Minor — the first commit leaves specs and code disagreeing**
- Where: step 8 (lines 60-63).
- What: commit 1 lands all the specs, including CLI-001, CLI-006 and the new CLI spec, with only the service code. At that commit the docs describe an `overdue` command and an OVERDUE label that do not exist yet.
- Evidence: line 61 against line 62; `docs/README.md:37-38` asks that docs be "kept in sync with the implementation".

**12. Minor — the counterfactual verdict overstates**
- Where: counterfactual (line 164).
- What: "Every success criterion has a plan step" is true, but steps 2 and 3 as written fail three of the five criteria, and the row-4 proof test rests on the wrong example.
- Evidence: findings 1-4.

Checked and found correct: the other file and line citations (every one I opened matches), the baseline of 7 passing tests on `f17ef24`, the 8-character padding claim in A3, and the falsifier reasoning on LOG-001, LOG-002 and LOG-009.

## PARAPHRASE

**What the document proposes.** Overdue is computed at read time and never stored: a ticket that is not closed and whose due time has passed is overdue. `ticketdesk list` keeps its order and line shape but prints `OVERDUE` in the state column for such tickets. A new `ticketdesk overdue` prints the same lines for overdue tickets only, sorted by due time and then ID. The rule lives in `tickets.py`, the CLI reads the wall clock once per command and picks the label, and the log, store and event kinds are untouched. Six spec edits need sign-off first, followed by unit tests, a first subprocess CLI suite, doc updates and three commits.

**How the existing system works, per the document alone.** ticketdesk is a local CLI with four subcommands, running one command per invocation with no process in between. A service in `tickets.py` rebuilds every ticket by replaying an append-only log through the store; each ticket carries its creation time, priority and a due time computed from an hours-per-priority table in `sla.py`. Tickets are `open`, `assigned` or `closed`, and `list` prints them in ID order with the state padded to 8 characters and appends nothing. Tests inject a fake clock, the CLI has no tests, and unknown priorities or corrupt lines escape as tracebacks.

**Parts I cannot paraphrase consistently:**
- The overdue threshold for P3: the document says both "due time (TKT-005)" and 48 hours.
- The boundary: "later than" in the spec, `>=` in the code.
- The sort key: due time in the spec, creation time in the code.
- The test runner: `make test` in the baseline, pytest in steps 5 and 7.
- Whether a missing subcommand falls into `list` today: step 3 says yes, A7 says it exits 2.