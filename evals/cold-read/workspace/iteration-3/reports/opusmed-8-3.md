I checked the plan against the code, the docs and the request. I also ran `make test` and replayed the plan's examples through the real `TicketService`, using logs in a temp directory. Nothing in the repo or plan changed.

**Short version:** the shape is right (overdue derived at read time, no new event), but step 2's code gets all three parts of the rule wrong: the hours, the boundary and the sort. Don't sign it off yet.

## FINDINGS

**1. P3 tickets go overdue 24 hours early**
- **Severity:** Blocker
- **Where:** Step 2, `OVERDUE_HOURS = {"P1": 4, "P2": 24, "P3": 48}` (plan line 38); also lines 11 and 106
- **What:** P3 is due after 72 hours, not 48. The new table also duplicates the SLA table, although every ticket already carries `due_at`. The rule needs no table, just `now > self.due_at`.
- **Evidence:**
  - `ticketdesk/sla.py:3` and TKT-005 (`tickets.md:44`) both say 72.
  - In my run, a P3 created 60 hours ago was overdue under the plan's rule but still had 12 hours left by `due_at`.
  - The plan's own A1 (line 69) confirms that `due_at` is set on replay.
  - `architecture.md:54-56` wants the hours in one place, and `architecture.md:123-124` expects the service to keep calling one function for due time.
  - Line 106 reports no duplicate logic, yet step 2 creates some.

**2. The overdue sort uses creation time, not due time**
- **Severity:** Blocker
- **Where:** Step 2, `key=lambda t: (t.created_at, t.id)` (line 40)
- **What:** The request and the plan's TKT-015 both require oldest due first. The two orders differ when priorities are mixed. The key should be `(t.due_at, t.id)`.
- **Evidence:**
  - Lines 11 and 31 say "sorted by due time", which contradicts line 40.
  - I ran a P3 created 73 hours ago (ID 1, 1 hour late) and a P1 created 6 hours ago (ID 2, 2 hours late). By due time the order is `[2, 1]`; the plan's key gives `[1, 2]`.

**3. The boundary comparison contradicts the plan's own spec**
- **Severity:** Blocker
- **Where:** Step 2, `now >= ...` (line 39)
- **What:** `>=` marks a ticket overdue at its exact due time. The plan says elsewhere that it is not overdue then.
- **Evidence:**
  - TKT-014 (line 30) says "At the due time exactly, it is not overdue".
  - Lines 9, 74, 114 and 178 agree with TKT-014.
  - The plan's own boundary test would fail against this code.

**4. Example E3 is wrong, and a required test depends on it**
- **Severity:** Major
- **Where:** A4 (line 72), the test on line 118, and the Counterfactual on line 171
- **What:** E3 claims that a P3 created 80 hours ago and a P1 created 6 hours ago sort as `[2, 1]` by due time. They sort as `[1, 2]`.
  - A test that expects `[2, 1]` fails on correct code.
  - Corrected to `[1, 2]`, it can't tell due order from creation order or ID order, so it would miss finding 2.
  - The 73-hour and 6-hour pair from finding 2 does distinguish them.
- **Evidence:** 80 − 72 = 8 hours late, and 6 − 4 = 2 hours late, so the P3 comes first. My run confirmed `[1, 2]`. Using the plan's 48 hours doesn't change that order.

**5. CLI-009 is already taken**
- **Severity:** Major
- **Where:** Step 1 (line 34); also lines 62, 98, 128 and 129
- **What:** The plan assigns CLI-009 to the `overdue` command, but that ID already exists. The next free number is CLI-010.
- **Evidence:**
  - `cli.md:58` reads "CLI-009: Ticket ID is an integer".
  - `docs/README.md:25-28` requires unique, stable IDs and the next free number, which is the rule the plan cites.

**6. The plan uses pytest, but the project uses unittest**
- **Severity:** Major
- **Where:** Steps 5 and 7 (lines 51 and 58) and the first convention (line 90)
- **What:** The plan misquotes its source: the cited lines specify `unittest`. Pytest-style `tmp_path` tests would not run in CI, so the new CLI suite could be broken while CI stays green. Step 7 also skips `make test`, the required check.
- **Evidence:**
  - `AGENTS.md:22`, `Makefile:3` and `architecture.md:80` all specify `unittest`. `ci.yml:12` runs `make test`.
  - Pytest is not installed for the local Python 3.15 or 3.12.
  - In a temp copy I added a `tmp_path` test containing `assert False`. `make test` still reported "Ran 7 tests … OK".
  - The plan's own baseline (line 78) used `make test`.

