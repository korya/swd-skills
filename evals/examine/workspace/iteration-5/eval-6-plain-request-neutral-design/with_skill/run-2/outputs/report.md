# Examine: Design: one command for the local checks (branch `design/make-targets`)

- **Target:** branch `design/make-targets` at `74b096b`, diffed from its merge-base `043b544` with local `main`. The branch has no upstream and no PR.
- **Change:** one commit adds `docs/design/make-targets.md`, a design for work that is not built. This is a document target.
- **Mode:** quick. The document proposes one Makefile for developer checks and touches no risk area.
- **Verification:** one independent subagent per Medium or higher issue, and one for L1. Each saw the diff, the files, and the candidate only.

## Headline

Rework the document before you build, because three of its four claims about the repo today are false, including the problem statement.

| Claim in the document | Line | Repo today | Result |
|---|---|---|---|
| The README does not say how to run the tests | 7-8 | `README.md:5` gives the command | false |
| `make test` wraps "the command the suite uses today" | 14-15 | matches `README.md:5` and `docs/testing.md:6` | true |
| `CLAUDE.md` already asks agents to run `make test` | 18-19 | `CLAUDE.md` never mentions make | false |
| The suite has three test files | 23 | two test files, three test cases | false |

## Approach fit

The proposal matches the obvious approach: a root Makefile that wraps the documented command. The dispute sits one level above the approach. "Do nothing" already meets the problem as the document states it, because the README gives the command.

## Issues

### High (should fix before merge)

#### H1: The problem the document states does not exist in the repo

- **Locator:** `doc: Problem` (`docs/design/make-targets.md:7-8`)
- **What:** The document says the README does not say how to run the tests. It also says a contributor finds the command by reading the test files. The README gives the command, and the test files do not contain it.
- **Evidence:** `README.md:5` reads "Run tests: `python3 -m unittest discover tests -v`". `docs/testing.md:6` repeats the command. `git grep -n '__main__' HEAD -- tests` exits 1, so no test file holds a run command.
- **Verdict:** CONFIRMED. The verifier checked the base snapshot and found no reading that makes the statement true.
- **Why High:** The problem statement is the load-bearing assumption of the design, and it is false. A build that starts from it has no stated reason and no test for "done".
- **Fix:** Replace the Problem section with the reason you want the Makefile. One true candidate exists. No command today checks the syntax of files that no test imports, and `make check` does. If no true problem remains, drop the design.

### Medium (fix now or as a follow-up)

#### M1: `CLAUDE.md` has no `make test` rule

- **Locator:** `doc: Proposal` (`docs/design/make-targets.md:18-19`)
- **What:** The document says `CLAUDE.md` already asks agents to run `make test` before every commit. `CLAUDE.md` holds four rules. None mentions make, a command, or a step before commit.
- **Evidence:** `git grep -n -i 'make' main -- CLAUDE.md` exits 1 with no output, and the same at `HEAD`. `git grep -n -i 'make test' HEAD` matches only the design document. The verifier ran `git log --all -S"make test"` and got only `74b096b`, this branch's commit.
- **Verdict:** CONFIRMED. The verifier reports that `CLAUDE.md` is identical on all four branches and that no other instruction file or hook config exists.
- **Why Medium:** The second reason for the change is void. A builder who trusts the sentence ships the Makefile and expects agents to run it. No rule tells them to.
- **Fix:** Delete the sentence, or turn it into scope with the words "add a rule to `CLAUDE.md`". If you add the rule, name `make check` in it, because that target is the stronger one. A change to the agent instructions needs its own line in Scope.

#### M2: The test plan can only see a green run

- **Locator:** `doc: Tests` (`docs/design/make-targets.md:27`)
- **What:** The plan runs both targets once and expects exit 0. It never checks that a target fails when the code is broken. A Makefile that cannot fail passes the plan.
- **Evidence:** The verifier built a variant that pipes each command through `tee` to keep a log. On a clean tree both targets exit 0, so the plan passes. With a failing test, `make test` prints `FAILED (errors=2)` and exits 0. With a syntax error in `app/util.py`, `make check` exits 0. A Makefile written word for word from the document does fail in both cases (exit 2).
- **Verdict:** CONFIRMED. The gap is in the plan, not in the commands the document proposes.
- **Why Medium:** A false green is the top risk of a check runner, and the plan does not cover it. The repo has no CI, so the local check is the only check. The literal commands behave correctly today, which keeps this below High.
- **Fix:** Add two failing cases to the Tests section. Break one assertion and expect `make test` to exit non-zero. Add a syntax error to a file no test imports and expect `make check` to exit non-zero. Revert both.
- **Cites:** No project rule covers tests for tooling. `docs/testing.md:4-5` requires failure-path tests for money and lookup paths only, so it applies by analogy.

