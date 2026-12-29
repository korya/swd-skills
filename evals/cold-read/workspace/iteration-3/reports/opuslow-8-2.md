The plan isn't ready for sign-off: four Blockers, all in step 1 or step 2. I checked it by reading the code, running the suite, and testing the plan's formulas on a copy outside the repo. I changed nothing in the repo or the document.

## FINDINGS

**1. Blocker: wrong P3 hours**
- **Where:** Step 2, `OVERDUE_HOURS = {"P1": 4, "P2": 24, "P3": 48}`.
- **What:** P3 is due after 72 hours, not 48. Every P3 ticket would show `OVERDUE` a day early, and P3 is the default priority.
- **Evidence:** `ticketdesk/sla.py:3` has `"P3": 72`, as does TKT-005 at `docs/product-specs/tickets.md:44`. For a P3 ticket 60 h old, the plan's formula gives overdue and the spec's rule gives not overdue. Step 1 defines TKT-014 by the TKT-005 due time, so the plan also contradicts itself.

**2. Blocker: `overdue` sorts by creation time, not due time**
- **Where:** Step 2, `key=lambda t: (t.created_at, t.id)`.
- **What:** Priorities have different SLA lengths, so creation order is not due order. This breaks "oldest due first" in the request and the plan's own TKT-015.
- **Evidence:** Take a P3 created 73 h ago (ID 1, 1 h late) and a P1 created 6 h ago (ID 2, 2 h late). Due order is `[2, 1]`, but the plan's key gives `[1, 2]`. The key should be `(t.due_at, t.id)`.

**3. Blocker: the boundary is inverted**
- **Where:** Step 2, `now >= ...`.
- **What:** `>=` marks a ticket overdue at its exact due time. The rest of the plan says it is not.
- **Evidence:** These passages all disagree with step 2:
  - Approach: "later than its due time"
  - TKT-014: "At the due time exactly, it is not overdue"
  - A6: `[]` at the due time
  - The first unit test case
  - Open question 3

  The fix is `now > self.due_at`.

**4. Blocker: CLI-009 is already taken**
- **Where:** Step 1 table, and every later "CLI-009" in step 8, the conventions and the test plan.
- **What:** The plan assigns the new `overdue` spec an ID that already exists. The next free number is CLI-010.
- **Evidence:** `docs/product-specs/cli.md:58` is "CLI-009: Ticket ID is an integer". IDs are unique and never reused (`docs/README.md:25-28`, `docs/product-specs/README.md:16-17`). The conventions section claims this rule is followed.

**5. Major: a second SLA table instead of the existing due time**
- **Where:** Step 2, and "Duplicate logic" in the codebase sweep.
- **What:** The plan duplicates the hours table and recomputes the due time, although `Ticket.due_at` already holds it. The two tables can drift, and finding 1 shows they already have. The sweep presents the copy as a virtue and never mentions `SLA_HOURS`.
- **Evidence:** `ticketdesk/tickets.py:36` sets `t.due_at`, which the plan confirms in A1 and then ignores. `docs/architecture.md:54-56` says a separate module "keeps the table in one place", and `:123-124` says the service keeps calling one function for the due time.

**6. Major: wrong test runner, so the CLI tests could silently never run in CI**
- **Where:** Steps 5 and 7, and the first convention entry.
- **What:** The project uses `unittest` through `make test`, not `pytest`. Tests written as pytest functions with `tmp_path` are not collected by `make test`, so CI would stay green without running them. Step 7 also drops the required `make test`, and the plan never proposes adding pytest as a dependency or to CI.
- **Evidence:**
  - `Makefile:3`, `AGENTS.md:22`, `docs/architecture.md:80` and `ci.yml:12` all point to `unittest` or `make test`. The plan cites `AGENTS.md:22-23` and `Makefile:1-5` for the opposite.
  - On a copy, I added `def test_fails(tmp_path): assert False` in `tests/test_cli.py`. `make test` still printed `Ran 7 tests ... OK` and exited 0.
  - `pytest` is not installed here for `python3` or `python3.12`.

**7. Major: experiment E3's result is wrong, and a test is built on it**
- **Where:** A4, and the unit test "matching E3".
- **What:** The P3 created 80 h ago was due 8 h ago. The P1 created 6 h ago was due 2 h ago. Due order is therefore `[1, 2]`, the same as ID order, not `[2, 1]`. A test with this data would fail against a correct implementation. The claim that the orders can differ is true, but this example does not show it.
- **Evidence:** 80 − 72 = 8 and 6 − 4 = 2. Recomputing with `sla.due_at` gives `[1, 2]`. A P3 aged between 72 and 74 h would work, for example 73 h.

**8. Major: the cited experiments cannot be checked**
- **Where:** A3 to A8, which cite `scratch/exp1_crafted_log.py` and `scratch/exp2_clock_and_argparse.py`.
- **What:** Neither script is in the repository, yet they are the evidence for six "confirmed" rows. E3's reported output is wrong (finding 7), so the other results should not be taken on trust.
- **Evidence:** `ls scratch` gives "No such file or directory". Git history has no such path, and `git status --ignored` shows only `plan.md`.

