Fact-check done: every cited file opened, numbers recomputed, experiments re-run where possible. Nothing in the repo or the document was changed. Three statements make the result wrong as written, and four more will cost rework.

## FINDINGS

**1. Blocker: `is_overdue` never checks the state**
- Where: Step 2 code block, plan.md:81-83; also Approach summary, plan.md:13.
- What: The docstring and the summary say "not closed", but the body is only `return now > self.due_at`. `overdue()` filters with it, so a closed past-due ticket is listed, with state `closed`.
- Evidence: Running the plan's method verbatim in memory (create P1, close it, query after due) gives `overdue() -> [(1, 'closed')]`. This contradicts the proposed TKT-014 at plan.md:58 ("A `closed` ticket is never overdue") and the e2e expectation at plan.md:229 ("only #3").

**2. Blocker: proposed CLI-010 says exit code 1, everything else says 0**
- Where: Step 1 spec text, plan.md:70-71.
- What: The text up for sign-off reads "With no overdue tickets it prints nothing and exits with code 1". The plan's own test and the existing code path expect 0, so signing it off as written approves a behaviour the plan does not build.
- Evidence:
  - plan.md:213: "`overdue` on a missing log prints nothing, exits 0".
  - plan.md:252: "Nothing else changes: … exit codes".
  - `ticketdesk/cli.py:34` returns 0 after the command branch, and step 3 does not change it.
  - `docs/product-specs/cli.md:56` (CLI-008): a command that succeeds exits 0.
  - Exit code 1 is also what a corrupt-log traceback gives today (`cli.md:50-52`), so the two cases would be indistinguishable.

**3. Blocker: the tie-break test recipe and assumption A6 use the wrong arithmetic**
- Where: Test plan, plan.md:205; Assumption A6, plan.md:151.
- What: "Create a P2 ticket, move the clock 12 hours, then create a P1 ticket" does not give equal due times; the gap must be 20 hours (24 − 4). A6's example is wrong the same way.
- Evidence:
  - `ticketdesk/sla.py:3`: `SLA_HOURS = {"P1": 4, "P2": 24, "P3": 72}`.
  - P2 at `a` is due at `a+24h`; P1 at `a+12h` is due at `a+16h`.
  - Running the recipe with the fake clock gives a due gap of about 8 hours and the order `[2, 1]`, so a test asserting ID order fails.
  - A6 says "a P2 created 22 hours ago" is "due 6 hours ago"; −22 + 24 = +2, so it is due in 2 hours and not overdue. It would need to be created 30 hours ago.
  - A6 also disagrees with the prototype output at plan.md:163, which shows #2 at −6.0.

**4. Major: the store has no `_clock` attribute**
- Where: Step 2, plan.md:88 and plan.md:97.
- What: `now()` calls `self.store._clock()`, and the prose says the store keeps its clock "in the private attribute `_clock` (`ticketdesk/store.py:16`)". The attribute is public and named `clock`, so `list` and `overdue` both crash.
- Evidence:
  - `ticketdesk/store.py:16`: `self.clock = clock`.
  - Running it: `'EventStore' object has no attribute '_clock'`.
  - The plan contradicts itself: plan.md:187 says `now()` "calls `store.clock()`", and plan.md:116 says to set `self.store.clock.now`.

**5. Major: step 6 claims its doc edits need no sign-off; the cited line says the opposite**
- Where: Step 6, plan.md:127; also the Headline, plan.md:8 ("six spec edits").
- What: The plan says "`AGENTS.md:93` limits the confirmation rule to product specs". It does not, so the edits to `docs/architecture.md` and `AGENTS.md` are also gated, and the headline understates the sign-off scope.
- Evidence:
  - `AGENTS.md:93`: "Doc changes need user confirmation. Do not silently rewrite specs or architecture."
  - `docs/README.md:39`: "Never silently update a spec or an architecture doc."
  - `docs/guidelines.md:55`: update `architecture.md` "with user confirmation".
  - `docs/guidelines.md:78`: "Confirm every doc change with the user."

**6. Major: step 3 puts the overdue rule in the CLI and cites the passage that forbids it**
- Where: Step 3, plan.md:106 and plan.md:110; Conventions, plan.md:186.
- What: `_line` re-implements the rule (`t.state in ("open", "assigned") and now > t.due_at`) "so display does not depend on a service method". The plan cites `docs/architecture.md:36-38` in support and says "Step 3 only picks a label"; both statements are false.
- Evidence:
  - `docs/architecture.md:37`: "It holds no ticket rules."
  - `docs/guidelines.md:52-53`: "A ticket rule in the CLI … is a layer crossing."
  - plan.md:12 says the service gets the rule.
  - The two copies already disagree (finding 1), which is why `list` would be right while `overdue` is wrong.

