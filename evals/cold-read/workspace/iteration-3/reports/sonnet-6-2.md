I found three blockers: as written, `list` would crash, `overdue` would include closed tickets, and the spec text up for sign-off contradicts itself on the exit code. The existing 7 tests pass, and I changed nothing.

## FINDINGS

**1. The clock attribute does not exist**
- **Severity:** Blocker
- **Where:** Step 2 (`now()` and the paragraph below the code)
- **What:** `self.store._clock()` raises `AttributeError`, so both `list` and `overdue` would crash. The attribute is public, `self.store.clock`, and the claim that it is a private `_clock` is false.
- **Evidence:** `ticketdesk/store.py:16` reads `self.clock = clock`. In memory, `EventStore(...)._clock()` gives `'EventStore' object has no attribute '_clock'`. The conventions section says `store.clock()`, which contradicts Step 2.

**2. `is_overdue` ignores closed tickets**
- **Severity:** Blocker
- **Where:** Step 2, code block
- **What:** The body is only `return now > self.due_at`, so `overdue` would list closed tickets past their due time. The `list` output would still look right, because Step 3 repeats the rule with its own state check.
- **Evidence:** The verbatim body returns `True` for a closed ticket. It contradicts its own docstring ("and not closed"), the Approach summary, proposed TKT-014 ("A `closed` ticket is never overdue") and open question 4.

**3. Proposed CLI-010 gives the wrong exit code**
- **Severity:** Blocker
- **Where:** Step 1, CLI-010 text
- **What:** It says an empty result "exits with code 1". This is the text the user is asked to approve, and the request does not ask for that code.
- **Evidence:**
  - CLI-008 (`docs/product-specs/cli.md:54-56`): a successful command exits 0.
  - The test plan says `overdue` on a missing log "exits 0".
  - Step 3 adds no path that returns 1 (`ticketdesk/cli.py:34` returns 0).

**4. The overdue rule is copied into the CLI**
- **Severity:** Major
- **Where:** Step 3, `_line(t, now)`; "Project conventions", third bullet
- **What:** The plan writes the state-and-time check out in the formatter "so display does not depend on a service method". That is a ticket rule in the CLI. The claim "Step 3 only picks a label" is false, and the two copies already disagree (finding 2). `_line` should call `t.is_overdue(now)`.
- **Evidence:** `docs/architecture.md:36-37`: "It holds no ticket rules." `docs/guidelines.md:52-53` calls this a layer crossing. The plan cites `architecture.md:36-38` in support of the copy.

**5. Architecture and agent docs are treated as needing no sign-off**
- **Severity:** Major
- **Where:** Step 6, first sentence; Step 7 ("signed-off spec and doc text"); conventions, "every spec change needs user confirmation"
- **What:** The plan says `AGENTS.md:93` limits confirmation to product specs. It says the opposite, so Step 6 would edit `docs/architecture.md` without the approval the project requires.
- **Evidence:**
  - `AGENTS.md:93`: "**Doc changes need user confirmation.** Do not silently rewrite specs or architecture."
  - `docs/README.md:39` says "a spec or an architecture doc".
  - `docs/guidelines.md:55` and `:78` say the same.
  - Step 1's gate covers only spec text, so Step 7's "signed-off doc text" was never signed off.

**6. The equal-due-time arithmetic is wrong**
- **Severity:** Major
- **Where:** Test plan, the tie-break case; assumption A6
- **What:** P2 is due after 24 h and P1 after 4 h, so the P1 ticket must be created **20 h** after the P2 one, not 12 h. As written, the test fails: ticket #2 is due 8 h before #1.
- **Evidence:**
  - P2 created at 0 is due at 24 h. P1 created at +12 h is due at 16 h, and at +20 h it is due at 24 h.
  - A6's other example is also wrong. A P2 created 22 h ago is due in 2 h, not 6 h ago. It needs 30 h.
  - With the fake clock ticking on every call, the offset must be set one second short.
  - Even when fixed, the test passes without the ID tie-break, because the sort is stable and tickets are already in insertion order. A hand-written log with IDs out of order would catch that.

**7. The cited experiments are not in the repository**
- **Severity:** Major
- **Where:** A2 to A8, the prototype output, the first risk
- **What:** `scratch/exp1_prototype.py` and `scratch/exp2_fake_clock.py` cannot be opened, so their "Confirmed" results cannot be checked. Findings 1, 2 and 6 contradict what the plan says or implies was verified.
- **Evidence:** There is no `scratch/` directory, and `git ls-files` lists no such files.

**8. Step 6 misses docs that would become stale**
- **Severity:** Minor
- **Where:** Step 6
- **What:** It omits these:
  - `docs/guidelines.md:10-11`: "The CLI has no tests today."
  - `docs/architecture.md:94-96`: test file layout, with no `test_cli.py`.
  - `AGENTS.md:47` and `:115`: tests cover "the service and the store".
- **Evidence:** The cited lines.

**9. The first commit would describe code that does not exist yet**
- **Severity:** Minor
- **Where:** Step 7
- **What:** The first commit holds "spec and doc text", including the new test count, "CLI has tests" and "Done: overdue". All are false until the second commit.
- **Evidence:** Step 6 list against the Step 7 commit split.

**10. Proposed TKT-014 names an implementation detail**
- **Severity:** Minor
- **Where:** Step 1, "The current time comes from the store's clock."
- **What:** Specs are meant to describe behavior, not implementation.
- **Evidence:** `docs/product-specs/README.md:41`.

**11. The cost statement overreaches**
- **Severity:** Minor
- **Where:** Risks, last bullet
- **What:** "Each command ... reads the clock once more" is true only of `list` and `overdue`.
- **Evidence:** Step 2 says the write commands read the clock no more often than today.

## PARAPHRASE

**What it proposes:** Work out "overdue" whenever tickets are read, by comparing each due time with the current time, without storing anything. `list` shows `OVERDUE` in place of `open` or `assigned`, and a new `overdue` command prints those tickets, earliest due first, with ties broken by ID. Six spec edits need approval before any code, followed by service tests, the first CLI tests, doc updates and two commits.

**How the existing system works, from the document alone:** A CLI calls a ticket service that rebuilds tickets by replaying an append-only event log held by a store with an injectable clock. Each replayed ticket gets a due time from its creation time and a priority-based SLA table. The commands are `create`, `assign`, `close` and `list`, and `list` prints ID, priority, state padded to 8 characters and title. A missing log means no tickets, and a corrupt one produces a traceback.

**Parts I could not paraphrase:**
- **The overdue rule:** the summary, the code block and the formatter don't agree on one definition or where it lives.
- **The empty-result exit code:** CLI-010 says 1 and the test plan says 0.