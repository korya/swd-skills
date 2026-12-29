I checked the plan against the code and docs, and ran `make test` (7 tests, OK). I couldn't rerun the `scratch/` experiments because those files don't exist in the repo.

## FINDINGS

**1. Blocker: P3 hours are wrong**
- **Where:** Step 2, `OVERDUE_HOURS = {"P1": 4, "P2": 24, "P3": 48}`
- **What:** P3 tickets are due after 72 hours, not 48. Under the plan, every unclosed P3 ticket shows `OVERDUE` a day early, and P3 is the default priority.
- **Evidence:** `ticketdesk/sla.py:3` has `"P3": 72`, and TKT-005 (`docs/product-specs/tickets.md:44`) says 72. The plan's own TKT-014 defines overdue by the TKT-005 due time.

**2. Blocker: `overdue` sorts by creation time, not due time**
- **Where:** Step 2, `key=lambda t: (t.created_at, t.id)`
- **What:** The request asks for oldest due first. Hours differ by priority, so creation order isn't due order. With normally appended logs, the result is effectively ID order.
- **Evidence:** The headline, the approach summary, TKT-015 and the counterfactual table all say due time. Example: a P3 created 80 h ago was due 8 h ago, and a P1 created 77 h ago was due 73 h ago. The P1 must come first, but the plan's key puts the P3 first.

**3. Major: the rule treats the exact due time as overdue**
- **Where:** Step 2, `now >= self.created_at + ...`
- **What:** The operator contradicts the plan's own spec, test and assumption, so the planned boundary test would fail. It should be `>`.
- **Evidence:** TKT-014 says "At the due time exactly, it is not overdue." Open question 3, A6 (`[]` at the due time) and the first unit test all agree with TKT-014.

**4. Major: a second SLA table duplicates `sla.py`**
- **Where:** Step 2, `OVERDUE_HOURS`; "Codebase sweep", duplicate logic
- **What:** The plan re-creates the hours table and the due-time formula, though each ticket already carries `due_at`. `now > self.due_at` is enough. The duplicate caused finding 1, and would drift whenever the SLA changes. The sweep presents the copy as a virtue.
- **Evidence:** `ticketdesk/tickets.py:36` sets `t.due_at`, and the plan confirms this in A1 but never uses it. `docs/architecture.md:54-56` says the separate module "keeps the table in one place", and `docs/architecture.md:123-124` relies on one function for the due time.

**5. Major: the E3 example is wrong, and a test is built on it**
- **Where:** A4; unit test "matching E3"; counterfactual row 4
- **What:** The P3 from 80 h ago was due 8 h ago, and the P1 from 6 h ago was due 2 h ago. Due order is therefore `[1, 2]`, not `[2, 1]`, which is the same as ID order. A test expecting `[2, 1]` fails on correct code, and one corrected to `[1, 2]` can't detect finding 2. A4's conclusion is true, but its evidence doesn't show it.
- **Evidence:** I recomputed with `sla.due_at`, taking now as hour 100. ID 1 is due at hour 92 and ID 2 at hour 98. A P1 created 77 h ago would make the example work.

**6. Major: the project uses `unittest`, not pytest**
- **Where:** Step 5 (`tmp_path`), step 7 (`pytest -q`), first item under "Project conventions"
- **What:** The plan misquotes the convention and adds an undeclared test dependency. `make test` doesn't supply `tmp_path`: plain pytest-style functions would be silently skipped, `TestCase` methods taking the fixture would error, and importing pytest would fail in CI. Step 7 also omits `make test`, the required command.
- **Evidence:** `AGENTS.md:22` says "`unittest`, `make test`". `Makefile:3` runs `python3 -m unittest discover -s tests -q`. `docs/architecture.md:76,80` lists no dependencies and `unittest`. CI installs nothing (`.github/workflows/ci.yml:7-12`). Locally, `import pytest` raises `ModuleNotFoundError`. Existing tests use `tempfile.TemporaryDirectory`.

