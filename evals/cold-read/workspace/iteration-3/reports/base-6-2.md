Review finished: I read every cited file, ran the test suite, and simulated the plan's step 2 code in a throwaway copy outside the repo. The plan is not ready to sign: three defects make the result wrong as written, and the repo is unchanged (`git status` still shows only `?? plan.md`).

## FINDINGS

**1. Blocker — `now()` reads an attribute that does not exist**
- Where: Step 2, the code block and the sentence below it (lines 86-88, 97).
- What: `TicketService.now()` calls `self.store._clock()`, but the store's clock is the public attribute `clock`. Every `list` and `overdue` call would crash with an `AttributeError`, which is not a `TicketError`, so it escapes as a traceback.
- Evidence: `ticketdesk/store.py:16` is `self.clock = clock`. Simulating the plan's code gives `AttributeError: 'EventStore' object has no attribute '_clock'`. The plan names the clock three ways: `_clock` (line 88), `store.clock()` (line 187), `self.store.clock.now` (line 116).

**2. Blocker — `is_overdue` omits the closed check, so `overdue` lists closed tickets**
- Where: Step 2, lines 81-83, against Approach summary line 13 and proposed TKT-014.
- What: The summary and the docstring say "not closed and past due", but the code is only `return now > self.due_at`. `overdue()` filters on it, so a closed ticket past its due time is returned and printed with the label `closed`.
- Evidence: Simulation of step 2 (create P1, close it, query after its due time) returned `[(1, 'closed')]`. The plan's own e2e line 229 expects "only #3" after closing #2, so it would fail. A3's "After close it is not" cannot have been run against this code.

**3. Blocker — CLI-010 says exit code 1 on an empty result; the code and tests say 0**
- Where: Step 1, proposed CLI-010 (line 71), against Step 3, test plan line 213, and counterfactual line 252.
- What: The spec text up for sign-off says "With no overdue tickets it prints nothing and exits with code 1". Step 3 adds no such return, the subprocess test expects exit 0 citing CLI-010, and the counterfactual claims exit codes do not change.
- Evidence: `ticketdesk/cli.py:34` returns 0 on every success path. `cli.md:56` (CLI-008) says a successful command exits 0. `list` with no tickets exits 0 (ran it: `exit=0`). Exit 1 is also the traceback code today (`cli.md:50-52`), so a script could not tell "none overdue" from a crash.

**4. Major — the overdue rule is duplicated in the CLI, against the layer rule the plan cites**
- Where: Step 3, second bullet and line 110, against conventions line 186.
- What: `_line` re-implements the rule (`t.state in ("open", "assigned") and now > t.due_at`) "so display does not depend on a service method". That is a ticket rule in the CLI, and the two copies already disagree (finding 2). The `list` label is then testable only by subprocess with the real clock, so its boundary is never tested.
- Evidence: `docs/architecture.md:36-38`: "It holds no ticket rules. A rule enforced here would be invisible to any future interface and untestable without a subprocess." `docs/guidelines.md:52-53` calls this a layer crossing. Line 186 claims "Step 3 only picks a label", which contradicts step 3.

**5. Major — the tie-break test and assumption A6 use wrong arithmetic**
- Where: Test plan line 205; A6 (line 151).
- What: "Create a P2, move the clock 12 hours, then create a P1" does not give equal due times, so the test would not exercise the tie-break and would fail its own ID-order assertion. A6's worked example is also wrong.
- Evidence: `sla.py:3` gives P1 = 4 h and P2 = 24 h. P2 at `a` is due `a+24h`; P1 at `a+12h` is due `a+16h`; the gap must be 20 h. In A6, a P2 created 22 hours ago is due in 2 hours, not 6 hours ago; it needs 30 hours to match the prototype's `(2, -6.0)`.

**6. Major — Step 6 says the architecture and AGENTS edits need no sign-off; the project says they do**
- Where: Step 6, line 127; Headline line 8 ("six spec edits").
- What: The plan claims `AGENTS.md:93` limits confirmation to product specs. It does not, so the sign-off gate in step 1 is too narrow.
- Evidence: `AGENTS.md:93`: "Doc changes need user confirmation. Do not silently rewrite specs or architecture." `docs/README.md:39`: "Never silently update a spec or an architecture doc." `docs/guidelines.md:78`: "Confirm every doc change with the user." `docs/guidelines.md:55` says the same for `architecture.md`.

**7. Major — the experiment scripts the evidence rests on are not in the repo**
- Where: "Assumptions validated", A2-A8, and the first risk.
- What: `scratch/exp1_prototype.py` and `scratch/exp2_fake_clock.py` do not exist, so the "Confirmed" results cannot be re-run. At least A3 and A6 contradict the plan's own code or arithmetic (findings 2 and 5).
- Evidence: `ls scratch` gives "No such file or directory"; `git ls-files` lists no scratch path. I reproduced A2, A7 and A8 independently; A4 and A5 are plausible but not re-run.

