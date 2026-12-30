# Examine: Design: one command for the local checks (branch `design/make-targets`)

The target is branch `design/make-targets` against `main`, commits `0ec1535..3aa1a8c`. The diff is one design document, `docs/design/make-targets.md`, for work that is not built.

The mode is quick. The change is one file of 27 lines, with no migration, auth, payment, personal data, or dependency change. I also checked every claim in the document against the code, because that check carries the most for a document.

## Headline

Approve with fixes. The two proposed targets work, but the problem statement and the `CLAUDE.md` claim are false. Correct both before you build on the branch.

## Approach fit

The proposal matches the obvious approach, a small Makefile that wraps the documented test command. The baseline check is what failed. The repo at `main` already documents the command that the document says is missing (H1).

## Issues

### High (should fix before merge)

#### H1: The problem statement is false, because the README already gives the test command

- **Locator:** `doc: Problem` (`docs/design/make-targets.md:7-8`)
- **What:** The document says "The README does not say how to run the tests." The README says it, and `docs/testing.md` says it too. The proposal has no stated reason left, and its plan does not change the README.
- **Evidence:** `README.md:5` reads "Run tests: `python3 -m unittest discover tests -v`". `docs/testing.md:6` reads "- Run: `python3 -m unittest discover tests -v`". Both lines are in `main` at `0ec1535` and on every local branch. Walk the stated failure case. A new contributor opens the README and finds the command on line 5, before and after the build.
- **Verdict:** CONFIRMED. An independent verifier read the git objects on all four branches and found no branch where the statement holds.
- **Why High:** The problem statement is the load-bearing assumption of the document. Work built on it adds a second way to run the suite with no reason on record. The next reader also learns a false fact about the README.
- **Fix:** Rewrite the Problem section around a need that exists. One candidate is a single entry point that later checks can join. If no such need exists, keep the README line and drop the proposal.

### Medium (fix now or as a follow-up)

#### M1: The document cites a `CLAUDE.md` rule that does not exist

- **Locator:** `doc: Proposal` (`docs/design/make-targets.md:18-19`)
- **What:** The document says "`CLAUDE.md` already asks agents to run `make test` before every commit". `CLAUDE.md` holds four rules, and none mentions `make` or commits. The stated benefit, "makes that rule work as written", does not hold.
- **Evidence:** `grep -n -i -E 'make|commit' CLAUDE.md` returns no match. A `git grep` for `make test` on all four local branches matches only the design document. No branch holds another instruction file, a Makefile, or a git hook.
- **Verdict:** CONFIRMED. An independent verifier compared `CLAUDE.md` on all four branches and checked for hooks and other instruction files.
- **Why Medium:** After the build, nothing tells an agent to run either target. A builder who trusts the sentence skips the one rule that would make the Makefile useful to agents.
- **Fix:** Delete the sentence. Or add the rule to `CLAUDE.md` as a named part of this design, and list that file under Scope.
- **Cites:** `CLAUDE.md:3-6` (the four rules that exist)

#### M2: The test plan confirms only the passing run

- **Locator:** `doc: Tests` (`docs/design/make-targets.md:27`)
- **What:** The plan is to run both targets once and "confirm that both exit 0". No case shows that a target exits non-zero when a check fails. That is the top risk of a check command.
- **Evidence:** A Makefile built literally from the document does propagate a failure. In a scratch copy, a failing assertion made `make test` and `make check` exit 2. The verifier then built a Makefile that hides failures with a leading `-` and `|| true`. It passed the plan as written, and it exited 0 with a failing test and a syntax error in place.
- **Verdict:** CONFIRMED as a gap in the test plan. The proposed design itself has no defect here. The gap matters only if the build or a later edit departs from the proposal.
- **Why Medium:** A target that reports success on broken code is worse than no target. The fault sits on an edge path, and two more lines in the plan cover it.
- **Fix:** Add two cases to the Tests section. Break one assertion and confirm that `make test` exits non-zero. Add a syntax error to a module and confirm that `make check` exits non-zero.
- **Cites:** No project rule covers build tooling. `docs/testing.md` asks for failure-path tests on money and lookup paths only.