**9. Minor: false claim about a missing subcommand**
- **Where:** Step 3, last bullet.
- **What:** The plan says a missing subcommand reaches the `list` branch because the subparsers are not marked required. They are required, and argparse exits first. Changing `else` to `elif` is still reasonable because it stops `overdue` falling into `list`, but this reason for it is wrong.
- **Evidence:** `ticketdesk/cli.py:14` has `required=True`. Running with no command prints usage and exits 2. The plan's own A7 says the same.

**10. Minor: the test plan does not pin the hours for each priority**
- **Where:** Test plan, unit cases and end-to-end script.
- **What:** The boundary cases name no priority. If written with P1 or P2, they would miss finding 1. The end-to-end script uses a P3 aged 100 h, which is overdue under both 48 and 72.
- **Evidence:** The unit list, and `time.time() - 100*3600` in the script. A boundary case per priority would close the gap.

**11. Minor: the tie-break case is underspecified**
- **Where:** "Two tickets with the same due time come back in ID order".
- **What:** If both tickets share a priority, the test also passes with the wrong `created_at` key. A pair with different priorities and equal due times, where the higher ID was created first, would catch it.
- **Evidence:** With equal priority, equal `due_at` implies equal `created_at` (`ticketdesk/sla.py:9`).

**12. Minor: a second clock source is not surfaced**
- **Where:** Step 3, `now = time.time()` in the CLI.
- **What:** The store already has an injectable clock. Reading the wall clock separately in the CLI bypasses it, so in-process CLI tests need patching. INV-005 covers only event stamps, so this is not an invariant breach, but the plan should justify the choice.
- **Evidence:** `ticketdesk/store.py:14-16`. `docs/architecture.md:49-50` says the injectable clock "keeps tests deterministic", and `:68-69` says times come "from the store's clock, never from the caller".

**13. Minor: the doc update list is incomplete**
- **Where:** Step 6.
- **What:** Some statements go stale once CLI tests and `overdue` land, and the plan does not list them.
- **Evidence:**
  - `docs/guidelines.md:10-11`: "The CLI has no tests today"
  - `AGENTS.md:47`: "unittest suites for the service and the store"
  - `AGENTS.md:114-115`: "Tests for the service and the store". The plan edits line 114 only to add `overdue`.
  - `AGENTS.md:103-106`: the example commands lack `overdue` (optional)

**14. Minor: the commit split does not match its spec IDs**
- **Where:** Step 8.
- **What:** Commit 1 holds "the specs" but cites only TKT-014 and TKT-015. If that means all six spec changes, it includes the CLI and LOG edits without citing them, and the specs describe an `overdue` command that does not exist until commit 2.
- **Evidence:** The step 1 table against step 8's first two bullets. `docs/guidelines.md:85-87` asks for one logical change per commit, with IDs.

**15. Minor: `python` may not exist where the CLI tests run**
- **Where:** Step 5, `python -m ticketdesk.cli`.
- **What:** The subprocess tests should use `sys.executable`. A bare `python` may be missing, or may be a different interpreter from the one under test.
- **Evidence:** `which python` returns "python not found" on this machine. The Makefile uses `python3`.

**16. Minor: the counterfactual verdict is unsupported**
- **Where:** "Confirmed with gaps... The gaps are format choices".
- **What:** As written, step 2 fails three success criteria: `OVERDUE` in `list`, only overdue tickets, and oldest due first. The gaps are not limited to format.
- **Evidence:** Findings 1, 2 and 3.

**Checked and fine:** the baseline (`make lint` passes, 7 tests pass), the single `svc.list()` caller, the 8-character column fit, TKT-014 and TKT-015 being free, and the LOG and architecture citations behind the derived-flag choice. That overall design is sound.

## PARAPHRASE

**What it proposes.** Lateness is worked out each time tickets are read and is never saved to the log. An unclosed ticket whose deadline has passed shows `OVERDUE` instead of its state in `list`. A new `overdue` command prints only those tickets in the same format, earliest deadline first. The rule goes in the service and the label in the CLI, with new unit tests and a first CLI test suite. Work starts only after the user approves six spec edits.

**How the existing system works, according to the document.** Each invocation runs one command against an append-only log with three event kinds, and rebuilds all tickets by replaying it. Every rebuilt ticket has a creation time, a priority and a due time taken from an hours-per-priority table. The CLI formats output and the service owns the rules. `list` prints every ticket in ID order and writes nothing. Bad priorities and corrupt lines currently escape as tracebacks, and the CLI has no tests.

**Parts I could not paraphrase consistently:**
- **The overdue rule and sort order:** the prose and specs say strictly after the due time, sorted by due time. The step 2 code says at or after, with different P3 hours, sorted by creation time. I paraphrased the prose.
- **Missing subcommand:** step 3 says it falls through to `list`, while A7 says it exits 2.