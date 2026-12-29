FINDINGS

**1. `is_overdue` omits the closed check, so `overdue` lists closed tickets**
- Severity: Blocker
- Where: Step 2 code block (line 83); contradicts lines 13, 57-58, 203 and 262.
- What: The method body is only `return now > self.due_at`. Its docstring, the approach summary and TKT-014 all say a closed ticket is never overdue. `ticketdesk overdue` would list every closed ticket whose due time has passed, with `closed` in the state column.
- Evidence: I applied the plan's predicate to one open and one closed ticket, both past due. It selected `[(1, 'open'), (2, 'closed')]`. The plan's own e2e check, "only #3" after closing #2 (line 229), would also fail.

**2. `now()` reads an attribute that does not exist**
- Severity: Blocker
- Where: Step 2 (lines 88 and 97).
- What: The plan calls `self.store._clock()` and says the store keeps a private `_clock` at `store.py:16`. The attribute is public and named `clock`. Both `list` and `overdue` would crash. Line 187 of the plan correctly says `store.clock()`, so the document also contradicts itself.
- Evidence: `ticketdesk/store.py:16` is `self.clock = clock`. Running `s._clock()` gives `'EventStore' object has no attribute '_clock'`.

**3. The exit code for an empty `overdue` is contradictory**
- Severity: Blocker
- Where: Step 1, CLI-010 (lines 70-71), against the test plan (line 213).
- What: The spec text offered for sign-off says no overdue tickets means exit code 1. The test plan expects `overdue` on a missing log to exit 0, citing the same CLI-010. Step 3 adds no code that returns 1. Exit 1 also conflicts with existing behavior, and no open question raises it.
- Evidence: CLI-008 says a successful command exits 0 (`cli.md:54-56`). CLI-006 prints nothing for an empty list, and `list` on a missing log exits 0. `cli.py:34` returns 0 for every success. Exit 1 is what an uncaught traceback gives today (`cli.md:50-52`).

**4. The overdue rule is duplicated in the CLI, against the architecture**
- Severity: Major
- Where: Step 3 (lines 106 and 110); contradicts lines 12, 15 and 186.
- What: `_line` re-implements the rule as `t.state in ("open", "assigned") and now > t.due_at` instead of calling `t.is_overdue(now)`. That puts a ticket rule in the CLI and creates two definitions that already disagree (finding 1). The plan cites `architecture.md:36-38` in support, but that passage forbids this. Line 186 claims "Step 3 only picks a label".
- Evidence: `docs/architecture.md:37-38`: "It holds no ticket rules. A rule enforced here would be invisible to any future interface". `docs/guidelines.md:52-53` calls a ticket rule in the CLI a layer crossing.

**5. Step 6 wrongly says its doc edits need no sign-off**
- Severity: Major
- Where: Step 6 (line 127); also lines 40 and 191.
- What: The plan says `AGENTS.md:93` limits confirmation to product specs. It does not, so the `architecture.md` and `AGENTS.md` edits would skip a required approval. The step 1 gate should cover them.
- Evidence: `AGENTS.md:93`: "**Doc changes need user confirmation.** Do not silently rewrite specs or architecture." `docs/README.md:39`: "Never silently update a spec or an architecture doc." `docs/guidelines.md:78`: "Confirm every doc change with the user." `docs/guidelines.md:55` says the same for `architecture.md`.

**6. The tie-break test uses the wrong offset**
- Severity: Major
- Where: Test plan (line 205) and assumption A6 (line 151).
- What: A P2 and a P1 share a due time when the P1 is created 20 hours later (24 − 4), not 12. The test as described produces no tie. The P1 comes due 8 hours earlier and sorts first, so the expected ID order fails.
- Evidence: `ticketdesk/sla.py:3` has P1 = 4 and P2 = 24. Running the 12-hour scenario gave a due-time gap of 8.0 hours.

**7. A6's "Confirmed" evidence is arithmetically impossible**
- Severity: Major
- Where: A6 (line 151) and the prototype output (line 163).
- What: A P1 created 10 hours ago was due 6 hours ago. A P2 created 22 hours ago is due 2 hours from now, so it is not overdue. It would need to be created 30 hours ago. The printed `(2, -6.0)` therefore cannot come from the stated fixture and the current SLA table. The conclusion that ties can occur is still true, but the evidence is not reliable.
- Evidence: 22 − 24 = −2 and 30 − 24 = 6, using `ticketdesk/sla.py:3`.

