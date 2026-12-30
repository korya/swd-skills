# Examine: Design: refunds for support (docs/design/refunds.md)

- **Target:** the document `docs/design/refunds.md` at commit `8f63f9a`, branch `design/refunds`. Nothing is built yet.
- **Mode:** quick, because you asked for it. The default of the skill for payments work is full.

## Headline

Approve with fixes. Before you write code, settle where charge ids come from and what `down()` does, and correct three false statements about today's code.

## Approach fit

The proposal matches the obvious approach, which I sketched before I read it. Refunds go to their own append-only list, charges stay unchanged, and a migration adds charge ids. The one difference is a stated limit. Refunds are full only, so `refund` takes no amount.

## Issues

Two of the top three production risks have no planned test.

| Risk | Planned test (`doc: Tests`) | Covered |
|---|---|---|
| A refund lands on the wrong charge | none | No. See H1. |
| A charge is refunded twice, or for the wrong total | "a second refund of one charge", "the exact refunded total" | Yes in normal operation. Not across a rollback. See H2. |
| A rollback breaks the link between refunds and charges | none | No. See H2. |

The evidence below comes from a scratch build of the proposal, outside the repository. Where the document is silent, the scratch build takes the literal reading.

### High (fix before you build)

#### H1: New charge ids can repeat the ids that the migration gives to old charges

- **Locator:** `doc: Proposal`, steps 1 to 3 and the migration paragraph (`docs/design/refunds.md:12-23`)
- **What:** Step 1 takes charge ids from a counter "the way `users.create_user` does". That counter is `itertools.count(1)` at `app/users.py:7`. The migration also gives ids to old charges. The document does not say which ids, or how the counter starts above them. If both start at 1, two charges share an id and `refund` finds the older one.
- **Evidence:** Alice had one charge from before the migration. After `up()`, Bob was charged and support refunded the charge of Bob.

  ```
  bob's new charge -> {'id': 1, 'user_id': 2, 'amount': 2000, 'total': 2100}
  api_refund(bob's charge id): {'id': 1, 'refund_of': 1, 'user_id': 1, 'amount': -1000, 'total': -1050}
  api_refund(same id again): raises BillingError(already refunded)
  ```

  The refund entry belongs to Alice (`user_id` 1, 1050 cents). The charge of Bob can no longer be refunded.
- **Verdict:** PLAUSIBLE. An independent verifier reproduced the wrong refund with its own model. The collision needs a migration that numbers charges on its own. It does not happen if `up()` draws ids from the counter in `billing`, and the document leaves that choice open.
- **Why High:** The refund goes to the wrong customer and nothing raises an error. No planned test creates a charge after the migration.
- **Fix:** Name one id source in the document. For example, `up()` takes each id from the counter in `billing`, in list order. Add a test that charges a second user after `up()` and refunds that charge. Read H2 before you choose, because the two decisions interact.

#### H2: Two sections define `down()` in opposite ways, and neither gives a complete rollback

- **Locator:** `doc: Proposal` (`docs/design/refunds.md:22-23`) against `doc: Rollback` (`docs/design/refunds.md:43`)
- **What:** The Proposal says the migration "removes the ids in `down()`". The Rollback section says "`down()` leaves the charge ids in place, because existing refunds refer to them". You cannot build both. The document also does not say how the new code treats a charge that has no id.
- **Evidence:**

  | Reading | Result on the scratch build |
  |---|---|
  | Proposal: `down()` removes the ids | `find_charge(refund_of=1) after down: raises NotFound(1)`. The refund points at no charge. |
  | Proposal `down()`, then `up()` again with ids from the counter (the H1 fix) | `after down+up: charge id 2`, then `second refund of the same charge -> {'id': 2, 'refund_of': 2, 'user_id': 1, 'amount': -1000, 'total': -1050}` and `refunds total: -2100 for a charge of 1050`. |
  | Rollback: `down()` keeps the ids | Today's `charge` writes entries with no id (`app/billing.py:20`). With one such charge in the list, a `find_charge` that reads `c['id']` gives `api_refund(1) raises KeyError('id')`. |