**7. Major: the cited experiment scripts are not in the repository**
- Where: Assumptions A2 to A8, plan.md:147-153; prototype output, plan.md:157-164; first risk, plan.md:237.
- What: `scratch/exp1_prototype.py` and `scratch/exp2_fake_clock.py` do not exist, so the "Confirmed" results and the prototype output cannot be re-checked. One of them (A6) is demonstrably misreported.
- Evidence:
  - `ls scratch` gives "No such file or directory"; `git ls-files` lists no scratch path.
  - I reproduced A7 (missing log: `list` exits 0, no file created) and A8 (exit 2, exact "invalid choice" message) by hand.
  - A1 matches `ticketdesk/tickets.py:35-36`, and A2's `'OVERDUE '` is 7 characters padded to 8.
  - A3, A4, A5 and the SLA-edit observation remain unverified.

**8. Minor: step 6 leaves stale statements in docs it does not list**
- Where: Step 6, plan.md:129-134.
- What: After `tests/test_cli.py` lands, three more passages are false and no step updates them.
- Evidence:
  - `docs/guidelines.md:10-11`: "The CLI has no tests today."
  - `docs/architecture.md:94-96`: the layout lists only `test_tickets.py` and `test_store.py`.
  - `AGENTS.md:47`: "unittest suites for the service and the store".

**9. Minor: "Cost stays the same" misstates today's behaviour and contradicts step 2**
- Where: Risks, plan.md:241.
- What: "Each command still replays the whole log once and reads the clock once more" is wrong on both counts.
- Evidence:
  - `create`, `assign` and `close` each replay twice today (`ticketdesk/tickets.py:59` and `:61`, `:64` and `:70`, `:73` and `:79`).
  - plan.md:77 says the write commands read the clock "no more often than today"; only `list` and `overdue` gain a clock read.

**10. Minor: the e2e fixture line breaks LOG-005 key order**
- Where: Test plan, plan.md:225.
- What: The hand-written `assigned` event has its keys as `at, id, kind, assignee`, which is not alphabetical. Replay accepts it, but the fixture is not a log the product would write.
- Evidence: `docs/product-specs/event-log.md:38`: "keys sorted alphabetically"; `ticketdesk/store.py:22` uses `sort_keys=True`.

**11. Minor: "`now()` is the one place that reads it" is not true of the clock**
- Where: Step 2, plan.md:97.
- What: The store reads its own clock on every append; `now()` would be the only read outside the store.
- Evidence: `ticketdesk/store.py:20`: `record["at"] = self.clock()`.

**12. Minor: the citation for "make two commits" does not say that**
- Where: Step 7, plan.md:139.
- What: The cited line asks for one logical change per commit; the "two commits" wording on the next line is about unrelated cleanup, not about splitting spec from code.
- Evidence: `docs/guidelines.md:85`: "One logical change per commit."; `:86`: "Do not bundle a feature with unrelated cleanup. Make two commits."

**13. Minor: commit citations omit two of the six changed specs**
- Where: Step 7, plan.md:140.
- What: The commit messages cite TKT-014, TKT-015, CLI-006 and CLI-010, but step 1 also changes CLI-001 and LOG-001.
- Evidence: plan.md:47 and plan.md:50 against plan.md:140.

## Checked and correct

- **Line citations:** all other file and line references match the code and docs. That covers `cli.py:15-18`, `:28`, `:29`; `sla.py:6-9`; `store.py:26-27`; `tickets.py:35-36`; `test_tickets.py:8-14`; `Makefile:2-5`; `ci.yml:11-12`; `pyproject.toml:5`, `:7-8`; the `AGENTS.md` and `docs/` lines; and `cli.md:14`, `:41`, `:50-52`.
- **Spec numbering:** TKT-014, TKT-015 and CLI-010 are the next free IDs.
- **Numbers:** the suite has 7 tests and passes; 1 700 000 000 is 2023-11-14 UTC; the e2e due times 1700014400 and 1700159200 are right; the `wc -l` count of 5 is right.
- **Repository state:** one commit `d2149df`, one branch `main`, and no existing mention of "overdue".