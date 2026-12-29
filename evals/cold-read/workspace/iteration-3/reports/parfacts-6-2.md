Fact check is done: the plan is not ready to sign. It has three Blockers, all in the text or code you would be approving, plus three Majors and five Minors.

Everything else I checked held up: the other cited lines, names and values match the repo, and the e2e due times, the 5-line `wc -l` count and the 2023-11-14 date recompute correctly. The 7 existing tests pass.

## FINDINGS

**1. Blocker — `now()` reads an attribute that does not exist**
- Where: Step 2, the code block and the sentence below it ("private attribute `_clock` (`ticketdesk/store.py:16`)").
- What: The store's clock is the public attribute `clock`, so `self.store._clock()` raises `AttributeError` and both `list` and `overdue` crash. The plan also disagrees with itself: Step 4 uses `self.store.clock.now` and the conventions section says `store.clock()`.
- Evidence: `ticketdesk/store.py:16` is `self.clock = clock`. Calling `store._clock()` gives `'EventStore' object has no attribute '_clock'`.

**2. Blocker — `is_overdue` omits the closed check, so `overdue` lists closed tickets**
- Where: Step 2, `Ticket.is_overdue`.
- What: The body is `return now > self.due_at`, while its own docstring, the Approach summary and TKT-014 all say "not closed". `list` hides the gap because `_line` re-checks the state, but `overdue` would print closed past-due tickets.
- Evidence: Running the Step 2 filter on a closed P1 and an open P2, both past due, returns `[(2, 'closed'), (1, 'open')]`. This breaks the plan's own e2e line "`overdue` # only #3" after `close 2`, and assumption A3 "After close it is not."

**3. Blocker — the CLI-010 text says exit code 1, everything else says 0**
- Where: Step 1, proposed CLI-010: "With no overdue tickets it prints nothing and exits with code 1."
- What: The spec text up for sign-off contradicts the test plan, the Step 3 code path, and the existing CLI-008.
- Evidence:
  - Test plan: "`overdue` on a missing log prints nothing, exits 0 … (CLI-010, LOG-006)".
  - `docs/product-specs/cli.md:56`: "A command that succeeds exits with code 0."
  - `ticketdesk/cli.py:34`: `return 0`.
  - The Counterfactual table lists "exit codes" under "Nothing else changes".

**4. Major — the tie-break test does not produce a tie**
- Where: Test plan, unit case 5 ("Create a P2 ticket, move the clock 12 hours, then create a P1 ticket").
- What: P2 is due at `a + 24h` and a P1 created at `a + 12h` is due at `a + 16h`, so the due times differ by 8 hours. The P1 ticket (ID 2) sorts first and the "ID order" assertion fails; the offset has to be 20 hours.
- Evidence: `ticketdesk/sla.py:3` (`P1: 4, P2: 24`). A simulation with the fake clock gives `P2 due − P1 due = 8.0 h`.

**5. Major — Step 6 misquotes the confirmation rule**
- Where: Step 6 ("These edits need no sign-off, because `AGENTS.md:93` limits the confirmation rule to product specs"), and the conventions bullet "every spec change needs user confirmation".
- What: The cited line covers all doc changes and names architecture explicitly. The `docs/architecture.md` edits in Step 6 need sign-off, and arguably the `AGENTS.md` ones do too.
- Evidence:
  - `AGENTS.md:93`: "Doc changes need user confirmation. Do not silently rewrite specs or architecture."
  - `docs/README.md:39`: "Never silently update a spec or an architecture doc."
  - `docs/guidelines.md:55`: "Update `docs/architecture.md` after landing, with user confirmation."
  - `docs/guidelines.md:78`: "Confirm every doc change with the user."

**6. Major — Step 3 puts the overdue rule in the CLI, against its own citation**
- Where: Step 3, bullet 2 and the closing sentence citing `docs/architecture.md:36-38`; conventions bullet "Step 3 only picks a label".
- What: `_line` re-implements the rule (`t.state in ("open", "assigned") and now > t.due_at`), "so display does not depend on a service method". The cited lines forbid exactly that, and the two copies already disagree (finding 2).
- Evidence:
  - `docs/architecture.md:37`: "It holds no ticket rules."
  - `docs/guidelines.md:52-53`: "A ticket rule in the CLI … is a layer crossing."
  - Approach summary: "The service … gets the overdue rule."

**7. Minor — A6's arithmetic is wrong and contradicts the prototype output**
- Where: Assumptions table, A6.
- What: A P2 created 22 hours ago is due 2 hours from now, not 6 hours ago, and "P1 at `a + 12h` equals P2 at `a`" is false (16h vs 24h). The prototype output shows #2 at `-6.0`, which needs a P2 created 30 hours ago.
- Evidence: `ticketdesk/sla.py:3`; plan line 163, `overdue sorted: [(5, -128.0), (1, -6.0), (2, -6.0)]`.

**8. Minor — the cited experiments are not in the repo**
- Where: Assumptions A2–A8 and the first risk (`scratch/exp1_prototype.py`, `scratch/exp2_fake_clock.py`).
- What: There is no `scratch/` directory, so the prototype output and the "P3 set to 1 hour" result cannot be checked. I reproduced A7 and A8 by hand and they hold; the prototype evidently did not run the Step 2 code, since its sorted list omits closed #3.
- Evidence: `ls scratch` gives "No such file or directory"; `git status` shows only `plan.md` untracked.

**9. Minor — Step 6 misses other places that say the CLI is untested or list the test files**
- Where: Step 6, bullet 3.
- What: After `tests/test_cli.py` lands, four more passages go stale.
- Evidence:
  - `docs/guidelines.md:10-11`: "The CLI has no tests today."
  - `docs/architecture.md:94-96`: the test file layout.
  - `AGENTS.md:47`: "unittest suites for the service and the store".
  - `AGENTS.md:115`: "Tests for the service and the store."

**10. Minor — "each command replays the whole log once" is not true today**
- Where: Risks, last bullet.
- What: `create`, `assign` and `close` each replay twice, and only `list` and `overdue` gain a clock read. The conclusion that cost is unchanged still holds.
- Evidence: `ticketdesk/tickets.py:59` and `:61` (create); `:64` and `:70` (assign); `:73` and `:79` (close).

**11. Minor — the e2e fixture line breaks LOG-005 key order, and the two-commit citation is thin**
- Where: Test plan e2e `printf`, third line; Step 7 "Make two commits (`docs/guidelines.md:85`)".
- What: The `assigned` line puts `assignee` last, though LOG-005 requires sorted keys; replay does not care, but it is a fixture that violates a spec. Separately, line 85 says "One logical change per commit" and the "Make two commits" wording on line 86 is about unrelated cleanup, so neither mandates a spec/code split.
- Evidence: `docs/product-specs/event-log.md:38`; `docs/guidelines.md:85-86`.