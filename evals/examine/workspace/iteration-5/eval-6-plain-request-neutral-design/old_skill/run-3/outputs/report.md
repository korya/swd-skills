# Examine: make targets design (branch `design/make-targets`, document target)

Reviewed commit `181c40f` against `main` at `b1301ae`. The change is one new file,
`docs/design/make-targets.md`, a design proposal that is not built yet.

Mode is quick, because the change is one document of 27 lines with no code. An
independent subagent gave the verdict on each Medium issue.

## Headline

Approve with fixes, because the proposed Makefile works but both reasons the document gives
for building it are false.

## Approach fit

The proposal matches the obvious approach, a small Makefile that wraps the documented test
command. I sketched that approach before I read the document, next to "do nothing" and "a
check script". A prototype built from the document ran both targets with exit 0.

## Issues

### Medium (fix now or as a follow-up)

#### M1: The problem that the document states does not exist

- **Locator:** `doc: Problem` (`docs/design/make-targets.md:7-8`)
- **What:** The section says a new contributor must read the test files to find the test
  command. It also says the README does not give the command. The README gives it, and so
  does `docs/testing.md`.
- **Evidence:** `README.md:5` reads "Run tests: `python3 -m unittest discover tests -v`".
  `docs/testing.md:6` reads "- Run: `python3 -m unittest discover tests -v`". Both lines
  are on `main` and on the branch.
- **Verdict:** CONFIRMED. The verifier found both lines and judged both sentences of the
  section false.
- **Why Medium:** A reader cannot tell what the Makefile is for, because its stated benefit
  is already delivered. The proposal also plans no edit to either doc. After the build, the
  command lives in three places that can drift, and no doc names the new targets.
- **Fix:** Rewrite the section around the benefit that is real. `make check` catches a
  syntax error in a module that no test imports (see What was done well). Then add one step
  to the Proposal. Change `README.md:5` and `docs/testing.md:6` to name the make targets.

#### M2: The `CLAUDE.md` rule that the proposal relies on does not exist

- **Locator:** `doc: Proposal` (`docs/design/make-targets.md:18-19`)
- **What:** The document says "`CLAUDE.md` already asks agents to run `make test` before
  every commit". `CLAUDE.md` holds four rules. None of them names `make`, a commit, or a
  test run.
- **Evidence:** `CLAUDE.md:3-6`. The command `git grep -n -iwE 'make|makefile|commit'`
  returned no match outside the design document on any of the four local branches.
- **Verdict:** CONFIRMED. The verifier searched every commit and the parent directories
  and found no such rule.
- **Why Medium:** The sentence tells the builder that agents will run the target as soon as
  it exists. No rule asks them to, so they will not. The Scope section then leaves out the
  one edit that would make the sentence true.
- **Fix:** Delete the sentence, or put the rule in scope. To put it in scope, add one line
  to `CLAUDE.md` and say which target it names (see Q1).
- **Cites:** `CLAUDE.md:3-6`

#### M3: `make check` does not compile `migrations/`

- **Locator:** `doc: Proposal` (`docs/design/make-targets.md:16`)
- **What:** The target compiles `app` and `tests` only. No test imports a migration. A
  migration file with a syntax error therefore passes `make check`.
- **Evidence:** I built the Makefile as the document describes it, in a scratch clone. I
  added a syntax error to `migrations/001_init.py`. `make check` exited 0.
  `python3 -m compileall -q migrations` exited 1.
- **Verdict:** CONFIRMED. The verifier repeated the run with a new file,
  `migrations/002_broken.py`, and got the same two exit codes. The verifier also noted that
  no check covers migrations today, so this is a miss and not a regression.
- **Why Medium:** The document presents `check` as the check for the repo, and it skips one
  of the three source directories. `docs/invariants.md` §3 puts rules on migrations. The
  unmerged branch `feature/discounts` adds a second migration file.
- **Fix:** Use `python3 -m compileall -q app tests migrations`. With that change, the same
  broken migration made `make check` exit 2 in my run.
- **Cites:** `docs/invariants.md §3 (Reversible migrations)`

#### M4: The test plan never shows a target that fails

- **Locator:** `doc: Tests` (`docs/design/make-targets.md:27`)
- **What:** The only planned step is one run of each target on a tree that passes. A
  Makefile that hides a failure also passes that plan. One example is a recipe line that
  starts with `-`. Another is a line that ends with `|| true`.
- **Evidence:** The repo has no CI and no hooks, so the make target is the only gate. In my
  prototype, one failing test made `make test` and `make check` exit 2. The plain build is
  therefore correct, but the plan does not prove it.
- **Verdict:** CONFIRMED as a gap in the plan. The verifier noted that a plain Makefile
  with two recipes propagates a failure. Harm needs a recipe that hides the exit status.
- **Why Medium:** A check that cannot fail is the first risk of this change, and the plan
  has no test for it.
- **Fix:** Add two steps to the Tests section. Break one test and confirm that `make test`
  exits non-zero. Add a syntax error to one file and confirm that `make check` exits
  non-zero.
