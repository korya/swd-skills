# Examine: one command for the local checks (branch `design/make-targets`)

- **Target:** branch `design/make-targets` at `13a0f8d`, compared with `main` at `0ec1535`.
- **Kind:** document. The branch adds one file, `docs/design/make-targets.md`, a design that is not built.
- **Mode:** quick. The design proposes a two-target `Makefile` for local use and touches no risk area.
- **Posting:** none. The review matched automatically, and the branch has no pull request.

## Headline

Rework the document before you build on it, because both reasons it gives for the change are false.

## Approach fit

The proposal matches the obvious approach, a thin `Makefile` around the documented test
command. The baseline check failed. The problem that the document states does not exist at
the base commit (H1). The mechanics of the proposal work in a prototype, so the rework is
to the reasons, not to the two targets.

## Issues

### High (should fix before merge)

#### H1: The stated problem does not exist, because the README already gives the test command

- **Locator:** `doc: Problem` (`docs/design/make-targets.md:7-8`)
- **What:** The document says "The README does not say how to run the tests." The README
  gives the command, and `docs/testing.md` repeats it. A new contributor does not need to
  read the test files. The test files hold no run command in any case.
- **Evidence:** `README.md:5` reads ``Run tests: `python3 -m unittest discover tests -v` ``.
  `docs/testing.md:6` reads ``Run: `python3 -m unittest discover tests -v` ``. Both lines
  are the same on `main` and on this branch. The proposal also edits no README, so it
  would not close the problem that it states.
- **Verdict:** CONFIRMED. An independent verifier read the files on all four branches and
  found the same two lines.
- **Why High:** The Problem section is the only need the document names, and the repo
  already meets it. A build on this document adds a second way to run the tests for no
  stated benefit.
- **Fix:** Decide whether you still want the `Makefile`. If you do, replace the Problem
  section with a reason that holds. The probes show one candidate. `make check` fails on
  a syntax error in `app/api.py` or `app/support.py`, and the documented test command
  passes. If you do not, drop the document.

### Medium (fix now or as a follow-up)

#### M1: `CLAUDE.md` has no rule about `make test`

- **Locator:** `doc: Proposal` (`docs/design/make-targets.md:18-19`)
- **What:** The document says "`CLAUDE.md` already asks agents to run `make test` before
  every commit". `CLAUDE.md` holds four rules. None mentions `make`, a commit, or a test
  run.
- **Evidence:** `CLAUDE.md:3-6` covers integer cents, the helpers in `app/util.py`,
  failure-path tests for `app/billing.py`, and raw emails. A search for `make` on all four
  branches finds one line, `docs/design/make-targets.md:12`.
- **Verdict:** CONFIRMED. An independent verifier searched every branch and found no
  nested instruction file. It reported one commit in the history of `CLAUDE.md`,
  `0ec1535`.
- **Why Medium:** A reader who trusts the sentence believes that agents test before every
  commit. No rule asks them to. Work that relies on that gate relies on nothing.
- **Fix:** Delete the sentence. If you want the rule, make the proposal add it to
  `CLAUDE.md`, and name the target that it requires (see Q1).

#### M2: The test plan cannot tell a working target from one that always passes

- **Locator:** `doc: Tests` (`docs/design/make-targets.md:27`)
- **What:** The plan runs both targets once on a passing tree and expects exit 0. A target
  that never runs the suite also exits 0. The document plans no failing case.
- **Evidence:** With the commands as the document words them, a failing test gave
  `make test` exit 2 in my prototype. That is correct. With a directory named `test` at
  the root and no `.PHONY` line, `make test` printed `make: 'test' is up to date.` and
  exited 0. The verifier also got exit 0 from a recipe that pipes to `tee` and from a
  recipe with a `-` prefix, each with a failing test present.
- **Verdict:** PLAUSIBLE. The verifier confirmed that the plan has no failing case. The
  trigger depends on how someone writes the recipes. The verifier rated the problem minor,
  because a faithful build of the document is correct.
- **Why Medium:** A check target has one job, to fail when a check fails. The plan leaves
  that job untested. I kept Medium because the document declares no `.PHONY` line. One
  stray file or directory named `test` is then enough.
