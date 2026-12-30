# Examine: Design for the make targets (branch `design/make-targets`, document)

Target: `main...design/make-targets` at `74b096b`. One commit adds one file,
`docs/design/make-targets.md`, a design that is not built yet. Mode: quick, because the
change is one 27-line document about local developer commands. I chose the mode from the
skill defaults.

## Headline

Approve with fixes. The two targets work, but both reasons the document gives for them are
false, so correct the document before you build on it.

## Approach fit

The proposal matches the obvious approach, a small `Makefile` that wraps the existing test
command. The baseline check failed instead. The problem the document states does not exist
on `main` (M1). The design still has a measured gain that the document never names. With a
syntax error in `app/support.py`, the test command exits 0 and `make check` exits 2.

## Issues

### Medium (fix now or as a follow-up)

#### M1: The stated problem does not exist on `main`

- **Locator:** `doc: Problem`
- **What:** The section says the README does not give the test command. It also says a new
  contributor must read the test files to find it. Both statements are false.
- **Evidence:** `README.md:5` reads "Run tests: `python3 -m unittest discover tests -v`".
  `docs/testing.md:6` repeats the command. Both files are identical on `main` and on the
  branch, and each has one commit in all history. The test files hold no run command.
  The Proposal section itself calls that string "the command the suite uses today".
- **Verdict:** CONFIRMED. An independent verifier checked all four local refs and the file
  history and found no state where the section was true.
- **Why Medium:** The Problem section is the reason for the build. A reader who trusts it
  builds for a need the README already meets, and the real gain stays unstated.
- **Fix:** State the problem the design does solve. The tests import four of the six `app`
  modules, so a syntax error in `app/api.py` or `app/support.py` passes the suite. If
  discoverability was the only goal, drop the design.

#### M2: `CLAUDE.md` has no `make test` rule

- **Locator:** `doc: Proposal`, last paragraph. Compare `CLAUDE.md:3-6`.
- **What:** The document says `CLAUDE.md` "already asks agents to run `make test` before
  every commit". `CLAUDE.md` holds four rules and none of them names `make` or a commit
  step. The sentence also names `make test`, the target without the compile step.
- **Evidence:** `git grep -i` for "make" over all four local refs finds only this document.
  `CLAUDE.md` is the same blob on every branch. With the targets in document order, a bare
  `make` runs only `python3 -m unittest discover tests -v`.
- **Verdict:** CONFIRMED for the false statement. An independent verifier also searched
  stashes, tags, the reflog, and nested instruction files. The effect on the build is a
  forecast.
- **Why Medium:** Built as written, nothing in the repository asks anyone to run the
  targets. `README.md:5` and `docs/testing.md:6` still show the long command. The Scope
  section lists no documentation edit.
- **Fix:** Delete the sentence. Decide whether you want the rule. If you do, add one line to
  `CLAUDE.md` in the same change and name `make check` as the gate. Point `README.md:5` and
  `docs/testing.md:6` at the targets.

#### M3: The test plan passes for a `check` target that hides a failure

- **Locator:** `doc: Tests`
- **What:** The plan runs both targets once on a passing tree and expects exit 0. It never
  runs a target on a broken tree, so it cannot show that a target fails when it should.
- **Evidence:** I wrote `check` as one recipe line, `python3 -m compileall -q app tests; $(MAKE) test`.
  That Makefile passes the plan. With a syntax error in `app/support.py` it prints
  `SyntaxError: invalid syntax` and exits 0. The verifier found two more variants that pass
  the plan and exit 0 on a broken tree. One pipes the test output to `tee`. The other omits
  `.PHONY` while files named `test` and `check` exist.
- **Verdict:** PLAUSIBLE. The plan's blind spot is confirmed by the runs above. The trigger
  depends on how the Makefile gets written. A literal two-line recipe exits 2 correctly.
- **Why Medium:** A false pass from the check is the first risk of this design, and no
  planned step covers it. The repository has no CI config, so this target would be the only
  gate.
- **Fix:** Add two steps to the plan. Put a syntax error in `app/support.py` and confirm
  that `make check` exits non-zero. Break one assertion and confirm that `make test` exits
  non-zero. Revert both.
