# Examine: Record an audit event on user creation (`feature/audit-log` against `main`)

## Headline

**Merge with fixes.** Audit entries have no time, so the log cannot say when a user was created, which is half of what support asked for.

Reviewed commit `d1a4ae4` against `main` at `974570b`. I ran full mode because the change makes a promise about personal data.

## Approach fit

The change matches one of my three sketches: a small audit helper that `create_user` calls after it stores the user. The other two were a list filled directly in `create_user`, and returning `created_at` from `support.lookup`.

The need is real on `main`. Each user record already has `created_at`, but nothing in `app/` returns it to support.

## Issues

### High (should fix before merge)

#### H1: Audit entries do not record when the event happened
- **Locator:** `app/audit.py:6`
- **What:** The description says support asked for "a trail of who was created and when". An entry holds only the event name and the user id.
- **Evidence:** I created one user on the branch and printed the log. It held `[{'event': 'user.created', 'user_id': 1}]`.
- **Verdict:** CONFIRMED. I tried to refute this through `created_at` on the user record. Today a developer can join on `user_id` to get the time, but the log alone cannot give it.
- **Why High:** Every entry misses the stated purpose of the change. The log depends on the user record staying in place and unchanged, which an audit trail should not need.
- **Fix:** Add `import time` to `app/audit.py` and build the entry as `{"event": event, "at": time.time(), **fields}`. Assert the time in `test_user_creation_is_audited`. I tried this fix on a copy, and all five existing tests still pass.

### Medium (fix now or as a follow-up)

#### M1: The description claims failure-path tests that do not exist
- **Locator:** `tests/test_audit.py:12-20`
- **What:** The commit message says "failure paths covered in tests/test_audit.py". Both tests in that file create a valid user and expect success.
- **Evidence:** I moved the `audit.record` call to the top of `create_user`, before the email is accepted. All five tests still passed. A failed `create_user(None, "x")` then left an audit entry and no user.
- **Verdict:** CONFIRMED. The branch code itself is correct, because it records the event only after it stores the user.
- **Why Medium:** Nothing is broken today. A later reordering could log users who were never created, and the commit message tells reviewers that a test would catch it.
- **Fix:** Add a test that `create_user(None, "x")` raises and leaves `STORE.audit` empty. That test passes on the branch and fails on my reordered copy. Otherwise, remove the claim from the commit message.
- **Cites:** No project rule is broken. `docs/testing.md` requires failure-path tests for money and lookup paths only.

### Low (defer)
- **L1** [`tests/test_audit.py:20`] The email test checks for a key named `email`, so it still passes if the address is stored under another key. `assertNotIn("a@b.c", repr(STORE.audit))` catches that case.

## Questions
- **Q1** [`flow: app/users.py:21 → STORE.audit → support`] How will support read the trail? Nothing in `app/` reads `STORE.audit`. If support only needs the creation time of a known user, returning `created_at` from `support.lookup` would be enough. If support needs a list of creations, the log needs a reader.

## Gaps
- "Append-only" is a comment, not a guarantee. `STORE.audit` is a plain list, and `record` returns the same dict that it stores. `STORE.charges` works the same way, and no current caller changes an entry.

## Known limitations
- The log is lost on restart. The description says it is in-memory, and every other store in this app behaves the same way.

## What was done well
- [`app/users.py:20-21`] The event is recorded after the user is stored, so a rejected input leaves no false entry.
- [`app/users.py:21`] The entry refers to the user by id only, as `CLAUDE.md` requires.
- [`app/audit.py:4-8`] The helper is eight lines with no new dependency, and it fits the existing `STORE` pattern.

## Verified
- **Tests:** The branch passes all 5 tests, and `main` passes its 3. I ran both on exported copies, because the repository has `feature/discounts` checked out.
- **"No raw email" holds.** The one `audit.record` call passes only `user_id`.
- **"No behavior change for existing callers" holds.** `api_create_user` is the only caller in `app/`, and it gets the same user record as before.
- **"No migration" holds.** The new list is created in `Store.__init__`. `STORE.discounts` on `main` has no migration either, and `docs/invariants.md` §3 does not require one for a new store.
- **Rollback is safe.** The change only adds code, and nothing else depends on the log.
- **Imports are safe.** `app/audit.py` imports only `app/db.py`, so there is no cycle.
- **Simplicity:** I found nothing worth removing. Folding the helper into `create_user` would save little, and I checked that against the email rule and the `STORE` pattern.
- **Fresh second pass:** It found no new defects. `main` already accepts the same email twice, and the log records both creations.

The top three risks and their tests:

| Risk | Test that would catch it |
|---|---|
| An entry lacks data that support needs | None for the time (H1) |
| An entry is logged for a user who was never created | None (M1) |
| A raw email reaches the log | Partial, only under the key `email` (L1) |

## Not reviewed
- **Independent verification:** This run allowed no subagents. I checked each finding myself in a separate pass, so nobody independent confirmed the verdicts.
- **Host reviewers:** Skipped, as `--no-host-reviewers` asks.
- **CI and pull request:** There was no GitHub access, so I saw no CI results and posted nothing.
- **Other branch:** `feature/discounts` also edits `app/users.py` and `app/db.py`. I did not check how the two branches merge.
- **Dependencies:** The change adds none.
