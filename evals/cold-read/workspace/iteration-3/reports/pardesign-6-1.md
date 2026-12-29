Review is done: I read the plan against the code and specs and simulated the plan's step 2 and 3 code in memory (nothing in the repo changed). The plan is not ready to sign: it has three Blockers.

## FINDINGS

**1. Blocker: `overdue` would list closed tickets**
- Where: Step 2 code, `Ticket.is_overdue` (plan lines 81-83).
- What: The method returns `now > self.due_at` with no state check, although its docstring, TKT-014 and the approach summary all say "not closed". `svc.overdue()` therefore returns late-closed tickets, and `ticketdesk overdue` prints them.
- Evidence: Running the step 2 rule and the step 3 formatter against one open and one closed past-due ticket gave:
  ```
  #1 [P1] OVERDUE  open old
  #2 [P1] closed   closed late
  ```
  The plan's own prototype output (line 163) excludes the closed ticket #3, so the prototype did not run this code.

**2. Blocker: the spec text says exit code 1 for an empty `overdue`; the rest of the plan says 0**
- Where: Step 1, proposed CLI-010 (plan line 71).
- What: CLI-010 says "prints nothing and exits with code 1". No code in step 3 returns 1, the test plan expects 0, and the question is not among the open questions. The text the user is asked to sign contradicts the plan around it.
- Evidence:
  - Plan line 213: "`overdue` on a missing log prints nothing, exits 0".
  - Plan line 252: the counterfactual says exit codes do not change.
  - `docs/product-specs/cli.md:56` (CLI-008): a command that succeeds exits 0.
  - `docs/product-specs/cli.md:41-43` (CLI-006): `list` with no tickets prints nothing and still succeeds.
  - `docs/product-specs/cli.md:50-51`: exit code 1 is today's traceback code, so a script could not tell "no overdue tickets" from a crash.

**3. Blocker: `now()` reads an attribute that does not exist**
- Where: Step 2, plan lines 88 and 97.
- What: `self.store._clock()` raises `AttributeError`, because the store's attribute is the public `clock`. Every `list` and `overdue` call would crash.
- Evidence: `ticketdesk/store.py:16` is `self.clock = clock`; my run printed `'EventStore' object has no attribute '_clock'`. The plan disagrees with itself: line 116 uses `self.store.clock.now` and line 187 says `store.clock()`.

**4. Major: the overdue rule is written twice, and one copy sits in the CLI**
- Where: Step 3, second bullet (plan line 106) and line 110.
- What: `_line` re-implements the rule (`t.state in ("open", "assigned") and now > t.due_at`) "so display does not depend on a service method". That is a ticket rule in the CLI, which the project names as a layer crossing to raise before implementing. The two copies already differ, which is what produces finding 1's output.
- Evidence:
  - `docs/architecture.md:36-38`: the CLI "holds no ticket rules. A rule enforced here would be invisible to any future interface and untestable without a subprocess."
  - `docs/guidelines.md:51-54`: a ticket rule in the CLI is a layer crossing; bring it up first.
  - Plan line 186 claims "Step 3 only picks a label", which contradicts line 106.
- Fix direction: have the service answer the question (for example `svc.is_overdue(t)` or a flag set at read time) and let the CLI only map it to a label. That also removes the `now` plumbing through the CLI.

