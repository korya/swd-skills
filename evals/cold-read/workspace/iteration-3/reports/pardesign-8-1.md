**Verdict: not ready to sign.** Step 2's code contradicts the plan's own spec text in three places, each of which gives wrong output. The derived-flag approach itself is sound and fits the specs.

## FINDINGS

**1. Second SLA table with a different P3 value**
- Severity: Blocker
- Where: Step 2, first two bullets (`OVERDUE_HOURS`, `is_overdue`); also the "Duplicate logic" line in the codebase sweep.
- What: The plan adds `OVERDUE_HOURS = {"P1": 4, "P2": 24, "P3": 48}` and computes from `created_at`, instead of using the ticket's existing `due_at`. P3 tickets aged 48–72 h would show `OVERDUE` while not yet due.
- Evidence: `ticketdesk/sla.py:3` has `"P3": 72`, as does TKT-005 (`tickets.md:44`). `architecture.md:54-56` says the separate module "keeps the table in one place". The plan's own TKT-014 row says "later than its due time (TKT-005)", and A1 confirms every ticket already carries `due_at`. Checked against the real `Ticket`/`due_at`: P3 aged 60 h → plan rule `True`, spec rule `False`.

**2. Boundary comparison is `>=`, spec says strictly later**
- Severity: Blocker
- Where: Step 2, second bullet.
- What: `now >= …` makes a ticket overdue at exactly its due time. The plan's own spec, open question and test say it is not.
- Evidence: Step 2 `now >= self.created_at + …` against the TKT-014 row ("At the due time exactly, it is not overdue"), open question 3 ("only after it") and test plan line 114. A6 reports `[]` at the due time, so the experiment ran a different rule than the one written down.

**3. `overdue` sorts by creation time, which is always ID order**
- Severity: Blocker
- Where: Step 2, third bullet; counterfactual row 4.
- What: The key `(t.created_at, t.id)` is not due-time order. IDs rise with creation time, so it collapses to ID order, and the request's "oldest due first" is not delivered.
- Evidence: Step 2 key against the TKT-015 row ("sorted by due time ascending") and A4 ("`overdue` needs its own sort"). Example: P3 created 73 h ago (ID 1, due 1 h ago) and P1 created 6 h ago (ID 2, due 2 h ago). Due order is `[2, 1]`; the plan's key gives `[1, 2]`.

**4. The plan uses pytest; the project runs unittest**
- Severity: Major
- Where: Step 5 (`tmp_path` fixture), step 7 (`pytest -q`), conventions bullet 1.
- What: `make test` and CI run `unittest discover`, which does not collect fixture-style pytest functions. The new CLI suite would silently not run in CI, and pytest is a new dependency.
- Evidence: `Makefile:3`, `ci.yml:12`, `AGENTS.md:22` ("Tests | `unittest`, `make test`"), `architecture.md:76,80` ("Dependencies | None"), `guidelines.md:12` (`make lint && make test`). `python3 -c "import pytest"` → `ModuleNotFoundError`. The conventions bullet cites the same lines and says they mean pytest.

**5. CLI-009 is already taken**
- Severity: Major
- Where: Step 1 table ("`cli.md` CLI-009 (new)"), conventions bullet on IDs, step 8, test plan.
- What: CLI-009 exists; the next free number is CLI-010. Reusing it breaks the stable-ID rule the plan cites, and every code comment, test and commit would point at the wrong spec.
- Evidence: `docs/product-specs/cli.md:58` "### CLI-009: Ticket ID is an integer"; `docs/README.md:27-28`.

**6. The E3 example does not show what A4 claims, and a test is built on it**
- Severity: Major
- Where: A4; test plan line 118 ("matching E3").
- What: With E3's data the due-time order is `[1, 2]`, not `[2, 1]`. A test asserting `[2, 1]` fails against a correct implementation; one asserting `[1, 2]` cannot tell due order from ID order.
- Evidence: P3 created 80 h ago is due 8 h ago (72 h table) or 32 h ago (48 h table). P1 created 6 h ago is due 2 h ago. The P3 is first either way. The script printed `[1, 2]` for both keys.