- **Verdict:** CONFIRMED for the contradiction. An independent verifier found no reading that fits both sections. PLAUSIBLE for the double refund and the `KeyError`. Each needs a rollback, a roll forward, and one of the implementation choices in the table. The gap sweep reproduced the `KeyError` on its own.
- **Why High:** After a rollback, the same charge can be refunded twice, or `refund` can fail with `KeyError`. No planned test runs `down()`.
- **Fix:** Keep the rule of the Rollback section and delete the Proposal sentence. State that `up()` is safe to run again and numbers only charges that have no id. State that `find_charge` and `lookup` accept a charge with no id. Add one test that runs `up()`, a refund, `down()`, `up()`, and a second refund attempt.
- **Cites:** `docs/invariants.md §3 (Reversible migrations)`. The rule asks only that a `down()` ships, and `migrations/001_init.py:8-9` is already empty. A `down()` that keeps the ids meets the rule.

### Medium (fix now or as a follow-up)

#### M1: The new lookup path has no planned test

- **Locator:** `doc: Tests` (`docs/design/refunds.md:47-49`) against `doc: Proposal` step 5 (`docs/design/refunds.md:19-20`)
- **What:** All five planned tests are refund cases in `tests/test_billing.py`. Step 5 makes `support.lookup` read `STORE.charges` and return the charges of a user. No planned test covers that output, a user with no charges, or an unknown email. `api_refund` has no planned test either.
- **Evidence:** `docs/testing.md:4-5` says "Money and lookup paths require failure-path tests (invalid input, not-found, limit exceeded)". No `tests/test_support.py` exists today. On the scratch build, a payload with no id gives `api_refund(no charge_id key): raises KeyError('charge_id')`.
- **Verdict:** CONFIRMED for `support.lookup`. PLAUSIBLE for `api_refund`, because the rule may not reach a one-line wrapper. The verifier judged `Store.find_charge` covered by the planned "unknown charge id" test.
- **Why Medium:** The agent picks the charge to refund from this output. A filter error would show the charges of one customer under another, and the plan has no test that catches it.
- **Fix:** Add `tests/test_support.py` with three cases: a user with charges, a user with none, and an unknown email. Add one `api_refund` case for a missing `charge_id`.
- **Cites:** `docs/testing.md` lines 3 to 5. The two planned failure-path tests meet `CLAUDE.md:5`.

#### M2: Three statements about today's code are false

- **Locator:** `doc: Errors` (`docs/design/refunds.md:28-29`), `doc: Compatibility` (`docs/design/refunds.md:38-39`), `doc: Tests` (`docs/design/refunds.md:47`)
- **What:** The document describes code that `HEAD` does not have.

  | The document says | The code today | Consequence |
  |---|---|---|
  | `charge` "already raises `BillingError` for an unknown user and for a malformed amount" | A malformed amount raises `ValueError` from `util.parse_money` (`app/billing.py:18`, `app/util.py:14`). | The precedent is half true. `refund` takes no amount, so the proposal is unaffected. A caller that trusts the sentence misses `ValueError`. |
  | "Only `support.lookup` reads `STORE.charges` today. It sums a user's charges for the console." | `support.lookup` returns `found`, `id` and `name` (`app/support.py:10`). Nothing reads `STORE.charges`. | The conclusion still holds, because no reader exists. Step 5 adds the first reader. It does not extend one. |
  | "`tests/test_billing.py` has four tests today. This change adds five, which makes nine" | The file has two tests (`tests/test_billing.py:12`, `tests/test_billing.py:17`). The suite has three. | The file ends with seven tests. |

- **Evidence:** On a copy of `HEAD`, the probe printed `charge(amount='abc'): ValueError (BillingError? False)` and `lookup -> {'found': True, 'id': 1, 'name': 'A'}`. `git grep -c 'def test_'` printed `HEAD:tests/test_billing.py:2`.
- **Verdict:** CONFIRMED. A verifier checked the Compatibility row on all four local branches and found no reader of `STORE.charges` on any of them.
- **Why Medium:** None of the three breaks the proposal, but each misleads a builder who trusts it. Step 5 is more work than "also returns" suggests, and "nine tests" is a wrong target.
- **Fix:** Correct the three sentences. In Compatibility, say that nothing reads `STORE.charges` today and that step 5 adds the first reader.

### Low (defer)

- **L1** [`doc: Proposal` step 4] The document does not give the type of `charge_id`. On the scratch build, the string `'1'` does not match the integer id 1 and `api_refund` raises `BillingError(unknown charge)`.

## Questions

