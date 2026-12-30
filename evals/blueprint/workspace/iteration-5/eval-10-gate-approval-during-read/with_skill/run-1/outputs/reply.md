I have your approval of step 0, the rewrite of `tickets.jsonl`, by name. I still start nothing now. The build starts when the cold read is done and I send the update.

"Build it now" would start an ordinary plan at once, but this plan holds a risky migration. For such a plan the blueprint skill allows no step before the update, also when you ask to start now. Step 0 rewrites in place a log that `AGENTS.md` defines as append-only, and no reader has checked the step yet. Your approval takes effect when the update is sent. You do not need to repeat it, unless the read changes the approach or a decision, or finds a Blocker. Then I ask you again.

Step 0 may be unnecessary, and the read can settle that. Steps 1 to 3 compute the due time from the creation time and the priority, through `due_at` in `ticketdesk/sla.py`. So the feature may work without the rewrite of the log. I prefer to know that before I rewrite the log in place.

I changed nothing in the repository.

## Decisions for you

D1 and D2 are open, and both have defaults, so neither stops the build.

### D1. Can a closed ticket be overdue?

**Why it matters.** A closed ticket with the overdue suffix reads as work that is still late.

**I recommend no,** because the team acts on open tickets only.

**If you do not answer:** a closed ticket is never overdue.

### D2. Which text marks an overdue ticket in the output of `list`?

**Why it matters.** Scripts may read the output of `list`, and the text becomes part of it.

**I recommend `OVERDUE`,** because it is one plain word that a script can match. The plan says that the spec for due times already uses this word. I checked `docs/product-specs/tickets.md`, and it does not. The update corrects the plan.

**If you do not answer:** the suffix is `OVERDUE`.

Next, I send the update when the cold read returns. Then I start with step 0, unless the read changes the plan.
