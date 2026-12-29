## FINDINGS

**1. Blocker: P3 tickets become overdue 24 hours early**
- **Where:** Step 2, first and second bullets (lines 38-39). "Codebase sweep, Duplicate logic" (line 106).
- **What:** The plan adds `OVERDUE_HOURS = {"P1": 4, "P2": 24, "P3": 48}`, but the project's P3 target is 72 hours. A P3 ticket would show `OVERDUE` from hour 48 to hour 72, before its due time. This also contradicts the plan's own TKT-014, which defines due time by TKT-005.
- **Evidence:** `ticketdesk/sla.py:3` has `"P3": 72`, and so does `docs/product-specs/tickets.md:44`. I ran the plan's rule on a P3 ticket created 50 hours ago. The plan's rule returned `True`; `now > due_at` returned `False`.

**2. Blocker: `overdue` sorts by creation time, not due time**
- **Where:** Step 2, third bullet (line 40).
- **What:** The sort key is `(t.created_at, t.id)`. The request says "oldest due first", and the plan's TKT-015 says "sorted by due time ascending". The two orders differ whenever priorities are mixed.
- **Evidence:** Line 40 disagrees with line 31. Take a P3 created 73 hours ago (due 1 hour ago) and a P1 created 6 hours ago (due 2 hours ago). The P1 must come first, but sorting by `created_at` puts the P3 first.

**3. Blocker: the boundary operator contradicts the spec**
- **Where:** Step 2, second bullet (line 39).
- **What:** The code uses `now >=` due time, so a ticket is overdue at its exact due time. The rest of the plan says it is not.
- **Evidence:** Line 39 disagrees with line 9 ("later than"), line 30 ("At the due time exactly, it is not overdue"), line 74 (`[]` at the due time), line 114 and line 178. For a P1 exactly 4 hours old, the plan's rule returned `True`.

**4. Major: a second SLA table duplicates `sla.py`, and `due_at` is ignored**
- **Where:** Step 2 (lines 38-39), and lines 11 and 106.
- **What:** Every replayed ticket already carries `due_at`, as the plan's own A1 confirms. The plan recomputes it from a private table anyway, so a future SLA change would silently miss overdue. The rule should be `now > self.due_at`. Line 11 says the SLA table stays untouched, and the sweep reports no duplicate logic, without mentioning that step 2 creates a second table.
- **Evidence:** `ticketdesk/tickets.py:36` sets `t.due_at`. `docs/architecture.md:54-56` says a separate module "keeps the table in one place". `docs/architecture.md:123-124` says the service "keeps calling one function for the due time".

**5. Major: the new CLI tests use pytest, which the project does not use, so CI would skip or fail them**
- **Where:** Step 5 (line 51), step 7 (line 58), Conventions first bullet (line 90).
- **What:** The plan claims the convention is that "the suite runs under `pytest`". The project uses `unittest`, and CI runs `make test`. pytest-style functions with `tmp_path` are not collected by `unittest`, so CI would stay green without running them. An `import pytest` would break CI, which installs nothing.
- **Evidence:**
  - `AGENTS.md:22` (one of the lines the plan cites) says `unittest`, `make test`. `Makefile:3`, `docs/architecture.md:80` and `.github/workflows/ci.yml:11-12` agree.
  - In a temporary directory, a failing `def test_x(tmp_path)` gave `Ran 0 tests` under `unittest discover`. Adding `import pytest` gave `FAILED (errors=1)`.
  - `python3 -m pytest --version` gives `No module named pytest` on this machine.

**6. Major: CLI-009 is already taken**
- **Where:** Step 1 table (line 34). Also lines 62, 98, 128 and 129.
- **What:** The plan labels CLI-009 as new, but it already exists. The next free number is CLI-010. Reusing the ID breaks the stable-ID rule and makes every planned citation ambiguous.
- **Evidence:** `docs/product-specs/cli.md:58` reads "CLI-009: Ticket ID is an integer". `docs/README.md:27-28` says IDs are stable and a new spec gets the next free number.

**7. Major: the E3 ordering example is wrong, and a unit test is built on it**
- **Where:** A4 (line 72), and the unit test "matching E3" (line 118).
- **What:** The plan says a P3 created 80 hours ago (ID 1) and a P1 created 6 hours ago (ID 2) sort as `[2, 1]` by due time. The P3 was due 8 hours ago and the P1 was due 2 hours ago, so the correct order is `[1, 2]`. A test expecting `[2, 1]` from this data would fail against correct code. A4's general claim is true, but this example does not show it.
- **Evidence:** Recomputed with the project's `due_at()`, the offsets are -8.0 h and -2.0 h. Sorting by due time gives `[1, 2]`, the same as by ID and by `created_at`. A P3 aged between 72 and 74 hours would show the difference.

**8. Major: no named test reliably catches the 48/72 error**
- **Where:** Test plan (lines 114-131) and the end-to-end script (lines 139-144).
- **What:** The boundary cases name no priority. The examples that do use P3 are 80 and 100 hours old, which is past both 48 and 72. The plan needs a P3 case between 48 and 72 hours, or a boundary test for each priority.
- **Evidence:** Line 72 uses 80 h and line 142 uses `100*3600`. Lines 114-115 say only "a ticket".