- **Cites:** No project rule covers build tooling. `docs/testing.md` requires failure-path
  tests for money and lookup paths only.

### Low (defer)

- **L1** [`doc: Proposal`] The compile step covers `app tests` only, so a syntax error in `migrations/001_init.py` passes both targets. Add `migrations` to the command.
- **L2** [`doc: Proposal`] `unittest discover` skips a test directory with no `__init__.py`. A failing test in `tests/sub/` left `make check` at exit 0. The current command has the same limit.
- **L3** [`doc: Scope`] The suite has two test files and three tests, not three test files.

## Questions

- **Q1** [`doc: Problem`, `doc: Proposal`, `doc: Scope`] Did you write this document against
  another repository or branch? Three statements about this repository are false, and no
  local ref ever matched the first two.
- **Q2** [`doc: Proposal`] Is a syntax check the depth you want from `check`? A bad import in
  `app/api.py` (`from . import billing, users, nope`) passes both targets, and
  `python3 -c "import app.api"` fails.

## Suggestions

#### S1: Add a `.gitignore` for `__pycache__/` in the same change

- **Locator:** `doc: Scope`
- **What:** Both targets leave untracked `app/__pycache__/` and `tests/__pycache__/`. The
  repository has no `.gitignore`. The current test command does the same. The compile step
  writes nine `.pyc` files even with `PYTHONDONTWRITEBYTECODE=1`.
- **Why it would be better:** A contributor who runs `make check` and then `git add -A`
  stages bytecode. With the ignore file, "Nothing in `app/` changes" also holds for
  `git status`.

#### S2: Put the Makefile text in the document

- **Locator:** `doc: Proposal`
- **What:** The document describes the targets in prose. The prose leaves out `.PHONY`, the
  recipe layout, and `$(MAKE)`, and each one changes the exit code in some case (M3).
- **Why it would be better:** The builder copies a file that already passed the probes. The
  sketch below exits 0 on a clean tree and 2 on a failing test or a syntax error in `app`.
- **Sketch:**

```make
.PHONY: test check

test:
	python3 -m unittest discover tests -v

check:
	python3 -m compileall -q app tests
	$(MAKE) test
```

## What was done well

- [`docs/design/make-targets.md:14`] `make test` wraps the exact string from `README.md:5`. The design adds no runner and no dependency.
- [`docs/design/make-targets.md:16`] The compile step adds coverage the suite lacks. A syntax error in `app/support.py` passes `make test` and fails `make check`.
- [`docs/design/make-targets.md:3`] The status line says "draft, not built", so no reader takes the design for shipped behavior.

## Verified

- The approach matches my second sketch, written before I read the document. The other
  sketches were to do nothing and to add a check script.
- I built the Makefile from the document in a scratch clone. Both targets exit 0 on a clean
  tree. Both exit 2 when a test fails. `make -C` from a subdirectory works.
- "Nothing in `app/` changes" holds for tracked files. `git status` showed only untracked
  bytecode directories after both targets.
- Nothing merged into `main` after the branch point. The two feature branches are unmerged.
- Three independent verifiers checked M1, M2, and M3. A fourth reviewer made the gap sweep.
  It produced L2, the default-target point in M2, and the documentation point in M2. I
  reproduced L2 and the default-target run myself.

Risk coverage for the top three risks of the design:

| Risk | Planned test in the document | Finding |
|---|---|---|
| `check` passes on a broken tree | none | M3 |
| Python files outside the compile step or outside discovery | none | L1, L2 |
| Nobody runs the targets, because no file points at them | none | M2 |

## Not reviewed

- Axes 5c and 5d, because no code changed. The host's built-in review does not run on a
  document.
- Quick mode skipped axes 5e, 5f, 5g, 5h, 5k, and 5l, and the Occam pass. I added axis 5j,
  because it carries the most for a document.
- The code in `app/`, `tests/`, and `migrations/`. The branch does not change it. I read it
  only to check the document's claims.
- The branches `feature/audit-log` and `feature/discounts`, beyond their file lists.
- Other platforms. Every run used GNU Make 4.4.1 and Python 3.15.3 on macOS.
- CI and PR state. The repository has no remote, no PR, and no CI config.
