**Verdict: not ready to sign.** Three blockers: the Step 2 code crashes on a wrong attribute name, the overdue rule forgets closed tickets, and the spec text to be signed contradicts the plan's own tests on the exit code.

## FINDINGS

**1. Blocker — `now()` reads an attribute that does not exist**
- Where: Step 2, code block (line 88) and line 97.
- What: `self.store._clock()` raises `AttributeError`; the store's attribute is `clock`. Because Step 3 calls `svc.now()` in `list` too, the working `list` command would crash with a traceback, not just the new `overdue`.
- Evidence: `ticketdesk/store.py:16` is `self.clock = clock`. The plan disagrees with itself: line 97 says "private attribute `_clock`", while line 116 uses `self.store.clock.now` and line 187 says `store.clock()`.

**2. Blocker — `is_overdue` never checks the state, so closed tickets count as overdue**
- Where: Step 2, code block (lines 81-83).
- What: The docstring says "past the due time and not closed", but the body is only `return now > self.due_at`. `overdue()` would return closed-late tickets, contradicting the proposed TKT-014 and the request's "only overdue tickets".
- Evidence: In the plan's e2e sequence (line 229, "only #3"), `overdue` after `close 2` would still print `#2 [P1] closed   Old outage`. The prototype output on line 163 omits closed ticket #3, so the experiments ran different code from what the plan asks to be built.

**3. Blocker — CLI-010 says exit code 1 on an empty result; everything else says 0**
- Where: Step 1, proposed CLI-010 text (line 71).
- What: The text for sign-off says "With no overdue tickets it prints nothing and exits with code 1". Step 3 has no code for that, and the test plan asserts the opposite.
- Evidence: Line 213: "`overdue` on a missing log prints nothing, exits 0 … (CLI-010, LOG-006)". `docs/product-specs/cli.md:54-56` (CLI-008) says a successful command exits 0, and `list` with no tickets does so today. Exit 1 is also what a traceback returns (`cli.md:50-52`), so "nothing overdue" would look like a crash.

**4. Major — the overdue rule is duplicated in the CLI, a layer crossing the plan claims to avoid**
- Where: Step 3, second bullet (line 106) and line 110; conventions line 186.
- What: `_line` re-implements `t.state in ("open", "assigned") and now > t.due_at` "so display does not depend on a service method". That is a ticket rule in the CLI, and the two copies already disagree (finding 2).
- Evidence: `docs/architecture.md:36-38` says the CLI "holds no ticket rules"; `docs/guidelines.md:51-53` calls a ticket rule in the CLI a layer crossing. Line 186's "Step 3 only picks a label" is not what line 106 describes; the formatter should call `t.is_overdue(now)`.

**5. Major — Step 6 claims doc edits need no sign-off; the cited rule says the opposite**
- Where: Step 6, line 127; headline line 8.
- What: The plan says `AGENTS.md:93` limits confirmation to product specs. It does not, so the two `docs/architecture.md` edits and the `AGENTS.md` edits also need sign-off, and the headline understates the gate.
- Evidence: `AGENTS.md:93`: "Doc changes need user confirmation. Do not silently rewrite specs or architecture." `docs/README.md:39` names architecture docs explicitly, and `docs/guidelines.md:55` and `:78` say the same.

**6. Major — the tie-break test does not produce a tie**
- Where: Test plan, line 205; assumption A6, line 151.
- What: "Create a P2, move the clock 12 hours, create a P1" gives due times of a+24h and a+16h. The gap must be 20 hours (24 − 4), so the test as written fails its ID-order assertion or never exercises the tie-break.
- Evidence: `ticketdesk/sla.py:3` has P1 = 4 and P2 = 24. A6's example is also wrong: a P2 created 22 hours ago is due in 2 hours, not 6 hours ago, and its "P1 at a+12h equals P2 at a" is false.

**7. Minor — `overdue(now)` accepts a caller-supplied time**
- Where: Step 2, lines 90-92 and 98-99.
- What: The proposed TKT-014 says the current time comes from the store's clock, but the service API lets any caller pass its own. The plan's reading of INV-005 (event timestamps only) is correct; the tension is with its own spec and the architecture assumption.
- Evidence: `docs/architecture.md:68-69`: times come "from the store's clock, never from the caller".