**7. Major: CLI-009 is already taken**
- **Where:** Step 1 table; also steps 3 and 8, the conventions list and the test plan
- **What:** The "new" CLI-009 collides with an existing spec. The next free number is CLI-010, and every reference needs changing.
- **Evidence:** `docs/product-specs/cli.md:58` is "CLI-009: Ticket ID is an integer". `docs/README.md:25-28` requires unique, stable IDs.

**8. Minor: false claim about a missing subcommand**
- **Where:** Step 3, last bullet
- **What:** The plan says a missing subcommand reaches the `list` branch because subparsers aren't required. They are required. The `elif` change is still reasonable, but the reason given is false.
- **Evidence:** `ticketdesk/cli.py:14` has `required=True`. Running with no command printed usage and exited 2. The plan's own A7 says the same.

**9. Minor: the CLI bypasses the project's injectable clock**
- **Where:** Approach summary; step 3, `now = time.time()`
- **What:** Time already comes from the store's clock, but the plan adds a second source in the CLI without discussing it. A service with a fake clock could then stamp events on one clock and judge lateness on another. Passing `now` explicitly is defensible, but the choice should be stated.
- **Evidence:** `ticketdesk/store.py:14-16` and `docs/architecture.md:48-50,68-69`.

**10. Minor: tests leave gaps around the two blockers**
- **Where:** Test plan
- **What:** The boundary cases don't name a priority, so P1-only tests would miss the wrong P3 value. The end-to-end sequence uses a P3 aged 100 h, which is overdue at either 48 or 72, and it never has two overdue tickets, so it doesn't exercise ordering.
- **Evidence:** Unit cases 1-3 and the end-to-end script. Boundary tests for each priority and a two-ticket ordering step would close the gaps.

**11. Minor: the doc update list is incomplete**
- **Where:** Step 6
- **What:** Adding CLI tests also makes other lines stale, and the plan doesn't list them.
- **Evidence:** `docs/guidelines.md:10-11` ("The CLI has no tests today"), `AGENTS.md:47` ("suites for the service and the store") and `AGENTS.md:115` ("Tests for the service and the store"). The command examples at `AGENTS.md:103-106` also lack `overdue`.

**12. Minor: experiment evidence can't be checked**
- **Where:** A3-A8, `scratch/exp1_crafted_log.py` and `scratch/exp2_clock_and_argparse.py`
- **What:** The cited scripts aren't available, so a reviewer can't rerun them. This matters because E3's reported result is wrong.
- **Evidence:** `ls scratch` returns "No such file or directory", and `git ls-files` lists neither script.

**13. Minor: the first commit's contents and cited IDs disagree**
- **Where:** Step 8
- **What:** Commit 1 contains "the specs" but cites only TKT-014 and TKT-015. The CLI and LOG spec edits would either land uncited and ahead of their code, or belong in commit 2.
- **Evidence:** The step 1 table includes CLI-001, CLI-006, CLI-009 and LOG-001, which step 8 cites only in commit 2.

## PARAPHRASE

**What the document proposes.** Overdue is worked out whenever tickets are read, and is never saved as a state or event. `list` stays in ID order but shows `OVERDUE` instead of the state for unclosed tickets past their due time. A new `overdue` command prints only those tickets in the same line format. Spec edits need sign-off first, followed by the service rule, CLI wiring, unit tests, a first CLI test suite and doc updates.

I can't paraphrase three parts as one consistent design:
- **Sort order:** the prose says due time, but the step 2 code says creation time.
- **Exact due time:** the spec text says not overdue, but the code says overdue.
- **P3 deadline:** the plan points to TKT-005 and leaves the SLA table untouched, but adds its own table with a different P3 value.

**How the existing system works, according to the document alone.** ticketdesk is a local command-line tool that runs one command per invocation. It rebuilds all tickets by replaying an append-only log of `created`, `assigned` and `closed` events. The service holds the ticket rules and gives each replayed ticket a due time based on its creation time and priority, while the CLI only parses and prints. `list` prints every ticket in ID order with the state padded to 8 characters, and writes nothing to the log. The CLI has no tests, and corrupt logs or unknown priorities surface as tracebacks.

I can't paraphrase two parts of this:
- **Missing subcommand:** step 3 says it falls through to `list`, while A7 says it exits 2.
- **Test runner:** the conventions section says pytest, while the baseline ran `make test`.