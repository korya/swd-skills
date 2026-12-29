Not ready for sign-off: three Blockers, three Majors and six Minors. I ran the 7 existing tests (pass) and the plan's e2e sequence against today's code in a temp dir; the repo is untouched.

## FINDINGS

**1. Blocker: `is_overdue` never checks for closed**
- Where: Step 2 code, `is_overdue` (plan lines 81-83).
- What: The body is `return now > self.due_at`, with no state check. `svc.overdue()` would therefore return closed past-due tickets, and `ticketdesk overdue` would print them (labelled `closed`).
- Evidence: The method's own docstring says "past the due time and not closed", and the Approach summary (line 13) and TKT-014 draft ("A `closed` ticket is never overdue") say the same. Assumption A3 reports "After close it is not", so the experiment cannot have run this code. The e2e expectation "`overdue` # only #3" after `close 2` would fail.

**2. Blocker: `store._clock` does not exist**
- Where: Step 2, `now()` (line 88) and the sentence under the code (line 97).
- What: The plan reads `self.store._clock()` and says the store keeps its clock in "the private attribute `_clock` (`ticketdesk/store.py:16`)". The attribute is public and named `clock`, so `now()` raises `AttributeError` on every `list` and `overdue`.
- Evidence: `ticketdesk/store.py:16` is `self.clock = clock`. The plan contradicts itself: line 187 says `now()` "calls `store.clock()`" and Step 4 uses `self.store.clock.now`.

**3. Blocker: CLI-010 draft says exit code 1; the rest of the plan says 0**
- Where: Step 1, proposed CLI-010 text (lines 70-71).
- What: The text up for sign-off says "With no overdue tickets it prints nothing and exits with code 1." Nothing in Step 3 returns 1, and the test plan asserts 0, so the user would sign a spec the plan neither builds nor tests.
- Evidence:
  - Test plan line 213: "`overdue` on a missing log prints nothing, exits 0".
  - Counterfactual line 252: "Nothing else changes: … exit codes".
  - `docs/product-specs/cli.md:56` (CLI-008): a successful command exits 0.
  - Today `list` on a missing log exits 0 (ran it: `rc=0`).

**4. Major: tie-break arithmetic is wrong, in A6 and in the unit test**
- Where: Assumptions table A6 (line 151); Test plan, tie case (line 205).
- What: A P2 at `a` and a P1 at `a + 12h` do not share a due time; the tie needs `a + 20h`. The test as written yields `[P1, P2]`, which is `[2, 1]` by ID, so its ID-order assertion fails.
- Evidence:
  - `ticketdesk/sla.py:3` gives P1 = 4 h and P2 = 24 h. P2 is due at `a + 24h`; P1 at `a + 12h` is due at `a + 16h`.
  - A6 also says "a P2 created 22 hours ago" is "due 6 hours ago". That is −22 + 24 = +2 h, so not overdue at all.
  - The prototype output `(2, -6.0)` implies the P2 was created 30 h ago, so the A6 text and the pasted output disagree.

**5. Major: Step 6 claims the doc edits need no sign-off; the cited line says they do**
- Where: Step 6, first sentence (line 127); also the Headline's "blocking decision is sign-off on six spec edits".
- What: The plan says "`AGENTS.md:93` limits the confirmation rule to product specs". It does not, so the three `docs/architecture.md` edits (and arguably the `AGENTS.md` ones) are also gated.
- Evidence:
  - `AGENTS.md:93`: "Doc changes need user confirmation. Do not silently rewrite specs or architecture."
  - `docs/README.md:39`: "Never silently update a spec or an architecture doc."
  - `docs/guidelines.md:55`: update `architecture.md` "with user confirmation".
  - `docs/guidelines.md:78`: "Confirm every doc change with the user."

**6. Major: Step 3 puts the overdue rule in the CLI; the cited lines forbid it**
- Where: Step 3, second bullet and line 110; Conventions bullet at line 186.
- What: `_line` re-implements the rule (`t.state in ("open", "assigned") and now > t.due_at`) "so display does not depend on a service method", and cites `docs/architecture.md:36-38` in support. Those lines say the opposite, and the plan's own conventions bullet claims "Step 3 only picks a label".
- Evidence:
  - `docs/architecture.md:36-37`: "It holds no ticket rules."
  - `docs/guidelines.md:52-53`: "A ticket rule in the CLI … is a layer crossing."
  - The two copies already disagree: the CLI copy checks state and `Ticket.is_overdue` does not (finding 1).

**7. Minor: cited experiment scripts are not in the repo**
- Where: Assumptions A2 to A8, Risks (first bullet).
- What: `scratch/exp1_prototype.py` and `scratch/exp2_fake_clock.py` do not exist, so their results cannot be re-run. I reproduced A2, A7 and A8 by hand and they hold; A3 and A6 are contradicted (findings 1 and 4).
- Evidence: `ls scratch` gives "No such file or directory"; `git status --short --ignored` shows only `plan.md`.

**8. Minor: Step 6 misses other places that go stale**
- Where: Step 6 list.
- What: It updates `architecture.md:103` and `AGENTS.md:116`, but leaves other statements that the CLI is untested and other test-file listings.
- Evidence:
  - `docs/guidelines.md:10-11`: "The CLI has no tests today."
  - `docs/architecture.md:94-96`: the test file tree, without `test_cli.py`.
  - `AGENTS.md:47`: "unittest suites for the service and the store".
  - `AGENTS.md:115`: "Tests for the service and the store."

**9. Minor: the cost claim is inaccurate**
- Where: Risks, last bullet (line 241).
- What: "Each command still replays the whole log once and reads the clock once more" holds only for `list` and `overdue`. The write commands replay twice today, and Step 2 itself says they read the clock no more often than today.
- Evidence: `ticketdesk/tickets.py:59,61` (create), `:64,70` (assign), `:73,79` (close) each replay twice.

**10. Minor: the e2e fixture line breaks LOG-005 key order**
- Where: Test plan, e2e `printf` (line 225).
- What: The hand-written `assigned` event has keys `at, id, kind, assignee`, which is not alphabetical. Replay does not care, but the fixture is not a spec-conformant log.
- Evidence: `docs/product-specs/event-log.md:38`: "keys sorted alphabetically".

**11. Minor: a citation is stretched**
- Where: Conventions, "Migrations, ports, URLs, async work" (line 194).
- What: `docs/architecture.md:64-65` is cited for "no database, network, or background jobs". Those lines say only "no auth, no network"; database and background jobs are not mentioned there.
- Evidence: `docs/architecture.md:64-65`.

**12. Minor: the first commit would state things not yet true**
- Where: Step 7 (line 139) with Step 6.
- What: The spec-and-doc commit would land "the CLI now has tests" and a new test count before the code commit exists, so the docs and the implementation disagree at that commit.
- Evidence: `docs/README.md:37-38` says docs are "kept in sync with the implementation"; `AGENTS.md:102` currently says "7 unittest cases", which matches today's run.

Everything else I checked held: the remaining file and line citations, the "six spec edits" count, the next free IDs, the 2023-11-14 date, the `OVERDUE` padding, the e2e due times (1700014400 and 1700159200), the 5-line `wc -l`, the A8 error text and the one-commit, one-branch sweep.