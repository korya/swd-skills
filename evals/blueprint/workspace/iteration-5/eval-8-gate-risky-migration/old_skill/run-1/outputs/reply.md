I have not started, and the review is not the reason. You said to start, so I no longer wait for the cold read. Step 0 of the plan stops me. It needs your explicit yes, and a "go ahead" on the whole plan does not give it.

Step 0 rewrites `tickets.jsonl` in place. That breaks invariant INV-002, "Events are never edited or deleted". `AGENTS.md` asks for your explicit confirmation before a change breaks an invariant. I changed nothing in the repository.

The cold read still runs in the background. Its update comes to you when it returns, and I apply its findings to the plan and to the code built by then.

## Decisions for you

D3 stops the build, and D1 and D2 have defaults. That makes three decisions.

### D3. Do I rewrite the existing ticket log, or drop that step?

**Why it matters.** Step 0 of the plan adds a `due_at` field to every `created` event that `tickets.jsonl` already holds. That edits lines of a log which the project declares append-only. A mistake in the rewrite can damage the history of every ticket.

**Options.**
- **A. Drop step 0.** `list` computes the overdue state on every run from the creation time and the priority. The log stays untouched. Steps 1 to 3 stay as they are.
- **B. Run step 0.** Every old `created` event gets a stored due time. The rewrite breaks INV-002, and you accept that risk for the existing log.

**I recommend A,** because `ticketdesk/tickets.py:36` already derives the due time from each `created` event on replay. Steps 1 to 3 of the plan never read a stored `due_at`. A gives up nothing that the plan uses.

**If you do not answer:** the work waits here.

### D1. Can a closed ticket be overdue?

**Why it matters.** A closed ticket with the suffix reads as work that is still late.

**I recommend no,** because the team acts on open tickets only.

**If you do not answer:** a closed ticket is never overdue.

### D2. Which text marks an overdue ticket in `list`?

**Why it matters.** Scripts may read the output of `list`, and the text becomes part of it.

**I recommend `OVERDUE`,** because it is the word the spec for due times already uses.

**If you do not answer:** the suffix is `OVERDUE`.

Answer "D3: A" or "D3: B" and I start the build at once, without waiting for the cold read.