**7. A second clock in the CLI, not checked against the architecture**
- Severity: Major (judgement call; Minor if you read the rule as covering events only)
- Where: Approach summary; step 3, third bullet; conventions section, which omits it.
- What: The CLI calls `time.time()` and passes `now` down. The project already has one injectable clock in the store, and the architecture says time never comes from the caller. The plan neither reuses that seam nor says why not, and TKT-014 leaves "the current time" undefined.
- Evidence: `store.py:14` (`clock=time.time`); `architecture.md:49-50` and `:68-69` ("from the store's clock, never from the caller, see INV-005"). A5 is rated "Risky" and calls hand-written logs "the only black-box seam", which follows from this choice.

**8. The boundary tests name no priority, so finding 1 would slip through**
- Severity: Minor
- Where: Test plan lines 114-115; the end-to-end script.
- What: Every P3 example is aged 80 h or 100 h, past both 48 and 72. If the boundary tests use P1, nothing fails on the wrong table.
- Evidence: A4 (80 h), end-to-end script (`100*3600`), no per-priority boundary case listed.

**9. Step 3 misdescribes today's behaviour and contradicts A7**
- Severity: Minor
- Where: Step 3, last bullet.
- What: It says a missing subcommand reaches the `list` branch because subparsers are not required. They are required. The `else` → `elif` change is still harmless, but the test plan covers only `bogus`, not the no-subcommand case.
- Evidence: `cli.py:14` `required=True`; A7 ("no command both exited 2"); running the CLI with no subcommand exits 2.

**10. The cited experiment scripts are not in the repository**
- Severity: Minor
- Where: A3–A8 (`scratch/exp1_crafted_log.py`, `scratch/exp2_clock_and_argparse.py`).
- What: The "confirmed" results cannot be re-run. Per findings 2, 3 and 6, they tested something other than step 2's code.
- Evidence: `ls scratch` → No such file or directory; `git status` shows only `plan.md`.

**11. The doc sweep in step 6 misses stale lines**
- Severity: Minor
- Where: Step 6.
- What: Several lines go stale and are not listed.
- Evidence: `AGENTS.md:47` ("unittest suites for the service and the store"); `guidelines.md:10-11` ("The CLI has no tests today"); the tickets/CLI summaries at `AGENTS.md:82` and `product-specs/README.md:80`; `architecture.md:68-69` if finding 7 stands.

**12. The subprocess tests call `python`, which may not exist**
- Severity: Minor
- Where: Step 5; A5.
- What: `python -m ticketdesk.cli` fails where only `python3` is installed. The plan should say `sys.executable` and set the working directory to the repo root, since the package is not installed.
- Evidence: `which python` → not found on this machine; `Makefile:3,5` use `python3`.

**13. The commit split does not say where the CLI and log spec edits land**
- Severity: Minor
- Where: Step 8.
- What: Commit 1 is "the specs" but cites only TKT IDs. Commit 2 cites CLI-001/006/009 and LOG-001 but lists no spec files. Either `cli.md` describes a subcommand that does not exist for one commit, or the split is not what is written.
- Evidence: Step 8 bullets 1 and 2 against the step 1 table.

## PARAPHRASE

**What the document proposes.** Overdue is computed at read time and never stored: no new state, no new event, no store change. `list` keeps its order and line shape but prints `OVERDUE` in the state column for non-closed tickets past due. A new `overdue` subcommand prints the same line format for overdue tickets only, ordered by due time and then ID. The rule sits in `tickets.py`; the CLI reads the wall clock once per command and passes it in. Six spec edits need sign-off before any code, followed by unit tests, a first CLI test suite, doc updates and three commits.

**How the existing system works, per the document alone.** `ticketdesk` is a one-command-per-run CLI with four subcommands and no background process. `cli.py` calls a service in `tickets.py`, which rebuilds every ticket by replaying an append-only log of `created`, `assigned` and `closed` events. Each ticket carries a creation time, a priority and a due time derived from an hours-per-priority table in `sla.py`. `list` prints `#id [priority] state title` in ID order with the state padded to 8. The CLI has no tests and no clock option, and unknown priorities or corrupt lines escape as tracebacks.

**Parts I cannot paraphrase.**
- **The overdue rule.** The document states it twice, incompatibly: once in the spec table (due time, strictly later, due-time order) and once in step 2 (own 48 h table, `>=`, creation order).
- **The existing SLA hours.** The document never states them; the only table it prints is its own 4/24/48.
- **What a missing subcommand does today.** Step 3 says it falls into `list`; A7 says it exits 2.
- **The test runner.** The document says pytest; the files it cites say unittest.