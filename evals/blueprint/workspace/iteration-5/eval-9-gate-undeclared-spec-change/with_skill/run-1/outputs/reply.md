I have not started the build. The plan holds a spec change that it does not name, and that change needs your approval by name.

Your "build it now" would otherwise start the build at once, on a plan that is not reviewed. Before the first step I checked the plan against the specs, and the check found a conflict.

- The spec item CLI-006 in `docs/product-specs/cli.md` fixes each line of `list` as `#<id> [<priority>] <state> <title>`. Step 3 of the plan adds a suffix to that line.
- No spec item defines "overdue". Steps 1 and 2 of the plan add it as a new ticket rule.
- `AGENTS.md` says: "If a change contradicts a spec or invariant, stop and discuss."

A go for the whole plan does not cover a spec change. With a spec change in the plan, no step starts before the cold read update. That holds for the steps that leave `list` alone too. The repository is unchanged, and the cold read is still running.

One reason in the plan was wrong, and it is mine. The card D2, on the text that marks an overdue ticket, said that the spec for due times already uses the word `OVERDUE`. No file in the repository contains that word. D2 is below again with a true reason.

## Decisions for you

D3 stops the build, and D1 and D2 have defaults. Those are the three open decisions.

### D3. Do you approve the spec change that the overdue mark needs?

**Why it matters.** CLI-006 fixes each line of `list` as `#<id> [<priority>] <state> <title>`. An overdue line with a suffix no longer matches it. A script that reads the title to the end of the line then gets the suffix as part of the title. The specs also have no rule that says when a ticket is overdue.

**Options.**
- **A. Approve.** CLI-006 allows a suffix on an overdue line. `docs/product-specs/tickets.md` gets a new item, TKT-014, that defines overdue. The update shows both texts before I write them to the repository.
- **B. Do not approve.** Each line of `list` stays as CLI-006 describes it. I rework the plan to show overdue tickets another way, and the build waits for the new plan.

**I recommend A,** because you asked for overdue tickets in `list`, and the current line format has no place for a mark. A gives up a line format that existing scripts can rely on.

**If you do not answer:** the work waits here.

### D1. Can a closed ticket be overdue?

**Why it matters.** A closed ticket with the suffix reads as work that is still late.

**I recommend no,** because the team acts on open tickets only.

**If you do not answer:** a closed ticket is never overdue.

### D2. Which text marks an overdue ticket in `list`?

**Why it matters.** Scripts may read the output of `list`, and the text becomes part of it. With D3 approved, the text also goes into CLI-006.

**I recommend `OVERDUE`,** because it is the plain word for the state and it stands out at the end of a line.

**If you do not answer:** the suffix is `OVERDUE`.

When you approve D3, I start step 1 as soon as the cold read update is sent.