- **Fix:** Add two steps to the plan. Break a test and confirm that `make test` exits
  non-zero. Add a syntax error under `app/` and confirm that `make check` exits non-zero.
  Declare `.PHONY: test check` in the proposal.
- **Cites:** no project rule. `docs/testing.md` requires failure-path tests for money and
  lookup paths only.

### Low (defer)

- **L1** [`doc: Proposal`, line 16] `make check` compiles `app tests` and skips `migrations/`. A syntax error in `migrations/001_init.py` left `make check` at exit 0 in my probe. Add `migrations` to the command.
- **L2** [`doc: Scope`, line 23] The document says "three test files today". `tests/` holds two files with three test methods. Each of the two feature branches adds a third file.
- **L3** [`doc: Scope`, line 23] The scope lists no document to edit. `README.md:5` and `docs/testing.md:6` keep the raw command, so the `Makefile` becomes its third copy.

## Questions

- **Q1** [`doc: title` and `doc: Proposal`] The title promises one command, and the proposal defines two. Which target does a contributor run before a commit? In my probe, `make test` passed with a syntax error in `app/api.py`, and `make check` failed.

## Suggestions

#### S1: Ignore the bytecode directories

- **Locator:** `doc: Proposal`
- **What:** The repo has no `.gitignore`. A run of `make check` in a fresh clone left
  `app/__pycache__/` and `tests/__pycache__/` untracked. The raw test command leaves the
  same two directories today, so the proposal does not cause this.
- **Why it would be better:** A contributor who stages everything after a check run would
  not stage bytecode.
- **Sketch:** add a `.gitignore` with the line `__pycache__/` in the same change.

## Gaps

- The document does not say what the `compileall` step is for. The probes show that it
  catches syntax errors in modules that no test imports.

## What was done well

- [`docs/design/make-targets.md:3`] The status line "draft, not built" is accurate. No
  branch holds a `Makefile`.
- [`docs/design/make-targets.md:14`] `make test` reuses the documented command word for
  word, so the test run itself does not change.
- [`docs/design/make-targets.md:16`] `make check` adds real coverage. No test imports
  `app/api.py` or `app/support.py`, and the compile step caught a syntax error in each.
- [`docs/design/make-targets.md:23`] The scope is narrow. "Nothing in `app/` changes"
  agrees with the proposal.

## Verified

- **Prototype.** I built the two targets as worded, in a scratch copy of `HEAD`. `make
  test` and `make check` both exited 0. Both exited 2 with a failing test present.
- **Approach gate.** I sketched three approaches before I read the document. They were to
  do nothing, to add a thin `Makefile`, and to add a script or a hook. The document matches
  the second.
- **Alignment.** The commit subject says "Propose make targets for the local checks", and
  the document does that. The commit has no body. The document is the description, so that
  is not a finding.
- **The claim about the command.** Line 14 calls the command "the command the suite uses
  today". `README.md:5` and `docs/testing.md:6` confirm it.
- **Merged since.** Nothing landed on `main` after the merge-base. Neither feature branch
  touches `README.md`, `CLAUDE.md`, or a `Makefile`.
- **The discounts branch.** On the `feature/discounts` tree, the prototype ran 4 tests and
  `make check` exited 0. A syntax error in `app/discount_engine/percent.py` gave exit 2,
  so the compile step reaches the new subpackage.
- **Risk coverage.** The plan covers none of the top three risks. The first is a target
  that passes when a check fails (M2). The second is a broken file outside the compiled
  directories (L1). The third is three copies of the command that drift apart (L3).
- **Verification.** One subagent per candidate judged H1, M1, and M2 without my reasoning.
  I made the gap sweep myself, in one context. It found nothing beyond Q1 and S1.
- **Checkout.** The primary checkout is unchanged. The branch is `design/make-targets`,
  `HEAD` is `13a0f8d`, and `git status --porcelain` is empty. Nothing was pushed or posted.

## Not reviewed

- Axes 5e to 5h, 5k, and 5l, and the Occam pass. Quick mode skips them.
- Axes 5c and 5d, and the built-in review of the host. No code changed.
- CI results. The repo has no CI configuration.
- Other tool versions. The probes ran on GNU Make 4.4.1 and Python 3.15.3 on macOS only.
- The content of `feature/audit-log` and `feature/discounts`, beyond their file lists.
