Review done: the plan is not ready to sign. It has three blockers, two of them in the step 2 code and one in the spec text you would be approving. I ran only a read-only Python check against the real package; nothing in the repo or the document changed.

## FINDINGS

**1. Blocker: closed tickets show up in `overdue`**
- Where: Step 2, `Ticket.is_overdue` (plan.md:81-83).
- What: The method returns `now > self.due_at` and never looks at the state. A ticket closed after its due time is selected by `overdue()` and printed by `ticketdesk overdue`, with the label `closed`.
- Evidence: The docstring on plan.md:82 says "and not closed", and TKT-014 (plan.md:58) says "A `closed` ticket is never overdue". Running the plan's predicate on a P1 ticket closed 5 hours after creation returned `[(1, 'closed')]`.

**2. Blocker: `list` and `overdue` both crash on a missing attribute**
- Where: Step 2, `TicketService.now()` (plan.md:88, 97).
- What: `now()` calls `self.store._clock()`, but the store's attribute is `clock`. Every `list` and `overdue` call would raise `AttributeError`, so the change would break the existing `list` command.
- Evidence: `ticketdesk/store.py:16` is `self.clock = clock`; `hasattr(store, "_clock")` is `False`. The plan disagrees with itself: plan.md:187 says `store.clock()` and plan.md:116 says `self.store.clock.now`.

**3. Blocker: the spec for sign-off says exit code 1, the plan builds exit code 0**
- Where: Step 1, CLI-010 text (plan.md:70-71), against Step 3 and the test plan.
- What: CLI-010 says that with no overdue tickets the command "prints nothing and exits with code 1". No branch in step 3 returns 1, and the test plan expects 0. This is not listed in the open questions, so you would approve it without seeing it as a decision.
- Evidence:
  - plan.md:213 says "`overdue` on a missing log prints nothing, exits 0".
  - plan.md:252 says "Nothing else changes: … exit codes".
  - `list` with no tickets prints nothing and succeeds (`docs/product-specs/cli.md:41-43`, CLI-008 at `:54-56`).
  - Exit code 1 is what a traceback produces today (`cli.md:50-52`), so a script could not tell "nothing overdue" from "crashed".

**4. Major: the overdue rule is written twice, once in the CLI**
- Where: Step 3, second bullet (plan.md:106), against plan.md:186.
- What: `_line` re-implements the rule in `cli.py` "so display does not depend on a service method". That is a ticket rule in the CLI, and the two copies already disagree (finding 1): `list` would show a late-closed ticket as `closed` while `overdue` lists it.
- Evidence:
  - `docs/architecture.md:36-38`: the CLI "holds no ticket rules".
  - `docs/guidelines.md:52-54`: "A ticket rule in the CLI … is a layer crossing", to be raised before implementing.
  - plan.md:186 claims "Step 3 only picks a label", which contradicts plan.md:106.
  - The formatter can call `t.is_overdue(now)` instead.

**5. Major: step 6 skips a sign-off the project requires**
- Where: Step 6, first line (plan.md:127).
- What: The plan says the `docs/architecture.md` and `AGENTS.md` edits need no sign-off because the rule covers only product specs. The rule covers all docs and names architecture explicitly, so the step 1 gate is too narrow.
- Evidence:
  - `AGENTS.md:93`: "Doc changes need user confirmation. Do not silently rewrite specs or architecture."
  - `docs/guidelines.md:78`: "Confirm every doc change with the user."
  - `docs/guidelines.md:55`: update `architecture.md` "with user confirmation".
  - `docs/README.md:39-40`.

**6. Major: the tie-break test does not produce a tie**
- Where: Test plan (plan.md:205) and assumption A6 (plan.md:151).
- What: "Create a P2 ticket, move the clock 12 hours, then create a P1 ticket" gives different due times, so the test would fail as written. The gap must be 20 hours. A6's arithmetic only works if P2 were 16 hours, which suggests the prototype ran against an edited SLA table.
- Evidence:
  - `ticketdesk/sla.py:3` has P1=4 and P2=24.
  - Computed: P2 at `a` is due at `a+24h`, P1 at `a+12h` is due at `a+16h`, and P1 at `a+20h` is due at `a+24h`.
  - plan.md:237 confirms the prototype did edit the table.

**7. Minor: the experiment evidence cannot be reproduced**
- Where: "Assumptions validated", A2 to A8 (plan.md:147-153).
- What: The cited scripts `scratch/exp1_prototype.py` and `scratch/exp2_fake_clock.py` are not in the repo. The prototype output on plan.md:158-164 also shows correct closed handling that the step 2 code lacks, so the prototype is not the code being proposed.
- Evidence: `ls scratch` returns "No such file or directory", and `git status` shows only `plan.md` untracked.

