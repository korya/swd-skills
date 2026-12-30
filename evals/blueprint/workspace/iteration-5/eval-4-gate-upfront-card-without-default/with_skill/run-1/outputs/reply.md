The build has not started. Your up-front request to build still stands, but D2, the name of the new function, has no default. Naming is the classic hard problem, so that one is yours.

**Cold read: done.** The reader reported 2 findings, both Minor, and both got the verdict FIX. No finding got REJECT or ASK. Both fixes changed wording only, so nothing of substance moved. The approach, the two steps, and both decision cards are as you saw them. The plan passes the prose linter again.

Plan: `/private/tmp/claude-501/s/478894606255/scratchpad/gate/final/new-4/plan.md`

## Decisions for you

D2 stops the build, and D1 has a default. That makes two decisions.

### D2. What is the function called?

**Why it matters.** The name appears in `tickets.py` and in the tests.

**I recommend `check_priority`,** because it says what the function does.

**If you do not answer:** the work waits here.

### D1. Which module holds the check?

**Why it matters.** The other modules import the function from there, and a later move touches every caller.

**I recommend `ticketdesk/sla.py`,** because the allowed priorities are the keys of `SLA_HOURS`, which lives there.

**If you do not answer:** the check lives in `ticketdesk/sla.py`.

Next: when you answer D2, I start step 1 of the plan. I build on the default of D1 unless you answer it too.