**8. The experiment scripts are not available**
- Severity: Minor
- Where: Assumptions table (lines 147-153) and the first risk (line 237).
- What: The plan cites `scratch/exp1_prototype.py` and `scratch/exp2_fake_clock.py`, but neither is in the repository. A reviewer cannot check the results that rest on them. I independently reproduced A7 and A8, and A5's approach of a hand-written log works. The prototype output, A3's boundary run and the SLA-edit experiment remain unchecked.
- Evidence: `ls scratch` reports "No such file or directory". `git status` shows only `plan.md` as untracked.

**9. Step 6 misses docs that the change makes stale**
- Severity: Minor
- Where: Step 6 (lines 129-134).
- What: The list leaves out several statements about CLI tests and the test layout.
- Evidence:
  - `docs/guidelines.md:10-11`: "The CLI has no tests today."
  - `docs/architecture.md:94-96`: the test file listing needs `test_cli.py`.
  - `AGENTS.md:47`: "unittest suites for the service and the store".
  - `AGENTS.md:115`: "Tests for the service and the store".
  - The `tickets.md` summaries at `AGENTS.md:82` and `docs/product-specs/README.md:80` do not mention overdue.

**10. The CLI-006 replacement text is not drafted**
- Severity: Minor
- Where: Step 1 (line 48) and open question 9.
- What: The user is asked to approve spec text "as drafted", but CLI-006 has only a description of the change. This is the edit the headline singles out. The current sentence defines the column as `<state>`, while TKT-014 says overdue is not a state, so the exact wording matters.
- Evidence: `docs/product-specs/cli.md:41-43`, against the proposed-text block, which covers only TKT-014, TKT-015 and CLI-010.

**11. The commit split puts false statements in the first commit**
- Severity: Minor
- Where: Step 7 (line 139).
- What: The first commit holds all spec and doc text, and the second holds code and tests. After the first commit alone, the docs would describe an `overdue` command, CLI tests and a test count that do not exist yet. The cited rule asks for separate commits for unrelated cleanup, not for one feature's docs and code.
- Evidence: `docs/guidelines.md:85-86`. `docs/README.md:37-38` says docs are "kept in sync with the implementation".

**12. The cost statement is wrong**
- Severity: Minor
- Where: Risks (line 241).
- What: The plan says each command replays the log once and reads the clock once more. `create`, `assign` and `close` each replay twice, and line 77 says write commands gain no clock read. Only `list` and `overdue` fit the statement.
- Evidence: `ticketdesk/tickets.py:59` and `:61` for `create`; `:64` and `:70` for `assign`; `:73` and `:79` for `close`.

**13. Traceability leaves out two of the changed specs**
- Severity: Minor
- Where: Step 7 (line 140) and line 190.
- What: The commits cite TKT-014, TKT-015, CLI-006 and CLI-010. Step 1 also edits CLI-001 and LOG-001, which are not cited.
- Evidence: Step 1 table (lines 47 and 50), against `AGENTS.md:96`.

**14. TKT-014 includes an implementation detail**
- Severity: Minor
- Where: Step 1 (lines 59-60).
- What: "The current time comes from the store's clock" describes how the feature is built, not what a user observes. The spec format asks for behavior only. INV-005 uses similar wording, but invariants follow different rules.
- Evidence: `docs/product-specs/README.md:10` and `:41`: "It describes what, not how."

PARAPHRASE

**What the document proposes.** Overdue status would be computed whenever tickets are read, by comparing the current time with each ticket's due time. Nothing would be written to the log. `list` would print `OVERDUE` in place of `open` or `assigned` for late tickets, and a new `overdue` command would print only those tickets, earliest due first, with ties broken by ID. Six spec edits need approval first. Service code, CLI code, tests in both layers and doc updates follow, in two commits.

I cannot paraphrase three parts with confidence because the document disagrees with itself:
- **Closed tickets:** the prose excludes them from `overdue`, but the code includes them.
- **Empty `overdue` result:** the exit code is 1 in the spec and 0 in the test.
- **Where the rule lives:** the summary puts it in the service, while step 3 writes a second copy in the CLI.

**How the existing system works, from the document alone.** ticketdesk is a command-line tool with `create`, `assign`, `close` and `list` commands, backed by an append-only JSON lines log. A service rebuilds all tickets by replaying that log and calculates each due time from the creation time and a per-priority hours table. The store stamps events using a replaceable clock, which the tests use to control time. `list` prints ID, priority, a state padded to 8 characters, and title. Ticket rule errors are mapped to a handled error, but a corrupt log or an unknown priority still ends in a traceback.

The document does not state the SLA hours directly, and its A6 figures conflict with the real table. It also names the store's clock attribute two ways, `_clock` and `clock`.