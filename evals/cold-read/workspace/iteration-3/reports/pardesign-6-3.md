## FINDINGS

**1. Blocker: `Ticket.is_overdue` has no closed check**
- Where: Step 2, code block (plan.md:81-83).
- What: The method returns `now > self.due_at` only, so `svc.overdue()` returns closed tickets past their due time and `ticketdesk overdue` prints them with state `closed`. That breaks "list only overdue tickets" and the plan's own TKT-014.
- Evidence: plan.md:83 against its docstring at plan.md:82 ("past the due time and not closed") and plan.md:13. The prototype output at plan.md:163 excludes closed ticket #3, so the prototype did not run this code.

**2. Blocker: `self.store._clock()` does not exist**
- Where: Step 2, `now()` (plan.md:88, 97).
- What: The store's attribute is `clock`. As written, every `list` and `overdue` raises `AttributeError`, which is not a `TicketError`, so the working `list` command becomes a traceback with exit 1.
- Evidence: `ticketdesk/store.py:16` is `self.clock = clock`. The plan names it three ways: `_clock` (plan.md:88, 97), `store.clock()` (plan.md:187), `self.store.clock.now` (plan.md:116).

**3. Blocker: the CLI-010 text for sign-off says exit code 1 on an empty result**
- Where: Step 1, CLI-010 (plan.md:70-71).
- What: The spec text to be signed says "prints nothing and exits with code 1", while the plan's code and tests exit 0. Exit 1 is also today's traceback code, so a script could not tell "nothing overdue" from "corrupt log".
- Evidence: plan.md:71 against plan.md:213 ("prints nothing, exits 0") and the unchanged `return 0` at `ticketdesk/cli.py:34`. `docs/product-specs/cli.md:56` (CLI-008) says success exits 0, and `cli.md:50-51` says tracebacks exit 1.

**4. Major: the overdue rule is written a second time inside the CLI**
- Where: Step 3, `_line` bullet (plan.md:106, 110).
- What: The formatter re-implements the state and time check "so display does not depend on a service method". The `list` half of the request then lives only in the CLI, and the two copies already disagree (finding 1).
- Evidence: `docs/architecture.md:36-38` ("It holds no ticket rules") and `docs/guidelines.md:52-53` ("A ticket rule in the CLI... is a layer crossing"). The plan cites those same lines as support at plan.md:110 and claims "Step 3 only picks a label" at plan.md:186. Calling `t.is_overdue(now)` from `_line` fixes it.

**5. Major: Step 6 says the architecture and AGENTS edits need no sign-off**
- Where: Step 6 (plan.md:127); Headline (plan.md:8).
- What: The project requires confirmation for every doc change, architecture included, so the sign-off gate is scoped too narrowly. Step 6 also changes a stated architecture assumption (the service reads the clock on read paths), which the rules want raised before implementation.
- Evidence: `AGENTS.md:93` ("Do not silently rewrite specs or architecture"), `docs/README.md:39-40`, `docs/guidelines.md:54-55`, `docs/guidelines.md:78`. Step 7 (plan.md:139) then calls the same doc text "signed-off".

**6. Minor: the tie-break test does not produce a tie**
- Where: Test plan (plan.md:205); A6 (plan.md:151).
- What: With P2 at 24h and P1 at 4h, equal due times need a 20-hour gap, not 12. As written the P1 ticket is due first, and a test asserting ID order fails. This overlaps the other reader's number check, but it changes the test design.
- Evidence: `ticketdesk/sla.py:3`. A6's "P2 created 22 hours ago... due 6 hours ago" only holds for a 16-hour P2, and plan.md:237 says the prototype edited the SLA table.

**7. Minor: the experiment evidence is not in the repo**
- Where: Assumptions validated, A2 to A8 (plan.md:147-153).
- What: `scratch/exp1_prototype.py` and `scratch/exp2_fake_clock.py` do not exist, so no "Confirmed" result can be rerun. Findings 1, 2 and 6 show the prototype differs from the planned code.
- Evidence: `ls scratch` returns "No such file or directory".

