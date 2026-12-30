# Examine: Design for the make targets (branch `design/make-targets`)

The target is branch `design/make-targets` at `181c40f`, compared with `main` at `b1301ae`.
The branch adds one design document, so this is a document review. The mode is quick. The
document proposes a `Makefile` with two targets and changes no migration, auth, payment,
personal data, dependency, or infra.

## Headline

Approve with fixes, because two claims the design rests on are false and the test plan has
no failing case.

## Approach fit

The design matches the obvious approach, a thin `Makefile` that wraps the documented test
command. The problem it states does not exist on `main` (H1), so the document needs a new
reason. One reason holds, and the document does not claim it. The `compileall` step catches
syntax errors in two modules that no test imports.

## Issues

### High (should fix before merge)

#### H1: The stated problem does not exist on `main`

- **Locator:** `doc: Problem` (`docs/design/make-targets.md:7-8`)
- **What:** The document says a contributor must read the test files to find the test
  command. It says the README does not give the command. Both statements are false on
  `main`.
- **Evidence:** `README.md:5` reads "Run tests: `python3 -m unittest discover tests -v`".
  `docs/testing.md:6` reads "- Run: `python3 -m unittest discover tests -v`". Line 14 of the
  document wraps that same command.
- **Verdict:** CONFIRMED. An independent verifier read both files on `main` and quoted the
  same two lines.
- **Why High:** The Problem section is the only reason the document gives for the change,
  and it is false. The design also adds no pointer to the new targets (M1). So a contributor
  finds the test command the same way before and after the build.
- **Fix:** Rewrite the Problem section around a reason that holds. `make check` gives one
  short command for every local check. The `compileall` step covers `app/api.py` and
  `app/support.py`, which no test imports.

### Medium (fix now or as a follow-up)

#### M1: The `CLAUDE.md` rule that the design relies on does not exist

- **Locator:** `doc: Proposal` (`docs/design/make-targets.md:18-19`), `CLAUDE.md:1-6`
- **What:** The document says `CLAUDE.md` already asks agents to run `make test` before
  every commit. `CLAUDE.md` holds four rules, and none mentions `make`, tests, or commits.
  The document plans no edit to `CLAUDE.md`, `README.md`, or `docs/testing.md`.
- **Evidence:** A `git grep` for `make` over every commit of every branch matches only the
  design document. `git log --all -S'make test'` returns only `181c40f`. The repo has no
  active git hook and no `AGENTS.md`.
- **Verdict:** CONFIRMED. An independent verifier searched all refs, the history, the hooks,
  and the git config.
- **Why Medium:** After the build, nothing tells an agent or a contributor to run either
  target. `README.md:5` and `docs/testing.md:6` keep the raw command, so the repo holds
  three copies that can drift.
- **Fix:** Delete the sentence. Add the doc edits to the Proposal. Put the rule in
  `CLAUDE.md`, and put the chosen target in `README.md:5` and `docs/testing.md:6`.

#### M2: The test plan cannot detect a target that exits 0 on a failure

- **Locator:** `doc: Tests` (`docs/design/make-targets.md:27`)
- **What:** The plan runs both targets once on a passing tree and expects exit 0. It has no
  case where a target must fail. A target that hides a failure passes the plan.
- **Evidence:** The verifier built a `Makefile` that runs the exact commands of the
  Proposal. It pipes the test output to `tee` and joins the two `check` steps on one recipe
  line. Both targets exit 0 on a failing assertion and on a syntax error. A plain `Makefile`
  exits 2 in both cases. Line 27 passes both files.
- **Verdict:** CONFIRMED. The trigger is a slip in the implementation. A plain `Makefile`
  propagates failures, as runs E3 and E4 under Verified show.
- **Why Medium:** A check that cannot fail is the first of the three named risks, and the
  plan leaves it uncovered. The fix costs two extra runs.
- **Fix:** Add two failing cases to the Tests section. Add a failing assertion and expect
  both targets to exit non-zero. Add a syntax error to `app/support.py` and expect
  `make check` to exit non-zero.
- **Cites:** No project rule covers tooling. `docs/testing.md` requires failure-path tests
  only for money and lookup paths.

#### M3: `make check` does not reach `migrations/`

- **Locator:** `doc: Proposal` (`docs/design/make-targets.md:16`), `migrations/001_init.py`
- **What:** The `compileall` step runs on `app` and `tests` only. No test imports a
  migration. A syntax error in a migration passes `make check`.
- **Evidence:** I appended `def broken(:` to `migrations/001_init.py` in a scratch copy.
  `python3 -m py_compile migrations/001_init.py` exits 1, and `make check` exits 0. The
  unmerged branch `feature/discounts` adds `migrations/002_drop_plan.py`, which rewrites
  user records.
- **Verdict:** CONFIRMED. An independent verifier repeated the run and mapped which step
  reaches each file. The verifier rated the impact low today, because `001_init.py` is a
  stub.
- **Why Medium:** `docs/invariants.md §3` sets rules for migrations, and they are the only
  Python files that neither step reads. The gap grows when `feature/discounts` merges.
- **Fix:** Run `python3 -m compileall -q app tests migrations`.
- **Cites:** `docs/invariants.md §3 (Reversible migrations)`

### Low (defer)

- **L1** [`doc: Scope`, `docs/design/make-targets.md:23`] The suite has two test files with
  three test methods, not three test files.

