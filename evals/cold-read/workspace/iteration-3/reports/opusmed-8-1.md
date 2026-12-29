I opened every file the plan cites, ran the existing suite (7 tests, OK), and recomputed the examples. Nothing was changed. The design direction (a derived flag, no new event) is sound. Step 2 as written, though, ships the wrong rule in three ways.

## FINDINGS

**1. Blocker: the P3 deadline is 48 h instead of 72 h**
- **Where:** Step 2, line 38 (`OVERDUE_HOURS = {"P1": 4, "P2": 24, "P3": 48}`).
- **What:** P3 tickets would show `OVERDUE` a full day early. This also contradicts the plan's own TKT-014, which defines due time by TKT-005.
- **Evidence:** `ticketdesk/sla.py:3` has `"P3": 72`, and so does TKT-005 (`docs/product-specs/tickets.md:44`). For a P3 ticket created 50 h ago, the plan's rule gives overdue and the spec gives not overdue.

**2. Blocker: the `overdue` sort uses creation time, not due time**
- **Where:** Step 2, line 40 (`key=lambda t: (t.created_at, t.id)`).
- **What:** The request says "oldest due first", and TKT-015 (line 31) and line 11 agree. Priorities have different SLAs, so creation order is not due order.
- **Evidence:** Take a P3 created 73 h ago (ID 1, due 1 h ago) and a P1 created 6 h ago (ID 2, due 2 h ago). Due order is `[2, 1]`, and the plan's key returns `[1, 2]`. The key should be `(t.due_at, t.id)`.

**3. Blocker: the code contradicts the spec at the exact due time**
- **Where:** Step 2, line 39 (`now >= ...`).
- **What:** `>=` marks a ticket overdue at its due time. Every other statement in the plan says it is overdue only after that.
- **Evidence:** Line 9 says "later than its due time". Line 30 says "At the due time exactly, it is not overdue". Line 74 (A6), line 114 and open question 3 (line 178) agree. For a P1 exactly 4 h old, the plan's code returns True and the spec requires False.

**4. Major: a second SLA table duplicates `sla.py`**
- **Where:** Step 2, lines 38-39; defended at line 106.
- **What:** The plan copies the hours into `tickets.py` and recomputes a due time that each ticket already carries. This is the root cause of finding 1. `now > self.due_at` needs no table.
- **Evidence:**
  - `ticketdesk/tickets.py:36` already sets `t.due_at`, and the plan's own A1 confirms it.
  - `docs/architecture.md:54-56` says the separate module "keeps the table in one place".
  - `docs/architecture.md:123-124` puts future SLA changes in `sla.py`, which this copy would miss.
  - Line 11 says the SLA table stays untouched, without disclosing the second copy.

**5. Major: CLI-009 is already taken**
- **Where:** Step 1, line 34; repeated at lines 62, 98, 128 and 129.
- **What:** The plan calls CLI-009 new, but it exists. Reusing it would overwrite a live spec or duplicate an ID. The next free number is CLI-010.
- **Evidence:** `docs/product-specs/cli.md:58` is "CLI-009: Ticket ID is an integer". `docs/README.md:25-28` requires unique, stable IDs.

**6. Major: the plan uses `pytest`, but the project uses `unittest`**
- **Where:** Step 5 (line 51), step 7 (line 58), and the convention at line 90.
- **What:** The cited convention is false. pytest is not a project dependency, and CI does not install it. Tests written as plain functions with `tmp_path` would not be collected by CI, so the new CLI suite could silently never run.
- **Evidence:**
  - `AGENTS.md:22`, `docs/architecture.md:80` and `Makefile:3` all specify `unittest`. `ci.yml:11-12` runs `make lint` and `make test`.
  - Here, `python3 -m pytest` fails with `No module named pytest`, and Python 3.12 lacks it too.
  - A sample `tmp_path` function test under `python3 -m unittest discover` gave `Ran 0 tests`.
  - Line 78 itself reports the baseline through `make test`.
  - The project's pattern is `unittest.TestCase` with `tempfile`, and the required gate is `make lint && make test` (`AGENTS.md:88`).