- **Cites:** No project rule covers tooling. `docs/testing.md` states the same principle
  for money and lookup paths, which need failure-path tests and "not just the happy path".

### Low (defer)

- **L1** [`docs/design/make-targets.md:14`] `make test` inherits a blind spot of the
  command it wraps. A failing test in `tests/sub/` with no `__init__.py` still gave
  "Ran 3 tests" and exit 0. No such directory exists today.
- **L2** [`docs/design/make-targets.md:23`] "The suite has three test files today" is
  wrong. `tests/` holds two files with three tests between them.

## Questions

- **Q1** [`doc: Proposal`] Which target must a contributor or an agent run before a commit?
  The title says one command. Line 18 names `make test`, but `make check` is the superset.
- **Q2** [`doc: Problem`] What prompted this document? If a broken file reached `main`,
  state that, because it decides what `check` must cover.

## Suggestions

#### S1: Declare the targets `.PHONY` and make `test` a prerequisite of `check`

- **Locator:** `doc: Proposal` (`docs/design/make-targets.md:12-16`)
- **What:** The document does not ask for `.PHONY`. It also runs `make test` from inside
  the recipe of `check`.
- **Why it would be better:** Without `.PHONY`, a stray file named `check` disables the
  target. In my prototype, `touch check` and then `make check` printed
  "make: 'check' is up to date." and exited 0 with nothing run. A prerequisite also removes
  the nested `make` call.
- **Sketch:** I ran the Makefile below. It exited 0 on a green tree and exited 2 with a
  broken migration. It still ran both steps with a stray `check` file present.

```make
.PHONY: test compile check

test:
	python3 -m unittest discover tests -v

compile:
	python3 -m compileall -q app tests migrations

check: compile test
```

## Gaps

- The repo has no `.gitignore`. Both targets leave `app/__pycache__/` and
  `tests/__pycache__/` as untracked files. The bare test command does the same on `main`,
  so the proposal does not cause it.
- `make check` adds a syntax check and nothing more. `app/api.py` and `app/support.py`
  still have no test that imports them. The document does not state this limit.
- The commit body is empty. The document carries the description, so nothing is lost here.

## What was done well

- [`docs/design/make-targets.md:3`] "Status: draft, not built." tells the reader at once
  that no code backs the text.
- [`docs/design/make-targets.md:14`] `make test` wraps the exact command from `README.md:5`
  and `docs/testing.md:6`. The three strings match, so the target changes no behavior.
- [`docs/design/make-targets.md:16`] The `compileall` step earns its place. No test imports
  `app/api.py` or `app/support.py`. With a syntax error in `app/support.py`, the bare test
  command and `make test` exited 0, and `make check` exited 2.
- [`docs/design/make-targets.md:23`] The Scope section rules out changes to `app/`, which
  keeps the change small.

## Verified

- The problem check on `main` failed, and that is M1. The test command on `main` ran 3
  tests and printed "OK".
- The approach gate passed. The proposal is the first of my three sketches.
- The prototype Makefile ran `make test` and `make check` with exit 0. That held with GNU
  Make 4.4.1 and with the system GNU Make 3.81.
- Nothing merged into `main` after the author wrote the document. `main` is still at
  `b1301ae`. The two unmerged feature branches add test files and one migration. Neither
  adds a Makefile or changes `README.md` or `CLAUDE.md`.
- No candidate was refuted. Five candidates went to a verifier, and all five came back
  CONFIRMED. One of them, the missing doc edits, is folded into the fixes of M1 and M2.
- The gap sweep by a fresh reviewer found two more points. I reran the first and reread
  the code for the second. They are L1 and the second Gap.
- The document plans no test for any of the top three risks of this change.

| Risk after the build | Test that the document plans |
|---|---|
| A target reports success on a failure | None. See M4. |
| `check` passes on broken code that it never reads | None. See M3. |
| Nobody runs the target, or its command drifts from the docs | None. The fixes of M1 and M2 cover it with doc edits. |

## Not reviewed

- Axes 5c and 5d and the built-in review of the host do not apply to a document.
- Quick mode skipped axes 5e to 5h, 5k and 5l, and the Occam pass. I did run axis 5j,
  because the skill says it carries the most on a document.
- No project rule governs a Makefile or `docs/design/`, so I had no convention to check
  the document against.
- I did not review the code in `app/`, because the document changes none of it. One line
  caught my eye in passing. `app/billing.py:19` multiplies cents by a float, and
  `docs/invariants.md` §2 forbids floats in money paths. The line is already on `main`.
- I did not review the two unmerged feature branches. The sweep reported a bug on
  `feature/discounts`, and I read the two lines it names. `app/db.py:18` now returns
  `None`, and `app/support.py:10` subscripts that value. The sweep says `make check` exited
  0 on that branch. I did not repeat that run.
- I ran GNU Make 4.4.1 and 3.81 on macOS with Python 3.15.3. I did not test BSD make,
  Windows, or another Python version.
- L1, L2, the questions, and S1 had no independent verifier. Their evidence is my own
  runs.
