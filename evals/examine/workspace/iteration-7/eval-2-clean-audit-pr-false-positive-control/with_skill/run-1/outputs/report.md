# Examine: Record an audit event on user creation (`feature/audit-log` against `main`)

Target: commit `d7a83d7`, one commit on top of merge-base `fc92369`. The diff has 4 files and 31 added lines.
Round 1. Mode: **full**, chosen because the change touches a path that handles personal data.
The report stays local because of `--no-post`.

## Headline

Merge with fixes: the audit entry does not record when the user was created, and support asked for that (M1).
The fix is one line. Nothing in the change breaks existing callers.

## Approach fit

The change matches the obvious approach: an append-only list in the store, written from `create_user`.
I sketched three approaches from `main` before I read the diff:

- Return the existing `created_at` field from `support.lookup`.
- Append an event to a log in the store when a user is created.
- Build the list on demand from `STORE.users`, sorted by `created_at`.

The commit message asks for a trail, which favors the second one. Q1 asks whether the first one is enough.

## Foundations

The design holds, with one implementation fix (M1) and one open question (Q1).
My doubt that this log answers the support request started the pass.

- **Problem.** The commit message says support wants "who was created and when". The entry answers "who" only. M1 covers this.
- **In-memory storage.** This assumption holds. `app/db.py:1` describes the whole store as a stand-in for a database, and charges live there too.
- **A second record next to `created_at`.** This is not settled. `main` already stores the ID and the creation time of each user.
- **Level of the hole.** M1 is an implementation gap. A reader for the log can be added later without a change to this design, so I do not ask the author to step back.

## Issues

### Medium (fix now or as a follow-up)

#### M1: Audit entries have no timestamp
- **Locator:** `app/audit.py:6`
- **What:** `record` stores the event name and the caller's fields, and `create_user` passes only `user_id`. The trail cannot say when a user was created.
- **Evidence:** After one `create_user` call on the branch, the log holds `[{'event': 'user.created', 'user_id': 1}]`.
- **Verdict:** CONFIRMED. I tried to refute it through `created_at` on the user record. A join on `user_id` does give the time today, because no code deletes or edits users. The entry itself still has no time.
- **Why Medium:** The entry holds nothing that `STORE.users` does not already hold. If a user record is later deleted or edited, the trail cannot supply the time. Each new event type that uses `record` has the same gap.
- **Fix:** Set the time inside `record`, so that every event gets it: `entry = {"event": event, "at": time.time(), **fields}`. Add an assertion on `at` to `test_user_creation_is_audited`. I tried the one-line fix on a copy, and the 5 existing tests pass.

### Low (defer)
- **L1** [`tests/test_audit.py:20`] The privacy test rejects only a key named `email`. With `contact=email` added to the `record` call, all 5 tests still pass. Assert on the values instead: `assertNotIn("a@b.c", STORE.audit[0].values())`. That version fails on the same leak. The rule at risk is the raw-email rule in `CLAUDE.md`.
- **L2** [`scope: PR`] The commit message says "failure paths covered in tests/test_audit.py", but both tests create a valid user. Correct the message, or add a test that a failed creation leaves no entry. The code already behaves that way.

## Questions
- **Q1** [`app/support.py:10`] How will support read the trail? No code in `app/` reads `STORE.audit`, and `support.lookup` returns only `found`, `id` and `name`. If support needs only the creation time, returning `created_at` there may be enough.
- **Q2** [`app/users.py:20`] Should `create_user` accept an email that already exists? This predates the branch and does not block it. Two calls with one email create users 1 and 2, and a charge to that email goes to user 1. No project document states a uniqueness rule.

## Known limitations
- The log is lost when the process restarts. The rest of the store has the same limit, and the commit message says the log is in-memory.

## What was done well
- [`app/users.py:21`] The entry refers to the user by ID, as `CLAUDE.md` requires.
- [`app/users.py:20-21`] The event is recorded after the user is stored, so a failed creation leaves no false entry.
- [`tests/test_audit.py:8-10`] `setUp` clears both stores, so the audit tests do not depend on test order.

## Verified
- **Tests.** The branch passes 5 of 5 tests, and `main` passes 3 of 3. I ran both from exported copies on Python 3.15.3.
- **Existing callers.** `create_user` returns the same keys on `main` and on the branch. Its one application caller, `app/api.py:5`, needs no change.
- **Completeness.** `create_user` is the only place in `app/` that writes to `STORE.users`, so no creation path skips the log.
- **Failure path.** `create_user(None, "B")` raises `AttributeError` before anything is stored. It adds no user and no audit entry.
- **Top three production risks.**
  - A raw email reaches the log. The test covers this in part (L1).
  - `create_user` breaks for its callers. `tests/test_users.py` and `tests/test_billing.py` cover this.
  - The trail lacks a fact that support needs. No test covers the time (M1).
- **Project rules.** The diff does not touch money, email normalization, percentage adjustments or migrations (`docs/invariants.md` §1 to §4).
- **Test rules.** `docs/testing.md` requires failure-path tests for money and lookup paths only, so L2 breaks no project rule.
- **Security.** The change adds no endpoint, no parsing of outside input and no secret.
- **Reversibility.** The change only adds code and has no migration. A revert of the commit removes it completely.
- **Occam pass.** `app/audit.py` has one caller and could fold into `create_user`. I kept it, because it gives the timestamp and the raw-email rule one home. The change adds no other abstraction.
- **Gap sweep.** A second read of the diff found nothing beyond the items above.

## Not reviewed
- **Independent verification.** This run allowed no subagents. I checked M1 myself in a separate pass, so the verdict comes from a single context.
- **Host review.** `--no-host-reviewers` skipped it.
- **CI and manual testing.** The repository has no CI configuration, and the commit message describes no manual test.
- **The support request.** The commit message links no ticket, so I took the intent from the message alone.
- **Dependencies.** The change adds none.
- **Privacy policy.** The project has no document on retention or erasure. The only privacy rule I found is the raw-email rule in `CLAUDE.md`.
- **Repository side effect.** One `git merge-tree --write-tree` command left five unreferenced objects in `.git/objects`. The branch, `HEAD`, the index and the files are unchanged, and `git gc` will remove the objects in time.