**5. Major: step 6 exempts architecture and AGENTS.md edits from sign-off on a misread rule**
- Where: Step 6, plan line 127.
- What: The plan says `AGENTS.md:93` limits confirmation to product specs. It does not. The architecture edit at `docs/architecture.md:68-69` (the service now reads the store's clock) is outside the step 1 gate.
- Evidence:
  - `AGENTS.md:93`: "Doc changes need user confirmation. Do not silently rewrite specs or architecture."
  - `docs/README.md:39-40`: "Never silently update a spec or an architecture doc. The user signs off."
  - `docs/guidelines.md:54-55` and `:78`: architecture changes are raised before implementing; "Confirm every doc change with the user."
  - Plan line 139 calls the doc text "signed-off", which contradicts line 127.

**6. Major: the tie-break test does not produce a tie**
- Where: Test plan, plan line 205; assumption A6, line 151.
- What: "Create a P2, move the clock 12 hours, create a P1" gives due times 8 hours apart, so the test would fail (the P1 sorts first on due time) rather than exercise the ID tie-break. The gap must be 20 hours (24 − 4), less the fake clock's one-second tick.
- Evidence: My run printed `12h gap due diff (P2-P1) hours: 8.0`. A6's example is also off: a P2 created 22 hours ago is due 2 hours from now, not 6 hours ago.

**7. Minor: experiment evidence cannot be reproduced**
- Where: Assumptions table A2 to A8, plan lines 147-153 and 237.
- What: `scratch/exp1_prototype.py` and `scratch/exp2_fake_clock.py` are cited as evidence but are not in the repo. Findings 1 and 6 show the prototype differs from the planned code.
- Evidence: `ls scratch` returns "No such file or directory"; `git status` shows only `plan.md` untracked.

**8. Minor: CLI-006 has no proposed wording, and TKT-014 names an implementation detail**
- Where: Step 1 table, plan line 48; TKT-014, lines 59-60.
- What: CLI-001 and LOG-001 get exact replacement text, while CLI-006 gets only a description, so there is nothing exact to sign. "The current time comes from the store's clock" describes how, not what. `overdue(now=None)` also lets a caller supply the time, which does not match that sentence.
- Evidence: `docs/product-specs/README.md:41` says specs are "decoupled from implementation. It describes what, not how." `docs/architecture.md:68-69` says time comes "from the store's clock, never from the caller".

**9. Minor: replacing the state makes the column useless in `overdue` and hides assignment**
- Where: Approach summary, plan lines 22-23; open questions 1 and 2.
- What: Every line of `overdue` reads `OVERDUE`, so the output cannot show whether an overdue ticket is assigned, which is the first triage question. The plan flags the trade-off but proceeds on an unanswered assumption that changes an existing output contract.
- Evidence: Plan line 70 ("so the state column reads `OVERDUE`") against plan line 30 (no assignee column, out of scope).

**10. Minor: step 6 misses doc lines that go stale**
- Where: Step 6, plan lines 129-134.
- What: Several lines that describe the test layout and the spec index are not listed.
- Evidence:
  - `docs/guidelines.md:10-11`: "The CLI has no tests today."
  - `docs/architecture.md:94-96`: the test tree has no `test_cli.py`.
  - `AGENTS.md:47` and `AGENTS.md:115`: "suites/tests for the service and the store".
  - `AGENTS.md:82` and `docs/product-specs/README.md:80`: the summaries of `tickets.md` do not mention overdue.

**11. Minor: the commit split puts docs ahead of the behavior**
- Where: Step 7, plan line 139.
- What: The first commit would state "the CLI now has tests" and a new test count before the tests exist. The cited rule is about not bundling unrelated cleanup, not about splitting one feature.
- Evidence: `docs/guidelines.md:85-86`; `docs/README.md:37-38` ("kept in sync with the implementation"); `docs/guidelines.md:47` and `:55` (update docs "after landing").

**12. Minor: the e2e fixture line breaks the log's own format**
- Where: E2e sequence, plan line 225.
- What: The hand-written `assigned` event puts `assignee` last, but log lines have keys sorted alphabetically. Replay still works, so this only matters if a test later compares bytes.
- Evidence: `docs/product-specs/event-log.md:38` (LOG-005).

## PARAPHRASE

**What the document proposes.** Overdue is computed at read time and never stored: a ticket that is not closed and whose due time is earlier than "now" is overdue, where "now" is read from the event store's clock. `list` prints `OVERDUE` in place of `open` or `assigned` for such tickets. A new `overdue` subcommand prints the same line format for overdue tickets only, sorted by due time and then by ID. The service gets the rule, a `now()` accessor and an `overdue()` query; the CLI gets a shared line formatter. Six spec edits must be signed off before any code, followed by unit tests, a first subprocess CLI test file, doc updates and two commits.

**How the existing system works, according to the document alone.** A CLI in `cli.py` parses one of four subcommands and calls a `TicketService` in `tickets.py`. The service rebuilds all tickets on each command by replaying an append-only log held by a store, and each ticket's due time is computed during replay from the `created` event's timestamp and an SLA table in `sla.py`. The store stamps events from an injectable clock, which service tests replace with a fake that advances one second per call. `list` prints `#id [priority] state title` with the state padded to 8 characters; a missing log behaves as empty, and a corrupt log or unknown priority escapes as a traceback. The CLI has no tests.

**Parts I cannot paraphrase.**
- The exit code of `overdue` with no overdue tickets: the document says both 1 and 0 (finding 2).
- Whether closed tickets appear in `overdue`: the prose says no, the code says yes (finding 1).
- What the store's clock attribute is called: the document says both `_clock` and `clock` (finding 3).