**8. Minor: the `overdue` output carries a constant column and hides what triage needs**
- Where: CLI-010 (plan.md:69-70); open questions 1-2; trade-off (plan.md:22-23).
- What: Every `overdue` line reads `OVERDUE` in the state column, while open versus assigned and the due time it sorts by are invisible. The "stable column count" argument is weak because titles contain spaces.
- Evidence: plan.md:70 against plan.md:58 ("Overdue is not a state") and `docs/product-specs/cli.md:42`, where that column is `<state>`.

**9. Minor: three of the six spec edits have no proposed text**
- Where: Step 1 table (plan.md:47-50).
- What: "The proposed text follows", but CLI-001, CLI-006 and LOG-001 are only described. CLI-006 is the edit the headline calls the blocking decision.
- Evidence: plan.md:41 against plan.md:54-72, which holds only TKT-014, TKT-015 and CLI-010.

**10. Minor: TKT-014 specifies an implementation detail**
- Where: Step 1, TKT-014 (plan.md:59-60).
- What: "The current time comes from the store's clock" describes how, not what, and cannot be observed from outside.
- Evidence: `docs/product-specs/README.md:38-41`.

**11. Minor: the commit split leaves docs ahead of the code**
- Where: Step 7 (plan.md:139-140).
- What: The first commit documents a command, a test count and CLI tests that do not exist until the second. The commit messages also omit CLI-001 and LOG-001, which the change edits.
- Evidence: `docs/README.md:37-38` ("kept in sync with the implementation"), `docs/guidelines.md:85`; plan.md:47, 50 against plan.md:140.

**12. Minor: Step 6 misses doc lines that go stale**
- Where: Step 6 (plan.md:129-134).
- What: Several lines that describe the tests and the spec contents are not on the list.
- Evidence: `AGENTS.md:47` and `AGENTS.md:115` (tests "for the service and the store"), `AGENTS.md:82`, `docs/architecture.md:94-96` (no `test_cli.py`), `docs/product-specs/README.md:80`.

**13. Minor: the "nothing else changes" criterion has no test**
- Where: Counterfactual, row 4 (plan.md:252); Test plan.
- What: No case asserts that `list` keeps ID order with overdue tickets present, or that `create`, `assign` and `close` output is unchanged.
- Evidence: plan.md:199-215 has no such case, and `tests/test_tickets.py` has no `list()` test today.

**14. Minor: `overdue(now)` takes time from the caller**
- Where: Step 2 (plan.md:90-92, 98-99).
- What: The architecture says time comes from the store's clock, never from the caller. The plan answers with INV-005 only and never addresses the architecture line. The parameter is unnecessary once the CLI calls `is_overdue` (finding 4).
- Evidence: `docs/architecture.md:68-69`.

**15. Minor: the e2e fixture line breaks LOG-005**
- Where: E2e sequence (plan.md:225).
- What: The hand-written `assigned` event has unsorted keys (`assignee` last). Replay tolerates it, but the log is a product surface.
- Evidence: `docs/product-specs/event-log.md:38`.

## PARAPHRASE

**What the document proposes.** Overdue is computed when the log is read: a ticket that is not closed is overdue once the current time is strictly later than its due time, and nothing is written to the log. The service gains the rule, a way to read the store's clock, and a query that returns overdue tickets by due time, then by ID. The CLI gains an `overdue` subcommand and a shared line formatter that prints `OVERDUE` in place of `open` or `assigned`. Six spec edits are gated on user sign-off, then come the code, unit and subprocess tests, doc updates and two commits.

**How the existing system works, per the document alone.** A CLI in `cli.py` calls a service in `tickets.py`, which rebuilds every ticket by replaying an append-only event log held by a store. Each ticket gets a due time at replay from its creation time and an SLA table in `sla.py`. The store stamps events from an injectable clock, which tests replace with a fake that advances one second per call. `list` prints one line per ticket with the state padded to 8 characters; a missing log means no tickets, and a corrupt log or unknown priority escapes as a traceback with exit 1. Service tests exist; CLI tests do not.

**Parts I cannot paraphrase.**
- The clock accessor: the document gives three names for it (finding 2).
- The exit code of `overdue` with nothing to list: it says both 1 and 0 (finding 3).
- Where the overdue rule lives: step 2 and the conventions section say the service, step 3 says the formatter (finding 4).

I ran `make test` (7 pass). It left `__pycache__` folders, which I removed; `git status` shows only `plan.md` untracked, as at the start.