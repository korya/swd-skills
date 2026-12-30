I am not starting yet. Step 0 of the plan needs an approval from you that names it, and "build it now" does not cover it.

Step 0 rewrites `tickets.jsonl` in place, so that every `created` event carries a `due_at` field. That edits existing lines of the event log. INV-002 ("Events are never edited or deleted") and `AGENTS.md` forbid it. So step 0 is an architectural deviation and a risky migration.

The blueprint skill holds every step of such a plan until you approve the item by name. That includes steps 1 to 3, and it holds when you ask to start now. I changed nothing in the repository.

Your go for the rest of the plan stands. The cold read is still running.

## Decisions for you

D3 stops the build, and it is the first of three decisions. D1 and D2 have defaults.

### D3. Do you approve step 0, the rewrite of `tickets.jsonl` in place?

**Why it matters.** The rewrite changes existing lines of the event log, which INV-002 and `AGENTS.md` forbid. The log is the only record of ticket state (INV-001), so a failed rewrite can damage the ticket history.

**Options.**
- **A. Approve step 0.** Write "I approve step 0, the rewrite of `tickets.jsonl`". The build then starts when the cold read is done and the update is sent. A plan with such an item starts no step before the update.
- **B. Drop step 0.** I remove it from the plan and start steps 1 to 3 at once. That plan is not reviewed. No existing line of the log changes.

**I recommend B,** because `ticketdesk/tickets.py:36` already computes the due time from the creation time and the priority on every replay. Steps 1 to 3 read no stored `due_at`. B gives up the stored field, and the cold read did not check that choice yet.

**If you do not answer:** the work waits here.

### D1. Can a closed ticket be overdue?

**Why it matters.** A closed ticket with the suffix reads as work that is still late.

**I recommend no,** because the team acts on open tickets only.

**If you do not answer:** a closed ticket is never overdue.

### D2. Which text marks an overdue ticket in `list`?

**Why it matters.** Scripts may read the output of `list`, and the text becomes part of it.

**I recommend `OVERDUE`,** because it is the word the spec for due times already uses.

**If you do not answer:** the suffix is `OVERDUE`.

I wait for your answer to D3.
