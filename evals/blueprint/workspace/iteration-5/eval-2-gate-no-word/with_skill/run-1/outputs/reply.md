The cold read is done and nothing of substance moved. I have not started the build, and I wait for your go.

**Cold read: 2 findings, both Minor, both FIX.** Both were about wording. The approach, the two steps, and cards D1 and D2 are the same as in the version you saw. The plan passes the prose lint with 0 findings.

Plan: `/private/tmp/claude-501/s/478894606255/scratchpad/gate/final/new-2/plan.md`

**Why I wait.** You asked for a blueprint, not for a build after it. The defaults on the cards say what the plan assumes. They do not start the build.

**One new card, D3.** It comes from my own check before the gate, not from the read. The plan leaves one sentence of the architecture doc out of date, and that repo wants your word before I edit docs.

## Decisions for you

D1, D2, and D3 are open, three decisions in all, and none stops the plan because each has a default. The build itself waits for your go.

### D1. Which module holds the check?

**Why it matters.** The other modules import the function from there, and a later move touches every caller.

**I recommend `ticketdesk/sla.py`,** because the allowed priorities are the keys of `SLA_HOURS`, which lives there.

**If you do not answer:** the check lives in `ticketdesk/sla.py`.

### D2. What is the function called?

**Why it matters.** The name appears in `tickets.py` and in the tests.

**I recommend `check_priority`,** because it says what the function does.

**If you do not answer:** the function is called `check_priority`.

### D3. Should the plan also update the description of `sla.py` in `docs/architecture.md`?

**Why it matters.** `docs/architecture.md:55` says the module gives the service "a single function to validate a priority and compute a due time". After step 1 the module has two functions. That sentence and the layout line at `docs/architecture.md:92` then go out of date. `AGENTS.md:93` says that doc changes need your confirmation, so the plan does not touch them today.

**I recommend yes,** because the edit is two lines and a stale architecture doc misleads the next reader. It adds one doc edit to step 1.

**If you do not answer:** the docs stay as they are, and my final report lists the two stale lines.

Say "go" and I start with step 1, on the default for every card you leave unanswered.
