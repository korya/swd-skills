**FINDINGS**

**1. Blocker: `is_overdue` never checks for closed**
- Where: Step 2 code block, `Ticket.is_overdue` (plan.md:81-83).
- What: The method returns `now > self.due_at` and ignores state, so `overdue()` returns closed tickets that are past due. `ticketdesk overdue` would print them, labelled `closed` by the CLI's separate check.
- Evidence: plan.md:13 says "true when the ticket is not closed", and the method's own docstring says "and not closed". The body at plan.md:83 has no state test. The plan's prototype ticket `#3 closed old P3 closed late` would appear in `overdue`.

**2. Blocker: `now()` reads an attribute that does not exist**
- Where: Step 2, `TicketService.now` (plan.md:88) and the sentence at plan.md:97.
- What: The plan calls `self.store._clock()` and says the store keeps a private `_clock`. The attribute is public `clock`, so every `list` and `overdue` would die with `AttributeError`.
- Evidence: `ticketdesk/store.py:16` is `self.clock = clock`. The plan contradicts itself: plan.md:116 uses `self.store.clock.now` and plan.md:187 says `store.clock()`.

**3. Blocker: CLI-010 says exit code 1 on empty output; the rest of the plan says 0**
- Where: Step 1, proposed CLI-010 text (plan.md:70-71).
- What: The spec text says "with no overdue tickets it prints nothing and exits with code 1". The Step 3 code path returns 0, and the test plan asserts 0. Code 1 is also what a traceback produces today, so scripts could not tell "none overdue" from "crashed".
- Evidence:
  - plan.md:213 says "`overdue` on a missing log prints nothing, exits 0".
  - plan.md:252 lists exit codes under "Nothing else changes".
  - `docs/product-specs/cli.md:56` (CLI-008) says a successful command exits 0.
  - `ticketdesk/cli.py:34` returns 0.
  - The choice is not among the open questions, so the user would sign it off without seeing it.

**4. Major: the tie-break test and assumption A6 use wrong arithmetic**
- Where: Assumption A6 (plan.md:151) and the test plan tie case (plan.md:205).
- What: A P2 ticket and a P1 ticket created 12 hours apart do not share a due time; the gap must be 20 hours (24 − 4). The planned test would assert ID order on tickets with different due times and fail.
- Evidence:
  - `ticketdesk/sla.py:3` gives P1 = 4 and P2 = 24.
  - P2 at `a` is due `a+24h`; P1 at `a+12h` is due `a+16h`, so P1 (ID 2) sorts before P2 (ID 1).
  - A6's own example is also off: P2 created 22 hours ago is due in 2 hours, not 6 hours ago. That contradicts the prototype line `(2, -6.0)` at plan.md:163.

**5. Major: the overdue rule is duplicated in the CLI, against the architecture rule the plan cites**
- Where: Step 3, second bullet (plan.md:106) and plan.md:110, 186.
- What: `_line` re-implements the rule (`t.state in ("open", "assigned") and now > t.due_at`) "so display does not depend on a service method". That is a ticket rule in the CLI, and it leaves two copies that already disagree (finding 1).
- Evidence:
  - `docs/architecture.md:36-38` says the CLI "holds no ticket rules".
  - `docs/guidelines.md:51-53` calls a ticket rule in the CLI a layer crossing.
  - plan.md:186 claims "Step 3 only picks a label".
  - `Ticket.is_overdue` would have no caller on the `list` path.

**6. Major: Step 6 claims its doc edits need no sign-off; the project rules say they do**
- Where: Step 6, first sentence (plan.md:127).
- What: The plan says `AGENTS.md:93` limits confirmation to product specs. It does not, and Step 6 edits `docs/architecture.md`, including the time assumption.
- Evidence:
  - `AGENTS.md:93`: "Doc changes need user confirmation. Do not silently rewrite specs or architecture."
  - `docs/README.md:39-40`: "Never silently update a spec or an architecture doc."
  - `docs/guidelines.md:55` and `:78`: "Confirm every doc change with the user."

**7. Minor: the two changed specs have no drafted text to sign off**
- Where: Step 1 table, rows CLI-006 and CLI-001 (plan.md:47-48).
- What: The headline calls the CLI-006 format change the blocking decision, but only a description of the edit is given. Open question 9 asks for approval of "the spec text" that is not there for these rows.
- Evidence: plan.md:48 versus the full text for TKT-014, TKT-015 and CLI-010 at plan.md:54-72.