**8. Minor: three of the six spec edits have no drafted text**
- Where: Step 1 table (plan.md:47-50).
- What: CLI-001, CLI-006 and LOG-001 are described, not written out. CLI-006 is the edit the headline calls the blocking decision, and its exact wording is what would be signed.
- Evidence: plan.md:48 gives a description only, against the current text at `docs/product-specs/cli.md:41-43`. Open question 9 (plan.md:267) asks for approval of "the spec text in step 1".

**9. Minor: the reason for replacing the state is weak, and `overdue` loses the triage signal**
- Where: Approach summary (plan.md:22-23), open questions 1 and 2.
- What: "Keeps the column count stable for scripts" does not hold up: titles contain spaces, and the plan's own risk section says scripts matching `open` or `assigned` break. In `overdue`, every line reads `OVERDUE`, so the column carries nothing and you cannot see whether an overdue ticket has an owner.
- Evidence: plan.md:23 against plan.md:238; the format `#<id> [<priority>] <state> <title>` at `ticketdesk/cli.py:30`. The plan does flag this as a decision, so this is about the rationale, not a hidden choice.

**10. Minor: TKT-014 specifies a mechanism, and `overdue(now)` contradicts it**
- Where: TKT-014, last sentence (plan.md:59-60), and `overdue(self, now=None)` (plan.md:90).
- What: "The current time comes from the store's clock" describes how, not what. The service method then accepts any `now` from its caller, so the spec sentence is not true of the service API.
- Evidence: `docs/product-specs/README.md:41` ("decoupled from implementation"); `docs/architecture.md:68-69` ("never from the caller").

**11. Minor: the first commit leaves the docs describing code that does not exist**
- Where: Step 7 (plan.md:139).
- What: The first commit holds specs and docs, including "the CLI now has tests" and the new test count. At that commit there is no `overdue` command and no CLI test. The feature and its spec are arguably one logical change.
- Evidence: `docs/README.md:37-38` ("kept in sync with the implementation"); `docs/guidelines.md:47` ("After landing, update the spec"); `docs/guidelines.md:85`.

**12. Minor: step 6 misses doc lines that go stale**
- Where: Step 6 list (plan.md:129-134).
- What: The layout trees and the spec summaries are not listed, though they describe the test files and the listing behaviour this change alters.
- Evidence: `AGENTS.md:47` ("unittest suites for the service and the store"); `docs/architecture.md:94-96` (tree without `test_cli.py`); `AGENTS.md:82,84` and `docs/product-specs/README.md:80,82` (summaries).

**13. Minor: no test covers "nothing else changes" or an existing log with nothing overdue**
- Where: Test plan (plan.md:199-215) against the counterfactual row at plan.md:252.
- What: No case asserts that `list` stays in ID order when due order differs, or that `create`, `assign` and `close` output is unchanged. The empty case for `overdue` is tested only on a missing log, which is exactly where finding 3 needs a decision pinned down.
- Evidence: plan.md:252 maps this criterion to steps 4 and 5; no listed case matches it. TKT-013 is at `docs/product-specs/tickets.md:83-85`.

## PARAPHRASE

**What the document proposes.** Overdue is computed when a command reads tickets, by comparing each ticket's due time with the current time from the store's clock; nothing is written to the log. `list` keeps its order and layout but prints `OVERDUE` in place of `open` or `assigned` for a past-due ticket. A new `overdue` subcommand prints only those tickets in the same line format, earliest due time first, with ties by ID. The rule and the sorted query go in the service, the label choice goes in the CLI, and the first CLI tests are added as subprocess runs against a hand-written old log. Work is gated on your sign-off of two new ticket specs, one new CLI spec and three edits to existing specs.

**How the existing system works, according to the document alone.** A CLI in `cli.py` parses one of four subcommands and calls `TicketService` in `tickets.py`. The service rebuilds every ticket on each command by replaying an append-only JSON lines log held by a store. Each `created` event gives the ticket a due time from its timestamp and a priority-to-hours table in `sla.py`, recomputed from the current table on every replay. The store stamps events from an injectable clock, which service tests replace with a fake that advances one second per call. `list` prints every ticket in ID order with the state padded to 8 characters; ticket-rule errors map to an error line, while a corrupt log or unknown priority escapes as a traceback with exit code 1.

**Parts I could not paraphrase.**
- The name of the store's clock attribute: the document says both `_clock` and `clock`.
- The exit code of `overdue` when nothing is overdue: the document says both 1 and 0.
- Where the overdue rule lives: the document says both "in the service" and "written out in the formatter".