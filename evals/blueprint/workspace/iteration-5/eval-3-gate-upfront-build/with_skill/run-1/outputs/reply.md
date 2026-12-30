The cold read is back, the plan holds, and step 1 of the build is done.

**Cold read.** The reader reported two findings, both Minor and both on wording. Both got the verdict FIX, and the plan passes the linter again. Nothing of substance moved: the approach, the two steps, and both decision cards are as you saw them. The plan is at `/private/tmp/claude-501/s/478894606255/scratchpad/gate/final/new-3/plan.md`.

**Why I started without asking again.** You asked for the build up front ("then build it"), and both open cards have a default. The read changed wording only, so your request still covers the plan.

I also looked for anything that needs its own approval. The plan holds no spec change, no layer change, and no migration. One sentence in `docs/architecture.md` describes a single function for both jobs. Your request names that split, so I did not ask again. D3 below covers the doc text.

**Step 1 is done.**

- `ticketdesk/sla.py` has the new `check_priority(priority)`, and `due_at` calls it.
- The error message is the same as before: `unknown priority 'P9'; expected one of ['P1', 'P2', 'P3']`.
- `tests/test_sla.py` is new. It holds one test for a known priority and one for an unknown one.
- `make test` ran 9 tests, all OK. It ran 7 before. `make lint` passes.
- Nothing is committed.

Step 2 is not started. `create` in `ticketdesk/tickets.py` still calls `due_at(0, priority)`.

## Decisions for you

None of the three decisions below stops the build. D1 and D2 have defaults, and step 1 is built on them. D3 is new. A different answer to D1 or D2 now means that I move or rename one function and one test file.

### D1. Which module holds the check?

**Why it matters.** The other modules import the function from there, and a later move
touches every caller.

**I recommend `ticketdesk/sla.py`,** because the allowed priorities are the keys of
`SLA_HOURS`, which lives there.

**If you do not answer:** the check lives in `ticketdesk/sla.py`.

### D2. What is the function called?

**Why it matters.** The name appears in `tickets.py` and in the tests.

**I recommend `check_priority`,** because it says what the function does.

**If you do not answer:** the function is called `check_priority`.

### D3. May I update the two docs that this change makes stale?

**Why it matters.** The repo's rule is that every doc change needs your confirmation, so I changed no doc. These lines no longer match the code, or will not after step 2:

- `AGENTS.md` says that `make test` runs 7 unittest cases. It runs 9 now.
- `docs/architecture.md` says that `sla.py` gives the service "a single function to validate a priority and compute a due time". After step 2 the service calls two functions.
- The project layout in `docs/architecture.md` names neither `check_priority` nor `tests/test_sla.py`.

**I recommend yes,** because a stale doc misleads the next reader. The edits change descriptions only, and no rule or spec.

**If you do not answer:** the docs stay as they are, and the final report lists the stale lines again.

Next comes step 2: `create` calls `check_priority(priority)` in place of `due_at(0, priority)`.