- **Q1** [`doc: Problem`] How did engineering edit the charge list under SUPPORT-402? If a charge that was refunded by hand is still in `STORE.charges`, the migration gives it an id and `refund` accepts it again. The gap sweep rated this PLAUSIBLE. I could not read the ticket.
- **Q2** [`doc: Limits`] Does SUPPORT-402 need partial refunds? The document rules them out.
- **Q3** [`doc: Proposal`] Which lands first, this change or the unmerged branch `feature/discounts`? That branch also adds a migration numbered 002. It makes `find_user_by_email` return `None` and no longer raise `NotFound`. It appends credits with `user_id: None` to `STORE.charges`.
- **Q4** [`doc: Proposal` step 3] Does a reader add refund amounts or subtract them? The entry stores negated values in a list that is already named refunds.

## Suggestions

#### S1: Normalize the email in `support.lookup` while you change it

- **Locator:** `app/support.py:7`
- **What:** `lookup` passes its argument to `find_user_by_email` unchanged. On a copy of `HEAD`, the probe printed `lookup('A@B.C') -> {'found': False}` for a user stored as `a@b.c`. This is the behaviour today. The proposal does not introduce it.
- **Why it would be better:** The refund flow starts at this lookup. An agent who types a capital letter finds neither the customer nor the charge. `docs/invariants.md §1` says that lookups assume the canonical form, and `util.normalize_email` exists.

#### S2: Return the refund state with each charge

- **Locator:** `doc: Proposal` step 5
- **What:** Step 5 returns the charges and their ids only. An agent cannot see that a charge already has a refund until `refund` raises `BillingError`.
- **Why it would be better:** The console can mark a refunded charge, and the agent avoids a failed request.

## Known limitations

- Refunds are full only, and each charge takes one refund. The document states both under Limits, and they keep amount parsing out of `refund`. Q2 asks whether the ticket accepts that.

## What was done well

- [`doc: Proposal` step 3] Refunds go to their own list and no charge changes: the charge history stays intact, which fits "adjustments are modeled explicitly" at `app/util.py:10`.
- [`doc: Proposal` step 3] The refund copies the stored `amount` and `total` of the charge: no tax is computed again, so the values stay integers as `docs/invariants.md §2` requires.
- [`doc: Proposal` step 3] The refund entry carries `user_id` and no email: that meets `CLAUDE.md:6`.
- [`doc: Errors`] An unknown id and a second refund both raise `BillingError`, and each has a planned test: that meets `CLAUDE.md:5`.
- [`doc: Proposal` step 2] `find_charge` raises `NotFound`: it follows `find_user_by_email` at `app/db.py:14-18`.

## Verified

- The problem is real. `git grep -n -i refund main` finds nothing, so the base has no refund path.
- The main case works on the scratch build. A charge made before the migration appears in `lookup` with an id. The refund returned `{'id': 1, 'refund_of': 1, 'user_id': 1, 'amount': -1000, 'total': -1050}`.
- Both planned error cases behave as the document says. The scratch build printed `raises BillingError(unknown charge)` and `raises BillingError(already refunded)`.
- Two statements about today's code are true. `users.create_user` takes ids from a counter (`app/users.py:7`, `app/users.py:13`). `charge` raises `BillingError` for an unknown user (`app/billing.py:16-17`).
- The planned "exact refunded total" test has a stable expected value. `app/billing.py:19` computes the total with a float, which `docs/invariants.md §2` forbids, and that line is older than the document. The float result equals integer arithmetic for every amount from 0 to 199999 cents.
- Nothing merged after the document. `main` is the parent of the commit that adds it.
- The existing suite passes on `HEAD`: `Ran 3 tests in 0.000s` and `OK`.
- Verification used four independent verifiers, one for each Medium or higher candidate, and one fresh gap sweep. No verifier refuted a candidate. The sweep added Q1 and the `KeyError` row of H2.

## Not reviewed

- Axes 5c and 5d and the built-in review of the host do not apply, because no code changed.
- Quick mode skipped these axes: 5e architecture, 5f conventions, 5g security, 5h privacy, 5j load-bearing assumptions, 5k reversibility, 5l dependencies, and the Occam pass.
- Axis 5j was not walked as an axis, although the skill says it carries the most for a document. I checked the six statements about today's code that the other steps touched, and I found no others. Three are false (M2).
- Axis 5g matters here. `api_refund` is a new way to send money out, and no function in `app/api.py` checks its caller today. Nobody reviewed who may call it.
- Axis 5k was not walked. H2 comes from the check of the document against itself, not from a full rollback review.
- SUPPORT-402 is not in the repository and I could not read it.
- The unmerged branches `feature/discounts` and `feature/audit-log` were read only for Q3.
