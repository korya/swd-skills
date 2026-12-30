# Step back: is the approach wrong?

Loaded from `SKILL.md` step 3. It runs in every round, before any verdict.

A reviewer reports symptoms, one at a time. You know the solution and its plan, so you
can see what the symptoms share.

## The question

Does any finding, or several together, say that the approach is wrong, and not just a
line? Answer it in every round, also in the first. Put the answer and its reason in the
report, in one or two sentences.

## Signals

One signal opens a step back. One finding is enough.

- A finding breaks an assumption the design rests on. Read the plan and the spec again.
  Never answer this from memory.
- A finding violates an invariant or a spec requirement.
- The honest fix is a special case, or one guard repeated in several places.
- Another bug of this kind could exist that the fix would not catch.
- Several validated findings share one mechanism or one component.
- A finding lands on code that an earlier round already fixed.
- The reviewer asks for a restructure, of the code or of its design document.
- You doubt the design yourself. A doubt needs no further reason.

## Earlier rounds

Read every earlier round and what each one changed. List the findings by cause, across
all rounds. From round three, the answer cites the earlier rounds. It names the class
they form, or it shows why they are unrelated.

## Dismissing a signal

A doubt can open a step back. Only evidence can close one. You designed this solution,
so your instinct defends it. To dismiss a signal that fired, cite the code, the plan, or
an experiment that shows the approach holds. "The other findings cover it" is not
evidence.

## Name the class

When the step back holds, write down four things:

- **The class**, in one sentence: what every member shares.
- **The level** of the hole: the requirements, the design, or the implementation.
- **The members**: the findings of this round and of the earlier ones.
- **The class fix**, and its cost next to the patches it replaces.

## Who decides

- **Implementation level, in code this PR introduced.** The class fix replaces the
  patches, with no question to the user. It closes the class with the least code. It adds
  no feature. Give the members one verdict through the class, such as "ACCEPT through C1".
- **Design or requirements level.** The fix changes the plan, the spec, or the PR's
  approach. Hold the members as NEEDS-INPUT and edit nothing for them. Ask one decision
  card: patch each finding, fix the class in this PR, or split the work. Give the cost of
  each and recommend one. The user sizes this fix. A redesign that the user picks goes
  through `/blueprint`.
- **A hole that the base branch already has.** DEFER the class. This PR repairs only
  what it made worse.

A finding that failed the weighing in `triage.md` never justifies a class fix. It never
enlarges one either. When the smallest fix for the class happens to cover it, say so.

## When it does not hold

Say so in one sentence, with the reason. Unrelated findings stay separate. Never hunt
for a class. A redesign that no signal asked for is scope creep.
