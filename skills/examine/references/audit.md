# Audit axes and the Occam pass

Loaded from `SKILL.md` step 5. Axes 5a to 5d apply to every diff. Axes 5e to 5l apply when
the diff touches what they cover. The Occam pass (step 6) follows the axes. The
foundations pass (step 8) follows it. The last section covers a target that is a
document, not a diff.

**Citation rule for 5e to 5i.** A finding on architecture, conventions, security, privacy,
or testing cites the project rule it breaks, by file and section. With no project rule, name
the outside standard (OWASP, GDPR) and say there is no project rule. A finding that can cite
neither is at most a Suggestion. An absent doc the diff does not need is one line under Not
reviewed.

## 5a to 5d. Alignment, problem, correctness, completeness

- **5a. Alignment.** Does the code do what the description says? Typical drift: the PR
  claims validation, and the diff adds a validator that nothing calls.
- **5b. Problem solved.** Walk one failure case from the problem statement through the new
  code. Does it now work?
- **5c. Correctness.** Walk these angles. Each can go to a read-only subagent.
  1. **Line plus enclosing function.** Read every hunk, then the whole function around it.
     Bugs on unchanged lines of a touched function are in scope. For each line, ask what
     input, state, or timing makes it wrong. Code copied from an existing pattern deserves
     extra suspicion, because the differences are where bugs live.
  2. **Removed behavior.** For every deleted or replaced line, name the guarantee it gave,
     then find where the new code gives it. If you cannot, that is a candidate.
  3. **Known pitfalls.** The classic traps of the language and framework, wrappers that
     bypass what they wrap, and wasted work on hot paths.
- **5d. Completeness.** For each changed function, find its callers and check whether the
  change breaks any of them: a new precondition, return shape, exception, or ordering. Find
  the sibling call sites the diff should also have changed.

## 5e. Architecture

Does the change respect the documented layering? The common violation is a module boundary
bypassed because it was inconvenient.

## 5f. Conventions

Check against the agent instruction files and guidelines from step 2, not your own taste.
Quote the rule and the line that breaks it.

## 5g. Security

Check that outside input is validated before use. Check that SQL, shell, template, and HTML
output is parameterized or escaped. Check that new endpoints enforce auth at the same layer
as existing ones, and that no secret reaches logs, tests, or error responses.

## 5h. Privacy

Check new personal data against the project policy. Look at fields, logs, and telemetry for
tagging, redaction, retention, tenant filtering, and data residency.

## 5i. Testing and risk coverage

Name the top three ways this change could break production. For each, find the automated or
documented manual test that would catch it. An uncovered named risk is an Issue with a
severity, whether or not the project documents a coverage expectation. Missing tests with no
named risk and no documented expectation are a Suggestion. Check CI results and whether
manual testing names its steps and environment.

## 5j. Load-bearing assumptions

Check each non-obvious claim the change rests on against an outside source. That can be the
library's docs or source, the runtime docs, a measurement, or the target versions. An unverified
load-bearing assumption is the usual cause of "tests passed but prod broke".

## 5k. Reversibility

Ask what happens if this ships and must be rolled back. Destructive migrations, schema
changes old code cannot read, and irreversible external side effects are Critical or High.
Prefer additive steps: add a nullable column, backfill, drop later. Check that a new path can
be turned off without a revert.

## 5l. Dependencies

For each added or bumped dependency, check three things on sight. A suspected typosquat of a
known package name is Critical. A wildcard range or a pin to an unreleased commit is a
finding. So is a known CVE for the version in use. Age or distance from the latest major is
only a reason to look. It becomes an Issue only with evidence such as a CVE, an end-of-life
notice, or a project policy.

## 6. The Occam pass

The audit asks "is it wrong?". This pass asks "is it more than needed?". Look for:

- **Premature optimization.** Caching, pooling, or cleverness with no measured need.
- **Speculative generality.** Abstractions, flags, and extension points for futures nobody
  scheduled. An interface with one implementation.
- **Over-defensive code.** Guards for states the types or call graph already exclude, and
  fallbacks that hide the error. Validation at a trust boundary is required, not
  over-defensive.
- **Reinvention.** An existing utility the change should have used.
- **Band-aids.** A special case at the call site where the shared mechanism should change.
  Name that mechanism.
- **Deletion candidates.** A new module or indirection that could fold into its caller.

A simplification must clear the same evidence bar as any finding. Walk it against the
constraints from steps 1 and 2 and say which you checked. Simpler means fewer concepts and
failure modes, not fewer lines. Over-engineering defaults to a Suggestion. It becomes an
Issue, usually Medium, only with a concrete cost: a new moving part to operate, or a pattern
nearby code will copy.