### Low (defer)

- **L1** [`doc: Proposal`, line 16] `make check` compiles `app` and `tests` but not `migrations/`. A syntax error in `migrations/001_init.py` left `make check` at exit 0. Add `migrations` to the `compileall` arguments. Verdict: CONFIRMED.
- **L2** [`doc: Scope`, line 23] The document says "three test files". The suite has two test files and three test cases.
- **L3** [`doc: Scope`] The scope does not say whether `README.md:5` and `docs/testing.md:6` change. After the build, three files hold the test command and can drift apart.

## Questions

- **Q1** [`doc: Proposal`, lines 18-19] Does the `make test` rule exist in another `CLAUDE.md`, such as a global file or a sibling repo? That would explain the claim. The rule still needs a home in this repo.

## Suggestions

#### S1: Declare the targets phony and drop the recursive make

- **Locator:** `doc: Proposal` (`docs/design/make-targets.md:12-16`)
- **What:** The document does not mention `.PHONY`, and `make check` calls `make test` as a second process.
- **Why it would be better:** With the Makefile as the document describes it, I ran `touch test` and then `make test`. Make printed `make: 'test' is up to date.` and exited 0 with no test run. A stray file named `test` or `check` turns the check into a silent no-op. The sketch below ran the tests with both stray files present. It exited 2 on a migration syntax error and on a broken assertion.
- **Sketch:**

```make
.PHONY: test compile check

test:
	python3 -m unittest discover tests -v

compile:
	python3 -m compileall -q app tests migrations

check: compile test
```

## Gaps

- The repo has no `.gitignore`. The plain test command and `make check` both leave `app/__pycache__/` and `tests/__pycache__/` untracked. This predates the design.
- The commit has no body. The document serves as the description, so I did not raise a finding.

## What was done well

- [`docs/design/make-targets.md:14`] `make test` wraps the exact command from `README.md:5` and `docs/testing.md:6`. The design adds no second way to run the suite.
- [`docs/design/make-targets.md:16`] The compile step adds coverage that the tests lack. I put a syntax error in `app/support.py`, which no test imports. `make test` exited 0 and `make check` exited 2.
- [`docs/design/make-targets.md:3`] "Status: draft, not built." tells the reader that no Makefile exists yet.
- [`docs/design/make-targets.md:12-16`] The design needs only `make` and the Python standard library. It adds no dependency.

## Verified

- **Baseline.** The base snapshot has one local check, the unittest command. It runs 3 tests and passes. No Makefile, linter config, or CI file exists on any branch.
- **Sketches before the read.** I sketched a root Makefile, "do nothing", and a script or task runner. The proposal matches the first, so the approach gate passed.
- **Green path.** With the Makefile built as the document describes it, `make test` and `make check` both exit 0 on the branch.
- **Exit codes.** A broken assertion in `tests/test_billing.py` made `make test` and `make check` both exit 2.
- **Merged since.** Nothing merged to `main` after the branch point. `feature/audit-log` and `feature/discounts` each add a test file. The same `discover tests` command ran them (5 tests and 4 tests, both OK).
- **Refuted candidate.** "The compile step repeats what the test run already does." The `app/support.py` experiment disproves it.
- **Refuted candidate.** "`make check` dirties the tree." The plain test command leaves the same `__pycache__` directories, so the design does not cause it. I moved it to Gaps.

The top three risks, and the test the document plans for each:

| Risk | Planned test | Finding |
|---|---|---|
| A target exits 0 on broken code | none, the plan checks the green path only | M2, L1, S1 |
| The builder relies on a `CLAUDE.md` rule that does not exist | none | M1 |
| Three copies of the test command drift apart | none | L3 |

## Not reviewed

- Quick mode skipped axes 5e to 5h (architecture, conventions, security, privacy), 5k (reversibility), 5l (dependencies), and the Occam pass.
- Axes 5c and 5d and the host's built-in review do not apply, because no code changed.
- The branch has no PR, no CI run, and no linked ticket to read.
- The code in `app/` is outside this branch. I saw one thing in passing. `app/billing.py:19` computes the tax with a float, and `CLAUDE.md:3` forbids floats in money paths. I found no wrong total for amounts from 1 to 100000 cents.
- I ran every experiment with GNU Make 4.4.1 and Python 3.15.3 on macOS. I did not try another make or another Python.