## Questions

- **Q1** [`doc: Proposal`, lines 16 to 18] Which target does a contributor run before a
  commit? The title promises one command, line 18 names `make test`, and `make check` is
  the superset.
- **Q2** [`doc: Proposal`, line 18] Does the `make test` rule live in a `CLAUDE.md` outside
  this repo, such as a personal one? If it does, name that file in the document.

## Suggestions

#### S1: Add a `.gitignore` for `__pycache__/` in the same change

- **Locator:** `doc: Scope` (`docs/design/make-targets.md:23`)
- **What:** The repo has no `.gitignore`. After `make check`, `git status --porcelain` lists
  `app/__pycache__/` and `tests/__pycache__/` as untracked. The README command already
  leaves the same two directories.
- **Why it would be better:** A `git add -A` after the check would stage nine `.pyc` files.
  One ignore line removes that trap for every later commit on this branch.

#### S2: Make `check` depend on `test` instead of calling `make` again

- **Locator:** `doc: Proposal` (`docs/design/make-targets.md:16`)
- **What:** Line 16 says `make check` runs `make test` as a second command. A prerequisite
  gives the same order in one `make` process. Declare the targets `.PHONY`.
- **Why it would be better:** With a nested `make test` line, `make -n check` prints
  `make test` and hides the test command. With a prerequisite, it prints both commands.
  Without `.PHONY`, a file named `test` makes the target print
  `make: 'test' is up to date.` and run nothing.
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

- The document does not say that `compileall` checks syntax only. With
  `import no_such_module_xyz` appended to `app/support.py`, `make check` still exits 0.
- The design does not constrain the layout of `tests/`. A failing test in `tests/sub/`
  without an `__init__.py` does not run, and `make check` exits 0 with `Ran 3 tests`. With
  the `__init__.py`, it exits 2. No branch has such a directory today. The fresh-eyes sweep
  found this, and I reproduced it.
- The commit message has no body. The document carries the description, so the cost is
  low.

## What was done well

- [`docs/design/make-targets.md:14`] `make test` wraps the exact command from `README.md:5`
  and `docs/testing.md:6`. The design adds no new test behaviour.
- [`docs/design/make-targets.md:16`] The `compileall` step adds coverage. With a syntax
  error in `app/support.py`, `make test` exits 0 and `make check` exits 2.
- [`docs/design/make-targets.md:3`] The status line is accurate. The branch holds no
  `Makefile`, and `make test` prints `make: *** No rule to make target 'test'.  Stop.`
- [`docs/design/make-targets.md:12`] The design needs no new dependency. It uses `make` and
  the Python standard library.

## Verified

The approach gate passed. I sketched three approaches before I read the document. They were
no change, a thin `Makefile`, and a full lint and CI setup. The document matches the second.

The targets behave as the Proposal describes. I built the `Makefile` from lines 12 to 16 in
a scratch copy of `HEAD` and ran these cases.

| Run | Tree | `make test` exit | `make check` exit |
|---|---|---|---|
| E1, E2 | clean `HEAD`, 3 tests | 0 | 0 |
| E3 | syntax error in `app/support.py` | 0 | 2 |
| E4 | failing assertion in `tests/test_users.py` | 2 | 2 |
| E5 | syntax error in `migrations/001_init.py` | not run | 0 |

These claims of the document hold.

- Line 14 says `make test` runs the command the suite uses today. `README.md:5` and
  `docs/testing.md:6` give that command.
- Line 23 says nothing in `app/` changes. The runs change no tracked file. They leave only
  untracked `__pycache__/` directories (S1).

Nothing merged into `main` after the author wrote the document. The same `Makefile` passes
on exports of both unmerged branches.

| Branch | Adds | `make check` |
|---|---|---|
| `feature/audit-log` | `app/audit.py`, `tests/test_audit.py` | exit 0, 5 tests |
| `feature/discounts` | `app/discount_engine/`, `tests/test_discounts.py`, `migrations/002_drop_plan.py` | exit 0, 4 tests |

Test discovery finds the new test files, and `compileall` recurses into
`app/discount_engine/`.

The test plan covers none of the three named risks.

| Risk | Test in the document | Finding |
|---|---|---|
| A target exits 0 on a failure | none | M2 |
| A Python file that neither step reads | none | M3 |
| Nobody runs the targets, and the three copies of the command drift | none | M1 |

Line 27 does cover one smaller risk. A `Makefile` with a syntax error fails the single run
on the branch.

Verification refuted no candidate. Four independent verifiers confirmed H1, M1, M2, and M3.
A fifth agent made the gap sweep and found the `tests/` layout gap listed above.

## Not reviewed

- Quick mode skipped axes 5e to 5h, 5k, 5l, and the Occam pass.
- Axes 5c and 5d and the built-in review of the host do not apply, because no code
  changed.
- The `Makefile` does not exist yet. I reviewed its description and one plain reading of
  it.
- I did not review the two feature branches. One fact matters for M3.
  `migrations/002_drop_plan.py` on `feature/discounts` has no `down()`, which
  `docs/invariants.md §3` requires.
- The repo has no CI, so there are no CI results.
- I ran everything with GNU Make 4.4.1 and Python 3.15.3 on macOS. I did not check other
  `make` variants or Windows.