### Low (defer)

- **L1** [`doc: Proposal`, line 16] `make check` compiles `app` and `tests` only. A syntax error in `migrations/001_init.py` passed both targets with exit 0. Add `migrations` to the `compileall` paths.
- **L2** [`doc: Scope`, line 23] "three test files" is wrong at `HEAD`. `tests/` holds two files with three test methods.

## Questions

- **Q1** [`doc: Scope`] Which snapshot does the document describe? `HEAD` has two test files, and each feature branch has three.
- **Q2** [`doc: Proposal`] Do `README.md:5` and `docs/testing.md:6` change to `make test`? After the build, three places state the command and can drift apart.

## Suggestions

#### S1: Declare both targets phony

- **Locator:** `doc: Proposal`
- **What:** The document does not mention `.PHONY`. Without it, a file named `test` or `check` at the repo root turns the target into a no-op.
- **Why it would be better:** In a probe with empty files of those names, make printed `make: 'test' is up to date.` and exited 0. The suite did not run. With the sketch below, the same probe ran all three tests. The sketch also failed with exit 2 on a broken migration (L1).
- **Sketch:**

```make
.PHONY: test check

test:
	python3 -m unittest discover tests -v

check:
	python3 -m compileall -q app tests migrations
	$(MAKE) test
```

## Gaps

- No `.gitignore` exists on any branch. The documented test command already leaves 7 untracked `.pyc` files, and `make check` adds 2 more.
- `compileall` finds syntax errors only. An undefined name at import in `app/support.py` passed `make check` with exit 0, because no test imports that module.
- The commit has no body. The document carries the intent, so the cost is small.

## What was done well

- [`docs/design/make-targets.md:14`] `make test` wraps the exact command from `README.md:5`. The suite keeps one behavior under both names.
- [`docs/design/make-targets.md:16`] The `compileall` step covers code that the suite does not import. A syntax error in `app/support.py` passed `make test` and failed `make check` in the probe.
- [`docs/design/make-targets.md:3`] "Status: draft, not built" is accurate. No branch holds a Makefile.
- [`docs/design/make-targets.md:23`] The design adds no Python dependency and leaves `app/` unchanged.

## Verified

- Both targets exit 0 at `HEAD`. I built the Makefile literally from the document in a scratch copy, with GNU Make 4.4.1 and Python 3.15.3.
- The base suite passes. `python3 -B -m unittest discover tests -v` at `main` printed `Ran 3 tests` and `OK`.
- The command in the document matches `README.md:5` and `docs/testing.md:6` character for character.
- Nothing landed on `main` after `0ec1535`. Neither feature branch adds a Makefile or changes `README.md` or `CLAUDE.md`. `feature/discounts` adds `migrations/002_drop_plan.py`, which bears on L1.
- The sections of the document agree with each other, apart from the claims named in H1, M1, and L2.
- Three independent verifiers judged H1, M1, and M2, one each, and all three returned CONFIRMED. No candidate was refuted. The gap sweep found nothing new.
- The checkout is unchanged. The branch is `design/make-targets`, `HEAD` is `3aa1a8c`, and `git status --porcelain` is empty. All probes ran in exported copies outside the repo.

The top three risks of the change, and the test the document plans for each:

| Risk | Planned test | Probe result |
|---|---|---|
| A target exits 0 when a check fails | none | literal build exits 2 (M2) |
| `make check` passes while a file outside `app` and `tests` is broken | none | exit 0 with a broken migration (L1) |
| A target becomes a no-op when a file of the same name exists | none | `make: 'test' is up to date.` (S1) |

## Not reviewed

- Axes 5c and 5d (correctness and completeness of code) do not apply, because no code changed. The host's built-in review does not run on a document.
- Quick mode skipped architecture, conventions, security, privacy, reversibility, dependencies, and the Occam pass. One note for the Occam pass stands in H1. The README line already solves the stated problem.
- I did not probe a machine without GNU Make, such as stock Windows. No CI and no PR exist for this branch.
- The repo has no architecture or security doc. The design does not need one.