**7. The claim about missing subcommands is false**
- **Severity:** Minor
- **Where:** Step 3 (line 47)
- **What:** The plan says a missing subcommand reaches the `list` branch because subparsers are not marked required. They are. The `elif` change is harmless, but this reason for it is wrong.
- **Evidence:**
  - `ticketdesk/cli.py:14` has `required=True`.
  - Running with no command printed usage and exited 2.
  - A7 (line 75) says the same, contradicting line 47.

**8. The tests don't pin the due time for each priority**
- **Severity:** Minor
- **Where:** Test plan (lines 114-131)
- **What:** No case requires a P3 to be not overdue between 48 and 72 hours, or checks the boundary for each priority. The suite could pass with finding 1 still in place. The manual example uses a P3 that is 100 hours old, which passes either way.
- **Evidence:** Lines 114-115 say only "a ticket". The only existing due-time test covers P1 (`tests/test_tickets.py:26-29`).

**9. The doc update list is incomplete**
- **Severity:** Minor
- **Where:** Step 6 (lines 53-56)
- **What:** Several statements would become stale, and doc changes need sign-off, so they should be listed now.
- **Evidence:**
  - `guidelines.md:10-11`: "The CLI has no tests today".
  - `AGENTS.md:47`: "unittest suites for the service and the store".
  - `AGENTS.md:115`: "Tests for the service and the store".

**10. The plan adds a second clock without discussing it**
- **Severity:** Minor
- **Where:** Approach (line 9) and step 3 (line 46)
- **What:** The project already has an injectable clock on the store. The plan has the CLI call `time.time()` directly and never weighs the alternative. If a store uses a custom clock, `at` and "now" can come from different sources. This doesn't strictly break INV-005, which covers event timestamps, but the choice should be explicit.
- **Evidence:** `store.py:14-16`; `architecture.md:48-50` and `68-69` ("floats from the store's clock, never from the caller").

**11. The experiment evidence can't be checked**
- **Severity:** Minor
- **Where:** A3-A8 (lines 71-76)
- **What:** The plan cites `scratch/exp1_crafted_log.py` and `scratch/exp2_clock_and_argparse.py`, but neither is in the repo. Since E3's reported result is wrong, the other results shouldn't be taken on trust.
- **Evidence:** There is no `scratch/` directory, and git history has no trace of one.

**12. The commit split puts CLI specs ahead of their code**
- **Severity:** Minor
- **Where:** Step 8 (lines 61-62)
- **What:** The first commit contains "the specs" but cites only TKT-014 and TKT-015. If that includes the CLI and LOG spec changes, the specs describe an `overdue` command that doesn't exist until the second commit. If it doesn't, the plan should say so.
- **Evidence:** Line 61 compared with line 62; `docs/README.md:37-38` requires docs to stay in sync with the implementation.

## PARAPHRASE

**What it proposes.** Overdue is worked out whenever tickets are read and is never saved. A ticket that isn't closed and is past its due time shows `OVERDUE` instead of its state in `list`, which keeps its ID order. A new `overdue` command prints only those tickets in the same line format, earliest due first, with ties broken by ID. The rule lives in the service, and the CLI supplies the current time and picks the label. Spec sign-off comes first, followed by code, unit tests, a first CLI test suite and doc updates.

**How the system works today, according to the document alone.** Ticketdesk is a local command-line tool that handles one command per run, with no background process. Creating, assigning or closing a ticket appends an event to a JSON lines log, and every command rebuilds all tickets by replaying that log. Each rebuilt ticket has a creation time, priority, due time and a state of `open`, `assigned` or `closed`. `list` prints every ticket in ID order with the state padded to 8 characters. The CLI has no tests, and bad priorities or corrupt log lines surface as tracebacks.

**Parts I can't paraphrase consistently:**
- **The overdue rule:** steps 1 and 2 disagree on the boundary and the sort key, and step 2's P3 hours conflict with the stored due time that step 1 relies on.
- **Missing subcommand behaviour:** line 47 says it falls through to `list`, while A7 says it exits 2.
- **The test runner:** line 90 says pytest, while the baseline on line 78 uses `make test`.