## The foundations pass

A serious finding can be a bug. It can also be a symptom of a hole in the design. This
pass asks which. When it runs, the work is required. The conclusion is free: "checked, and
it holds" is a normal result.

**When.** In any round, the first one too, when one of these holds:

- A Critical or High finding survived step 7.
- Several findings share one cause, whatever their severity.
- You doubt an assumption or a decision that the design rests on, and you can name it.
- `rounds.md` requires it.

You have read the problem, the code and the design, so trust that doubt. It needs no
serious finding and no proof to start the pass. An unease that you cannot name starts
nothing.

1. Restate the problem from the ticket, not from the PR. Does the change still solve it?
2. Check the requirements the change claims to meet. Look for a gap, a conflict, or a
   product decision that the code made silently.
3. Test each assumption the design rests on, with the plan or the description open.
4. Revisit the approaches you sketched in step 3 of `SKILL.md`, with all findings in view.

Then ask one question of each Critical or High finding, and of each shared cause. Could
another bug of this kind exist that the obvious fix would not catch? Name the level of the hole: the requirements, the design, or
the implementation. A hole in the implementation needs its fix and no more.

**A push.** It needs a signal only. One signal is a check that fails without proof. The
other is a yes to that question, with the hole in the requirements or the design. Suggest
that the author steps back before patching. Name the one assumption or decision to check
again, and the findings that point to it.

A push is a Question that starts with "Step back:", and the headline mentions it. It never
changes the verdict. With no assumption or decision to name, write no push.

**A foundations finding.** It needs proof. It names the assumption that fails and shows
the evidence, or it cites two passages that conflict. It is an Issue, and it goes through
step 7 like any other finding. Its locator is `arch:` or `meta:`, or `doc:` for a document.

When it holds, the headline tells the author to step back and names what to reconsider.
Write no push for the same point.

**A proposal.** It needs a CONFIRMED Issue of High or above whose cause lies in the
requirements or the design. It also needs a better design that you can name. Check it by
the rule in `verify.md`. Then add these fields to that Issue:

- **Proposal:** the better design, in two to four sentences. Mark it as proposed. The
  owner decides.
- **Removes:** the findings it makes impossible, by ID.
- **Costs:** what must be rewritten, what it risks, and what it delays.
- **Options:** change the design in this PR, split the change off, or keep the design and
  write the limit down. For a document, the first option is to rework the document before
  anything is built.
- **Recommendation:** one option, with the reason.

Read the project's stage from the PR description, the linked issue, the plan and the
roadmap. On a first slice or a prototype, recommend a redesign only when the hole defeats
the slice's own goal. When nothing states the stage, say so in the Recommendation and
judge as for a first slice. No proposal is the normal case.

## Document targets

The skill is built for a diff. A target can also be a document about a change that is not
built yet: a plan, a design brief, an artifact, or a summary. The steps stay the same, and
the points below change. Keep the review in proportion. A short summary gets a short
review.

- **Steps 1 to 4 run as written.** The document is the description, and the repo on `HEAD`
  is the base. Sketch your approaches before you read the document's solution. The approach
  gate matters most here, because nothing is built and a wrong approach is cheap to change.
- **Axes that apply:** 5a against the request or the issue, 5b, and 5e to 5l. For 5b, walk one failure case through the proposed design. For 5i, name the top three
  risks and the test the document plans for each.
- **Axis 5j carries the most, in both modes.** Check every claim the document makes about the system today
  against the code. Recompute its numbers and its examples.
- **Check the document against itself.** Look for sections that disagree, a code sketch
  that does not fit the interface it shows, and an open decision that another section
  already settles.
- **Check it against what merged since.** Run `git log` on the areas the document names. A
  change that landed after it was written can settle or break a part of it.
- **Quick mode keeps the three checks above.** It runs 5a, 5b, 5i, and 5j. It skips 5e to
  5h, 5k, 5l, and the Occam pass, and lists those under Not reviewed.
- **Axes that do not apply:** 5c and 5d, because no code changed. The host's built-in review
  does not run. List all three under Not reviewed.
- **Locators and headline.** Use `doc: <section>` for a finding in the document, and
  `file:line` for a claim about the code. The headline says approve, approve with fixes, or
  rework.
- **Posting.** A document outside a PR has nowhere to post. Print the report and save it to
  a file. A document in a PR follows the posting rules of `SKILL.md`.