**7. Major: example E3 does not show what it claims**
- **Where:** A4 (line 72), reused by the unit test at line 118 and the counterfactual at line 171.
- **What:** With a P3 created 80 h ago and a P1 created 6 h ago, the P3 was due 8 h ago and the P1 2 h ago. Due order is `[1, 2]`, the same as ID order. A test "matching E3" that expects the P1 first would fail against correct code. Corrected to `[1, 2]`, it would not catch finding 2.
- **Evidence:** Recomputed with the repo's `due_at`: `[1, 2]`, not `[2, 1]`. The 48 h table also gives `[1, 2]`. The P3 must be between 72 h and 74 h old for the example to work, such as 73 h.

**8. Major: the claim about a missing subcommand is false**
- **Where:** Step 3, line 47 ("Today a missing subcommand also reaches that branch, because the subparsers are not marked required").
- **What:** The subparsers are required, and a missing subcommand never reaches the `else`. Changing it to `elif` is still reasonable, but the stated reason is wrong. A7 (line 75) also contradicts it.
- **Evidence:** `ticketdesk/cli.py:14` has `required=True`. Running with no subcommand printed `the following arguments are required: cmd` and exited 2.

**9. Minor: the tests do not pin the threshold for each priority**
- **Where:** Test plan, lines 114-117, and the end-to-end script, lines 139-144.
- **What:** The boundary cases name no priority. Run only with P1 or P2, they would miss the 48/72 error. The end-to-end P3 is 100 h old, past both values. Name a boundary case for P1, P2 and P3.
- **Evidence:** The two tables differ only at P3 (`sla.py:3` against plan line 38).

**10. Minor: a second clock source is not discussed**
- **Where:** Approach (line 9) and step 3 (line 46).
- **What:** The CLI calls `time.time()` directly and passes it in, bypassing the store's injectable clock. An in-process CLI test with a fake clock would then see two clocks. INV-005 covers only event stamps, so it is not broken. The plan should still surface the choice, as `docs/guidelines.md:26-28` asks.
- **Evidence:** `ticketdesk/store.py:14-16` and `docs/architecture.md:49-50, 68-69` ("floats from the store's clock, never from the caller").

**11. Minor: the experiment evidence cannot be checked**
- **Where:** Assumptions A3-A8, lines 71-76.
- **What:** The plan cites `scratch/exp1_crafted_log.py` and `scratch/exp2_clock_and_argparse.py`, but neither is in the repository. E3's stated result is wrong, so the other "confirmed" results deserve a rerun or inline code.
- **Evidence:** `ls scratch` reports no such directory, and git history has no such path.

**12. Minor: the doc update list is incomplete**
- **Where:** Step 6, lines 53-56.
- **What:** Several statements would become stale or incomplete.
- **Evidence:**
  - `docs/guidelines.md:10-11`: "The CLI has no tests today".
  - `AGENTS.md:47`: "unittest suites for the service and the store".
  - `AGENTS.md:115`: "Tests for the service and the store". The plan edits only lines 114 and 116.
  - `AGENTS.md:103-106`: the command examples lack `overdue`.
  - Optionally, the feature summaries at `AGENTS.md:82` and `docs/product-specs/README.md:80`.

**13. Minor: the subprocess tests assume a `python` executable**
- **Where:** Step 5, line 51 (`python -m ticketdesk.cli`).
- **What:** `python` may be missing or point to another version. Use `sys.executable`.
- **Evidence:** `which python` returned `python not found` here. The project's docs and Makefile use `python3`.

## PARAPHRASE

**What it proposes.** Overdue is worked out whenever tickets are read and is never stored in the log. An unclosed ticket past its deadline shows `OVERDUE` instead of `open` or `assigned` in `list`. A new `overdue` command prints only those tickets in the same line format, earliest deadline first, with ties broken by ID. The rule lives in the service, and the CLI supplies the current time and picks the label. Spec edits need approval before coding, followed by unit tests, a first CLI test suite and doc updates.

**How the existing system works, according to the document.** ticketdesk is a local CLI that runs one command per invocation and rebuilds all tickets by replaying an append-only JSON lines log. The log has three event kinds: created, assigned and closed. Each replayed ticket carries its priority, creation time and a due time derived from its priority. `list` prints every ticket in ID order with an 8-character state column and writes nothing. The CLI has no tests, while service tests use a fake clock.

**Parts I could not paraphrase consistently:**
- **The overdue rule and sort order:** the prose and spec table disagree with the step 2 code (findings 1-3). I paraphrased the prose.
- **What happens with no subcommand:** line 47 says it falls through to `list`, and A7 says it exits 2 (finding 8).
- **How tests run today:** line 78 says `make test`, and line 90 says `pytest` (finding 6).