**8. Minor — Step 6 misses docs that go stale**
- Where: Step 6.
- What: Several passages that describe the tests or the command surface are not in the edit list.
- Evidence:
  - `docs/guidelines.md:10-11`: "The CLI has no tests today."
  - `AGENTS.md:47`: "unittest suites for the service and the store".
  - `docs/architecture.md:94-96`: the layout lists two test files.
  - `AGENTS.md:82` and `docs/product-specs/README.md:80`: the `tickets.md` summaries.
  - `docs/product-specs/event-log.md:43-44` (LOG-006): cited by the test plan for `overdue`, not amended.

**9. Minor — the commit split leaves the first commit out of sync with the code**
- Where: Step 7, lines 139-140.
- What: Commit 1 would land specs and docs (five subcommands, "the CLI now has tests", a new test count) while the code still has four commands and 7 tests. The commit messages also omit CLI-001 and LOG-001, which the plan changes.
- Evidence: `docs/README.md:37-38` ("kept in sync with the implementation"); `docs/guidelines.md:85` ("One logical change per commit"); step 1 table rows for CLI-001 and LOG-001.

**10. Minor — TKT-014 puts an implementation detail in a spec**
- Where: Step 1, proposed TKT-014, last sentence.
- What: "The current time comes from the store's clock" describes how, not what, and a CLI user cannot observe it.
- Evidence: `docs/product-specs/README.md:10` and `:41` require specs to be behavioral and "decoupled from implementation".

**11. Minor — the cost claim misstates today's behavior**
- Where: Risks, line 241.
- What: "Each command still replays the whole log once and reads the clock once more" is wrong for write commands, and the extra clock read applies only to `list` and `overdue`.
- Evidence: `create` replays at `tickets.py:59` and again through `get` at `:61`; `assign` and `close` replay through `get` twice (`:64`/`:70`, `:73`/`:79`). `list` reads no clock today.

**12. Minor — the e2e fixture line breaks LOG-005**
- Where: Test plan, line 225.
- What: The hand-written `assigned` event has keys in the order `at, id, kind, assignee`, not alphabetical. Replay does not care, but the fixture misrepresents the log format.
- Evidence: `docs/product-specs/event-log.md:38`; `store.py:22` writes with `sort_keys=True`.

**13. Minor — the new test total is never stated**
- Where: Step 6, line 132.
- What: "from 7 to the new total" leaves the number open. One case per test-plan bullet gives 7 + 7 + 5 = 19.
- Evidence: `AGENTS.md:102`; `make test` today runs 7 tests, all passing.

**14. Minor — the "stable column count" rationale is weak, and the SLA risk evidence is unexplained**
- Where: Approach summary line 23; Risks line 237.
- What: Titles are free text with spaces, so `list` lines never had a stable column count. Separately, "P3 set to 1 hour made a fresh ticket overdue" only holds if the "fresh" ticket was more than an hour old, which the plan does not say.
- Evidence: `cli.py:30` prints `{t.title}` unquoted as the last field; `sla.py:9`.

**Checked and correct:** all other file and line citations; the e2e due times (1700014400 and 1700159200) and the 5-line count; 1_700_000_000 as 2023-11-14 UTC; `OVERDUE` as 7 characters padded to 8; the fake clock's one-second step; the A8 error message; the single commit and branch; no existing "overdue" code.

## PARAPHRASE

**What the document proposes.** Overdue is computed on each read by comparing a ticket's replayed due time with the store's clock; nothing new is written to the log. `list` swaps the state label for `OVERDUE` on open or assigned tickets strictly past due. A new `overdue` subcommand prints only those tickets in the same line format, sorted by due time and then ID. The service gets `is_overdue`, `now` and `overdue`; the CLI gets a shared line formatter with its own copy of the check. Work is gated on sign-off of six spec edits, followed by unit tests, first-ever subprocess CLI tests, doc updates, and two commits.

**How the system works today, per the document alone.** It is a three-layer CLI: `cli.py` parses and prints, `TicketService` in `tickets.py` holds the rules and rebuilds tickets by replaying an append-only JSON lines log, and the store stamps events from an injectable clock. Each `created` event gets a due time from an SLA table by priority (P1 4 h, P2 24 h per the examples), recomputed on every replay from the current table. There are four subcommands; `list` prints `#<id> [<priority>] <state> <title>` with the state padded to 8 characters, in ID order. A missing log acts as empty, and corrupt logs or unknown priorities escape as tracebacks with exit code 1. The service and store have tests with a fake clock; the CLI has none.

**Parts I cannot paraphrase.**
- The exit code of `overdue` with no results: the document says both 1 (line 71) and 0 (line 213).
- Where the overdue rule lives: line 186 says only in the service, step 3 says also in the CLI.
- The name of the store's clock attribute: the document gives three.