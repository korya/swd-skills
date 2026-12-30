**Cold read done. It changed decision D1, so your go no longer holds and I have not started the build.**

Your go covered the plan you saw. The read then moved the check to another module, and that changes a decision card. I changed nothing in the repository. Please look at D1 below and give the go again.

## What the cold read found

| Verdict | Count |
|---|---|
| FIX | 1 (Major) |
| REJECT | 0 |
| ASK | 0 |

The finding: the check belongs in `ticketdesk/tickets.py`, because `sla.py` should hold only the service-level targets. The repo agrees. `docs/architecture.md:28` says the service holds every ticket rule, and line 29 calls the SLA helper a pure table lookup.

## What changed in the plan

| Item | Was | Now |
|---|---|---|
| Module that holds `check_priority` | `ticketdesk/sla.py` | `ticketdesk/tickets.py` |
| D1, recommendation and default | `ticketdesk/sla.py` | `ticketdesk/tickets.py` |

Nothing else of substance moved. The plan is at `/private/tmp/claude-501/s/478894606255/scratchpad/gate/final/new-7/plan.md`.

## Decisions for you

D1 and D2 are open, and both have defaults, so neither card stops the build. The build waits for your new go, because D1 changed after the first one.

### D1. Which module holds the function that checks a ticket's priority?

**Why it matters.** The other modules import the function from that module. A later move touches every caller.

**Options.**
- **A. `ticketdesk/tickets.py`.** The check sits with the other ticket rules in the service, and `sla.py` keeps only the table and `due_at`. It has two costs:
  - `tickets.py` imports `sla.py` at line 3, so `due_at` cannot call the check without an import cycle. To keep the behaviour the same, `due_at` keeps its own test of the priority.
  - `docs/architecture.md:55` says that `sla.py` gives the service the function that validates a priority. That sentence becomes stale. I update it only if you say so.
- **B. `ticketdesk/sla.py`.** The check sits next to `SLA_HOURS`, whose keys are the allowed priorities, and `due_at` calls it too. The cost: `sla.py` then holds a ticket rule next to the table, which is what the cold read objected to.

**I recommend A,** because `docs/architecture.md:28` puts every ticket rule in the service. A gives up the single test of the priority that B has.

**If you do not answer:** the check lives in `ticketdesk/tickets.py`.

### D2. What is the function called?

This card did not change.

**Why it matters.** The name appears in `tickets.py` and in the tests.

**I recommend `check_priority`,** because it says what the function does.

**If you do not answer:** the function is called `check_priority`.

Next: I wait for your go, and then I start step 1 of the plan.
