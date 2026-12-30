# Examine: Record an audit event on user creation (`feature/audit-log` against `main`)

Target: commit `3dcb18e`, one commit on merge-base `f922503`, 4 files, 31 lines added, none removed.
Mode: full, because the change records events about people and rests on the project's email rule.
No earlier review exists. This report stays local (`--no-post`).

## Headline

Merge with fixes: the audit entry has no timestamp, and support asked for "who was created and when".

## Issues

### Medium (fix now or as a follow-up)

#### M1: The audit entry does not record when the user was created
- **Locator:** `app/audit.py:6`
- **Changed anchor:** `app/audit.py:6` and its only call, `app/users.py:21`
- **What:** `record` stores the event name and the fields the caller passes. `create_user`
  passes only `user_id`. The entry therefore answers "who" and not "when".
- **Evidence:** I created a user through `api.api_create_user` and printed `STORE.audit`. The
  output was `[{'event': 'user.created', 'user_id': 5}]`. The time exists only in
  `created_at` on the user row, which `main` already stores.
- **Verdict:** CONFIRMED. I tried to refute it through the user row. A reader can join
  `user_id` to `created_at` today, because no code deletes or edits a user. That limits the
  impact, but the trail alone still cannot answer the request.
- **Why Medium:** Without a time, the log holds nothing that the users table lacks. The
  answer to "when" also disappears with the user row if a delete path is ever added. No data
  is wrong today, so this is not High.
- **Fix:** Stamp the time in `record`, so every later event gets it too. For example:
  `entry = {"event": event, "at": time.time(), **fields}`. Assert the field in
  `test_user_creation_is_audited`.

### Low (defer)
- **L1** [`tests/test_audit.py:20`] The no-email test checks only for a key named `email`. It still passed when I stored the raw address under the key `who`, which breaks the last rule in `CLAUDE.md`. Assert that `"a@b.c"` is not among the entry's values.
- **L2** [`scope: PR`] The commit message says "failure paths covered in tests/test_audit.py", but both tests create a valid user. `docs/testing.md` does not require a failure test here, so correct the sentence.

## Questions
- **Q1** [`app/db.py:13`] How will support read the trail? Nothing in `app/` reads `STORE.audit`, and `support.lookup` returns neither the entry nor `created_at`. Is a reader planned as a follow-up?

## Gaps
- `audit.record` returns the stored dict, so a caller could edit an entry after the append. The only caller discards the return value.

## Known limitations
- The trail is lost on restart. The commit message says it is in-memory, and every other store in `app/db.py` behaves the same way.

## What was done well
- [`app/users.py:21`] The event is recorded inside `create_user`, not in `api_create_user`. That function is the only code that adds a user, so no creation path skips the log.
- [`app/users.py:21`] The entry carries the user id and no email or name, as `CLAUDE.md` requires.
- [`app/audit.py:5`] The docstring states the rule about ids and emails where the next caller will see it.

## Verified
- **Baseline.** `main` has no audit trail. It does store `id` and `created_at` on each user row, which is why M1 matters.
- **Approach.** Before I opened the diff, I sketched three approaches:
  - an append-only list in `Store`, written by `create_user`
  - a small audit module that `create_user` calls
  - a support view over the existing `created_at` field

  The change combines the first two.
- **Existing callers.** `create_user` returns the same dict as before. `api_create_user` is its only caller in `app/`.
- **Invalid input.** A payload with `email` set to `None`, and one with no email, each raised an error. Neither left a user row or an audit entry.
- **Partial failure.** The user row is written before the audit entry. The step between them is a list append in the same process, so I found no realistic way to lose the entry.
- **Imports.** `users` imports `audit`, and `audit` imports only `db`. There is no cycle.
- **Tests.** All 5 tests passed on an exported copy of the branch, on Python 3.15.3.
- **Top three risks.**

  | Risk | Test that covers it |
  |---|---|
  | A user is created with no audit entry | `test_user_creation_is_audited`, which failed when I disabled `record` |
  | A raw email reaches the trail | `test_audit_entries_carry_no_email`, only in part (L1) |
  | Existing callers of `create_user` break | `tests/test_users.py` and `tests/test_billing.py` |

- **Reversibility.** A revert removes one list and one call. No stored data or migration depends on them, so "no migration" is accurate.
- **Occam pass.** I considered folding `app/audit.py` into `create_user`. The module is 8 lines, and it gives the email rule and the M1 timestamp one home. I propose no simplification.
- **Gap sweep.** A second read of the diff found no new defect. The other test files do not clear `STORE.audit`, but only `test_audit.py` reads it, and it clears the list first.

## Not reviewed
- **Independent verification.** No subagent ran. I made the check of M1 myself in a separate pass, so verification was single-context.
- **Host review.** The host's built-in review was skipped (`--no-host-reviewers`).
- **CI and pull request.** There is no GitHub access in this run, so I checked no CI result.
- **Money rules and dependencies.** The diff touches no amount, percentage, or dependency.
- **The `feature/discounts` branch.** It is checked out in the repository but is not part of this review. It also edits `app/db.py` and `app/users.py`, and I did not test the two branches together.
