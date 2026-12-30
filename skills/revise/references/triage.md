# Triage: cross-validation and verdicts

Loaded from `SKILL.md` step 2. Every finding is tested before it is believed.

## Decompose before judging

A finding is one claim plus one proposal that can be judged on its own. "This handler
ignores errors, and the whole module should use the Result pattern" is two findings with
two verdicts. Keep the reviewer's words on each, so the reply can quote what it answers.

## Cross-validate every claim

List what each finding asserts about the code's behavior, a requirement, a risk, or a
convention. Check each assertion:

- **Against the code on `HEAD`.** Read the lines the finding talks about. Run the
  two-minute experiment when behavior is disputed. Reviewers work from diffs and memory.
  The code is the arbiter.
- **Against the design and specs.** A finding that appeals to "the architecture" or "the
  requirements" gets the doc opened and the passage found, or the appeal is marked
  unfounded.
- **Against the repo's conventions.** Find the convention in the repo's docs or its
  dominant pattern, or drop the claim.
- **Against the PR's intent.** The description, the linked issue, or the plan defines what
  this PR is for. A finding can be correct and still belong to a different PR.

Record evidence per assertion: `file:line`, a quoted doc passage, or experiment output. A
load-bearing claim you cannot validate either way makes the finding NEEDS-INPUT. Prose with
no checkable claim is opinion. If argument quality is all a finding has, it is a REJECT
with the missing evidence named.

## The scope fence: origin, must-fix, a home, the weighing

A true finding is not yet a change. This PR solves one problem at one level of quality.
Apply these tests in order. The first one that settles the finding ends it.

1. **Origin.** Compare with the base branch and give the finding one origin. Put the
   evidence in the table.
   - **PR.** This PR introduced the flaw.
   - **Base.** The base branch has the flaw too. It is a DEFER when it is real and a
     REJECT when it is theoretical. It is never a change in this PR. One exception: the
     PR's own new behaviour fails because of that flaw. Then judge it as a PR finding.
   - **Ask.** Nothing is broken. The finding asks for more: a feature, a guard, a test
     layer, a restructure.
2. **Must-fix.** Three kinds of PR finding are always fixed in this PR. A low severity
   or a low likelihood does not excuse them, and no later test overrules this one.
   - The same input gives a worse outcome than on the base branch, for behaviour that
     existed there.
   - Security or data integrity gets weaker. This holds for new code too.
   - The new behaviour fails on its main path, so it does not do what the PR claims.
3. **A home.** Search the open issues, the roadmap, and what the PR declares out of
   scope. A finding that one of them covers is a DEFER with the link.
4. **The weighing.** Every other finding is weighed, a rare sequence or an odd input in
   the PR's new feature included. Write one sentence: who is hurt, when, and how often at
   this project's stage. Then set it against the cost and the risk of the fix.
   - A first slice does not have to be bulletproof.
   - A cheap fix is no reason to accept an unlikely finding. Its cost is also the
     contract it changes, the tests it needs, and the next review round.
   - A finding that fails the weighing is a DEFER when a later stage will need it, and a
     REJECT otherwise.
   - A finding whose sentence you cannot write is not an ACCEPT.
5. **The simplest fix for the cause.** If the observation is right but the proposal is
   oversized, that is PARTIAL. An abstraction for one caller is oversized.
6. **Practical or theoretical.** A guard for inputs the type system, the call graph, or a
   single trusted writer already excludes is theoretical. So is a fallback that masks a
   failure the same path already surfaces. Failing loud there is correct. The carve-out
   is a trust boundary, where defensive code is required.

**A promise that is too wide.** Sometimes text that this PR added promises more than the
code does, on a finding that failed the weighing. Then the fix can be to narrow the text.
Never do that for a must-fix finding, or for a promise the base branch already made. A
change to a product spec is the user's decision. Ask it as NEEDS-INPUT.

**Trivial corrections stay cheap.** A wrong citation, a stale comment, or a typo in text
this PR wrote costs less than its verdict. ACCEPT it without the weighing.

**The stage.** Step 1 reads it from the PR description, the linked issue, the plan, and
the roadmap. When none of them states it, ask once as NEEDS-INPUT, and propose a one-line
note for the repository's docs. Never assume the bar of a finished product.

## NEEDS-INPUT and the counts

NEEDS-INPUT is a holding state, not a verdict. Use it when the decision needs knowledge
only the user has, such as priorities, product intent, or deployment reality. Batch the
questions, ask once, and wait.

A run that accepts everything or rejects everything is suspicious. For each ACCEPT that
is neither must-fix nor trivial, read its "who is hurt" sentence again.