**8. Minor — the experiment files are not in the repo**
- Where: Assumptions table A2-A8; first risk.
- What: `scratch/exp1_prototype.py` and `scratch/exp2_fake_clock.py` do not exist, so none of that evidence can be re-run.
- Evidence: `ls scratch` returns "No such file or directory". The pieces I could recheck hold: A8's argparse message, A7's missing-log behaviour, and `'OVERDUE '` at 7 characters padded to 8.

**9. Minor — the doc sweep in Step 6 misses places that go stale**
- Where: Step 6.
- What: Several lines that describe the CLI's test status or listing behaviour are not on the edit list.
- Evidence:
  - `docs/guidelines.md:10-11` ("The CLI has no tests today")
  - `docs/architecture.md:94-96` (test layout without `test_cli.py`)
  - `AGENTS.md:47` and `AGENTS.md:115` ("tests for the service and the store")
  - `docs/product-specs/event-log.md:43-44` (LOG-006 mentions only listing)

**10. Minor — the commit split makes the first commit untrue**
- Where: Step 7, line 139.
- What: Committing spec and doc text before code means the first commit's docs claim CLI tests and an `overdue` command that do not exist yet.
- Evidence: `docs/guidelines.md:55` says to update the architecture doc "after landing". `docs/guidelines.md:85-86` asks for two commits for unrelated cleanup, not for splitting one feature.

**11. Minor — the e2e fixture breaks the log format it tests against**
- Where: Test plan, lines 222-225.
- What: The hand-written `assigned` line has keys in the order `at, id, kind, assignee`, which is not alphabetical. The 2023 timestamps also follow a 2026 event, a log the product cannot produce.
- Evidence: `docs/product-specs/event-log.md:38` (LOG-005) requires sorted keys. Replay tolerates it, so the sequence still runs; the due times (1700014400, 1700159200) and the 5-line count are correct.

**12. Minor — the CLI-006 change is described, not written**
- Where: Step 1, table row for CLI-006 (line 48).
- What: Step 1 is a gate on spec text, but the one format-changing edit gets a summary rather than the replacement wording.
- Evidence: Line 41 says "The proposed text follows"; only TKT-014, TKT-015 and CLI-010 get text.

**13. Minor — two small claims do not hold**
- Where: Step 6, line 132; risks, line 241.
- What: The new test total is left as "the new total" (the test plan lists 7 unit and 5 subprocess bullets on top of today's 7). "Each command … reads the clock once more" is true only for `list` and `overdue`.
- Evidence: `make test` reports "Ran 7 tests … OK" today. Line 77 itself says the write commands read the clock no more often than now.

## PARAPHRASE

**What the document proposes.** Overdue is computed at read time and never stored: a ticket is overdue when it is open or assigned and the store's clock is strictly past its due time. `list` keeps its ID order but shows `OVERDUE` in place of the state for such tickets. A new `overdue` subcommand prints the same line format for overdue tickets only, sorted by due time, then ID. The work is gated on sign-off for six spec edits, followed by service changes, CLI changes, unit tests, the repo's first CLI subprocess tests, and doc updates.

**How the system works today, per the document alone.** A CLI with four subcommands calls a service that rebuilds all tickets by replaying an append-only JSON-lines log on every command. Each `created` event yields a ticket whose due time is its timestamp plus the hours for its priority from the SLA table, recomputed on every replay. The store stamps events from an injectable clock, which the service tests replace with a fake that advances one second per call. `list` prints `#id [priority] state title` with the state padded to 8 characters; the CLI has no tests, and corrupt logs or unknown priorities escape as tracebacks.

**What I could not paraphrase.** The exit behaviour of `overdue` on an empty result (finding 3), and where the overdue rule lives (finding 4), because the document states both both ways.

One housekeeping note: running `make lint` and `make test` created `__pycache__` directories, which I removed. `git status` again shows only `plan.md` untracked.