**8. Minor: the cited experiments are not in the repository**
- Where: Assumptions A2 to A8 and the first risk (plan.md:147-153, 237).
- What: `scratch/exp1_prototype.py` and `scratch/exp2_fake_clock.py` do not exist, so the "Confirmed" results cannot be rerun. A3's "after close it is not overdue" does not hold for the code in Step 2.
- Evidence: `ls scratch` returns "No such file or directory". `git ls-files` lists no scratch files.

**9. Minor: the tie-break by ID cannot be shown by any test**
- Where: Step 2 `overdue()` and test plan (plan.md:93-94, 205).
- What: `_tickets()` yields tickets in creation order, which is ID order, and `sorted` is stable. Tied tickets come out in ID order with or without the `t.id` key, so the test passes either way.
- Evidence: `ticketdesk/tickets.py:31-37, 59` (dict insertion order, IDs always rising).

**10. Minor: TKT-014 names an implementation detail**
- Where: Step 1, TKT-014 last sentence (plan.md:59-60).
- What: "The current time comes from the store's clock" describes how, not what. A tester cannot observe it from outside.
- Evidence: `docs/product-specs/README.md:10, 41` requires specs to be behavioral and decoupled from implementation.

**11. Minor: Step 6 misses stale doc lines**
- Where: Step 6 list (plan.md:129-134).
- What: Several lines that the change makes stale are not listed.
- Evidence:
  - `AGENTS.md:47` and `docs/architecture.md:94-96` (test layout without `test_cli.py`).
  - `docs/guidelines.md:10-11` ("The CLI has no tests today").
  - `AGENTS.md:82` and `docs/product-specs/README.md:80` (summaries of `tickets.md`).
  - `docs/product-specs/event-log.md:44` (LOG-006 names only listing, yet plan.md:213 cites it for `overdue`).

**12. Minor: the docs-first commit describes behavior that does not exist yet**
- Where: Step 7 (plan.md:139).
- What: The first commit holds specs, the new test count and "the CLI now has tests" before the code and tests exist. That is one logical change split in two, with a false intermediate state.
- Evidence: `docs/guidelines.md:85` ("One logical change per commit"); `docs/README.md:37-38` (docs kept in sync with the implementation).

**13. Minor: "replays the whole log once" is wrong for write commands**
- Where: Risks, last bullet (plan.md:241).
- What: `create`, `assign` and `close` already replay two to three times per command. The claim holds only for `list` and `overdue`.
- Evidence: `ticketdesk/tickets.py:59-61` and `:64-70` (`_tickets()` plus `get()` calls).

**Checked and found correct**
- Every other file-and-line citation matches the repo.
- The e2e arithmetic holds: due times 1700014400 and 1700159200, and 5 log lines.
- `OVERDUE` is 7 characters, and 1_700_000_000 is 2023-11-14 UTC.
- "7 tests" is right: `make test` ran 7 and passed.

**PARAPHRASE**

*What the document proposes.* Overdue is computed when reading, never stored: a ticket that is not closed and whose due time is earlier than the store's clock counts as overdue. `list` prints `OVERDUE` in place of `open` or `assigned` for such tickets. A new `overdue` subcommand prints only those tickets in the same line format, sorted by due time and then ID. The work is gated on user sign-off of six spec edits (three new, three changed), followed by service code, CLI code, unit tests, the first subprocess CLI tests, doc updates and two commits.

*How the existing system works, according to the document alone.* A CLI in `cli.py` has four subcommands and calls a service in `tickets.py`. The service rebuilds every ticket by replaying an append-only log from the store and sets each ticket's due time from an SLA table by priority. The store stamps events with an injectable clock, and reads append nothing. `list` prints one line per ticket in ID order with the state padded to 8 characters. The CLI has no tests, and a corrupt log or unknown priority escapes as a traceback with exit code 1.

*Parts I could not paraphrase consistently:*
- The clock attribute: the document says both `_clock` and `clock`.
- The exit code of `overdue` with nothing to show: it says both 1 and 0.
- Where the overdue rule lives: it says the service only, and also written out in the CLI formatter.