**9. Minor: a false claim about the missing subcommand**
- **Where:** Step 3, last bullet (line 47).
- **What:** The plan says a missing subcommand reaches the `list` branch today because the subparsers are not marked required. They are, and argparse exits first. Changing `else` to `elif` is harmless, but this reason for it is false.
- **Evidence:** `ticketdesk/cli.py:14` has `required=True`. Running with no command printed `the following arguments are required: cmd` and exited 2. The plan's A7 (line 75) also says no command exits 2.

**10. Minor: the counterfactual verdict does not hold**
- **Where:** Counterfactual (lines 162-172).
- **What:** It says "Confirmed with gaps" and that the only gaps are format choices. Step 2 as written fails the criteria "lists only overdue tickets" and "oldest due time first".
- **Evidence:** Findings 1, 2 and 3.

**11. Minor: the evidence scripts are not available**
- **Where:** A3 to A8 (lines 71-76).
- **What:** The plan cites `scratch/exp1_crafted_log.py` and `scratch/exp2_clock_and_argparse.py`, which are not in the repository. A reviewer cannot check E1 to E5 or the Python 3.12.16 rerun. This matters more because E3's reported result is wrong.
- **Evidence:** `ls scratch` gives "No such file or directory", and `git log --all -- scratch` is empty.

**12. Minor: step 6 misses doc lines that become stale**
- **Where:** Step 6 (lines 53-56).
- **What:** These lines describe test coverage or list commands and are not in the plan:
  - `docs/guidelines.md:10-11`: "The CLI has no tests today"
  - `AGENTS.md:47`: "unittest suites for the service and the store"
  - `AGENTS.md:115`: "Tests for the service and the store"
  - `AGENTS.md:103-106`: the example commands, which would lack `overdue`
- **Evidence:** The lines above, compared with step 6. The guidelines line matters most because it would become false.

**13. Minor: the CLI reads its own clock, and the plan does not discuss it**
- **Where:** Approach summary (line 9), step 3 (line 46).
- **What:** The project already has an injectable clock on the store. The plan adds a second time source with `time.time()` in the CLI and does not compare the two. INV-005 covers only event timestamps, so this breaks no invariant, but it is a design choice the sign-off should see.
- **Evidence:** `ticketdesk/store.py:14-16` and `docs/architecture.md:49-50` describe the injectable clock. `docs/architecture.md:68-69` says timestamps and due times come "from the store's clock, never from the caller".

**14. Minor: the commit split puts CLI and log specs in the wrong commit**
- **Where:** Step 8 (lines 60-63).
- **What:** The first commit holds "the specs" but cites only TKT-014 and TKT-015. The CLI-001, CLI-006, new CLI and LOG-001 text would either land there uncited and before its code, or belong to the second commit, which does not mention spec edits.
- **Evidence:** Line 61 compared with line 62. `docs/guidelines.md:85-87` asks for one logical change per commit, with spec IDs.

**15. Minor: no regression test for running with no subcommand**
- **Where:** Integration tests (line 130).
- **What:** Only `bogus` is tested. CLI-001 also covers the missing subcommand, and step 3 edits the branch the plan believes handles it.
- **Evidence:** `docs/product-specs/cli.md:15-16` covers both cases.

**Checked and sound:**
- The baseline of 7 passing tests, the single commit and branch, and the six-row spec count.
- The 8-character column fits `OVERDUE`.
- The end-to-end script's expected output, traced by hand and not run against an implementation.

## PARAPHRASE

**What the document proposes.** Overdue is worked out whenever tickets are read, and is never saved as a state or an event. An unclosed ticket past its due time shows `OVERDUE` in place of its state in `list`, which keeps its ID order. A new `overdue` command prints only those tickets in the same line format, earliest due first, with ties broken by ID. The rule goes in the ticket service, while the CLI supplies the current time and picks the label. Spec edits need approval before any code, and new unit and CLI tests come with the change.

I cannot give one consistent paraphrase of the overdue rule or the sort order. The summary and spec table say "strictly after the TKT-005 due time, sorted by due time". Step 2 says "at or after a separately computed time, sorted by creation time".

**How the existing system works, according to the document alone.** Ticketdesk is a local command-line tool that runs one command per invocation, with four subcommands: create, assign, close and list. It keeps an append-only log of created, assigned and closed events, and rebuilds all tickets by replaying the whole log each time. Each rebuilt ticket has a creation time, a priority and a due time derived from the priority's hours. Ticket rules live in the service, and the CLI only parses and prints. Listing writes nothing, unknown priorities and corrupt lines surface as tracebacks, and the CLI has no tests.

The document's account conflicts with itself on what happens when no subcommand is given: step 3 says it reaches `list`, and A7 says it exits 2. Its claim that the suite runs under pytest also conflicts with its own baseline, which used `make test`.