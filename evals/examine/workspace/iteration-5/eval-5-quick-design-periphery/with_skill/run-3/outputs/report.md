# Examine: Refunds for support (docs/design/refunds.md)

Target: the design `docs/design/refunds.md` on branch `design/refunds` at `031c281`. The base is `main` at `b1301ae`. Nothing is built yet.

Mode: quick, because you asked for it. The design proposes a payments path and a migration, so the default was full. Not reviewed lists what quick skipped.

## Headline

Approve with fixes, after the design settles how charge ids stay unique and what `down()` does with them.

Both fixes are edits to the design, not to the approach. Three statements about today's code are also false (M1, M2, L1). None of them changes the approach.

## Approach fit

Matches the obvious approach: charge ids, a `refund` function, and a separate refunds list. I sketched that before I read the proposal.

## Issues

### High (should fix before merge)

#### H1: Charge ids come from two sources and nothing keeps them unique

- **Locator:** `flow: doc: Proposal step 1 → doc: Proposal, migration paragraph → doc: Proposal step 2`
- **What:** Step 1 takes new ids from a counter "the way `users.create_user` does". That counter starts at 1 in every process (`app/users.py:7`). The migration gives the existing charges an id in `up()` and names no scheme. The design never says that the two sets cannot overlap. It also never says what `find_charge` does with a charge that has no id yet.
- **Evidence:** I built the design literally on a copy of `HEAD` (`outputs/evidence/proto.py`). The backfill gave the existing charge of user 1 the id 1. The first new charge, for user 2, also got 1. The agent then refunded "charge 1" for user 2.

  ```
  ids in store: [(1, 1, 10500), (1, 2, 525)]
  refund of Bob's charge id 1 -> {'id': 1, 'refund_of': 1, 'user_id': 1, 'amount': -10000, 'total': -10500}
  refunded user is Bob: False
  ```

  The request was for a 5.25 charge. The entry returns 105.00 to another user. The one-refund rule then blocks every later refund of id 1.
- **Verdict:** PLAUSIBLE. An independent verifier reproduced the collision with its own script. The trigger needs a backfill that numbers from 1, and the design leaves that open.
- **Why High:** A refund lands on the wrong charge for the wrong amount, and no error shows it. This is top-three risk 1, and no planned test covers it.
- **Fix:** State one id rule in the design. One option is that `up()` numbers the existing charges 1 to N in list order, and `billing.charge` takes the highest stored id plus 1. Say that `find_charge` skips a charge with no id. Add a test that makes a charge after the backfill and asserts that all ids differ.

#### H2: The design says that `down()` removes the charge ids and also that it leaves them

- **Locator:** `flow: doc: Proposal, migration paragraph → doc: Rollback`
- **What:** The migration paragraph says that `002_charge_ids.py` "removes the ids in `down()`". The Rollback section says "`down()` leaves the charge ids in place, because existing refunds refer to them". You can build only one of the two.
- **Evidence:** I built the "removes" version (`outputs/evidence/proto_rollback.py`). After `down()`, the `refund_of` of the one refund matched no charge. The script then deleted one charge by hand, which is the practice the Problem section describes, and ran `up()` again.

  ```
  refund_of values with no matching charge: [2]
  after re-up: [(1, 2, 2100), (2, 3, 3150)]
  second refund of B's charge (now id 1): {'id': 2, 'refund_of': 1, 'user_id': 2, 'amount': -2000, 'total': -2100}
  refund of C's never-refunded charge (now id 2): BillingError already refunded
  ```
- **Verdict:** CONFIRMED for the contradiction. An independent verifier quoted `docs/design/refunds.md:22-23` against line 43. PLAUSIBLE for the second refund. It needs a change to the charge list while the ids are gone, and an `up()` that numbers by position.
- **Why High:** Built as "removes", a rollback cuts every refund from its charge. After the next `up()`, one charge can be refunded twice and another not at all. Rollback is part of top-three risk 2 and has no planned test.
- **Fix:** Keep the Rollback version. Delete "and removes the ids in `down()`" from the migration paragraph. Add one line that says why this `down()` satisfies §3. The reason is that code on `main` ignores the extra `id` key. Add a test that runs `up()`, a refund, `down()`, and `up()`, then asserts that a second refund still fails.
- **Cites:** `docs/invariants.md §3 (Reversible migrations)`

### Medium (fix now or as a follow-up)

#### M1: The Compatibility section describes a reader of `STORE.charges` that does not exist

- **Locator:** `doc: Compatibility` (a claim about `app/support.py:4-10`)
- **What:** The section says "Only `support.lookup` reads `STORE.charges` today. It sums a user's charges for the console." `support.lookup` returns `found`, `id`, and `name`. It reads no charge, and nothing else in the repo reads the list. The section answers a question that does not arise and skips the one that does. After a refund, step 5 still returns the charge with no refund state.
- **Evidence:** After two charges, `support.lookup("a@b.c")` returned `{'found': True, 'id': 1, 'name': 'A'}`. `grep -rn "charges" app tests migrations` finds one append (`app/billing.py:21`), one declaration, one test clear, and one docstring.
- **Verdict:** CONFIRMED. An independent verifier found `app/support.py` identical on all four local branches, with no read of the charge list on any of them.
- **Why Medium:** No existing reader breaks, so the section's conclusion holds by accident. The cost is in the new console. A second agent sees a refunded charge as untouched and learns otherwise only from a `BillingError`.
- **Fix:** Rewrite the section from the code. No reader of `STORE.charges` exists today. Extend step 5 so that each charge from `lookup` carries a `refunded` flag.

#### M2: The Errors section cites behaviour that `charge` does not have, and leaves a bad `charge_id` undefined

- **Locator:** `doc: Errors` (a claim about `app/billing.py:18`)
- **What:** The section says that `charge` "already raises `BillingError` for an unknown user and for a malformed amount". The first half is true (`app/billing.py:16-17`). The second half is false. `charge` calls `parse_money` with no `try`, and `parse_money` raises `ValueError` (`app/util.py:14`). The design then names two error cases for `refund`. It names none for a `charge_id` that is missing or has the wrong type.
- **Evidence:** `billing.charge("a@b.c", "abc")` raised `ValueError`. So did `"-5.00"`, `""`, and `"1.2.3"`. In my prototype, `refund("1")` raised `BillingError unknown charge` while charge 1 existed.
- **Verdict:** CONFIRMED for the false statement, by an independent verifier. PLAUSIBLE for the undefined input, because the result depends on how `find_charge` compares ids.
- **Why Medium:** The two stated error cases of `refund` stand without the precedent. The edge path does not. An id that arrives as a string gets "unknown charge" for a charge that exists.
- **Fix:** Correct the sentence about `charge`. Add one line that says what `api_refund` does with a missing or non-integer `charge_id`. Whether `charge` should wrap its own `ValueError` is a separate change.
- **Cites:** `docs/testing.md` (failure-path tests for "invalid input")

#### M3: The test plan has no test for the changed `support.lookup` and no invalid-input test for `refund`

- **Locator:** `doc: Tests`
- **What:** All five planned tests go in `tests/test_billing.py` and exercise `billing.refund`. Step 5 changes what `support.lookup` returns, and the plan has no test for it. No `tests/test_support.py` exists today. For `refund`, the plan covers the unknown id and the second refund, and no invalid input.
- **Evidence:** `docs/testing.md:3-5` says "`tests/` mirrors `app/`" and "Money and lookup paths require failure-path tests (invalid input, not-found, limit exceeded)".
- **Verdict:** CONFIRMED for `support.lookup`, by an independent verifier. The verifier found no rule that requires a test for `api_refund` or for the migration. I do not claim those here. H1 and H2 carry them as uncovered risks.
- **Why Medium:** The console is the only place where an agent finds a charge id. A wrong list there sends a refund to the wrong charge, and no planned test fails.
- **Fix:** Add `tests/test_support.py` with a user who has charges, a user who has none, and an unknown email. Add a `refund` test for the input that M2 defines.
- **Cites:** `docs/testing.md` (Testing conventions), `CLAUDE.md` ("Every change to app/billing.py requires failure-path tests")

### Low (defer)

- **L1** [doc: Tests] The section says the file "has four tests today" and that five more "makes nine". The file has two (`tests/test_billing.py:12,17`), so the plan reaches seven.
- **L2** [doc: Proposal, migration paragraph] Unmerged `feature/discounts` already adds `migrations/002_drop_plan.py`. Choose the number of `002_charge_ids.py` when you know which branch merges first.

## Questions

- **Q1** [doc: Compatibility, Errors, Tests] Which checkout did you write these three sections from? Each misstates today's code, and no local branch matches them. If another checkout exists, read the design against `main` once more.
- **Q2** [doc: Proposal step 3] Should a refund entry record which agent issued it, and when? The entry has no actor and no time. Unmerged `feature/audit-log` adds `audit.record`, which could carry both.
- **Q3** [doc: Proposal step 2] Should a credit be refundable? Unmerged `feature/discounts` appends credits to `STORE.charges` with `user_id: None` and no id (`api_apply_credit`). The design does not say what a refund does with one.

## Suggestions

#### S1: Make `api_refund` take the user as well as the charge id

- **Locator:** `doc: Proposal step 4`
- **What:** `api_refund` takes one sequential id and nothing else. An agent who types 41 for 14 refunds the charge of another customer, and no error shows it. The design has no way to reverse a refund, so the mistake stays.
- **Why it would be better:** A second key turns a typing mistake into a `BillingError`.
- **Sketch:** `api_refund({"charge_id": 14, "user_id": 3})`. `refund` raises `BillingError` when the charge belongs to another user.

#### S2: Store the refund amount as a positive number

- **Locator:** `doc: Proposal step 3`
- **What:** The entry holds "the negated amount and total of the charge". The list is already named `refunds`, so the sign and the list say the same thing.
- **Why it would be better:** A reader that computes charges minus refunds gets the wrong sign from a negative entry. `app/util.py:9-10` also says that money enters as a non-negative amount and that "adjustments are modeled explicitly".

## Gaps

- The Tests section does not say that `setUp` must clear `STORE.refunds` and reset the charge counter. `tests/test_billing.py:8-10` clears only users and charges, so the new tests can depend on their order.

## Known limitations

- Full refunds only, and one refund per charge (`doc: Limits`). The design declares partial refunds out of scope on purpose. That is acceptable for a first version. The entry already carries `refund_of` and `amount`, so a partial refund needs no new field later.

## What was done well

- [doc: Proposal step 3] Refunds go to their own list, not into `STORE.charges` as negative rows. Charges stay non-negative, which is the contract that `parse_money` documents (`app/util.py:9-10`).
- [doc: Proposal steps 1 and 2] The design reuses what exists. It follows the counter of `app/users.py:7` and raises `NotFound` from `app/db.py:4`.
- [doc: Errors, Limits, Tests] One refund per charge appears as a limit, as an error, and as a planned test. The three sections agree.
- [doc: Tests] The plan has two failure paths for `refund`, the unknown id and the second refund. They match "not-found, limit exceeded" in `docs/testing.md`.

## Verified

- The problem is real on the base. `git grep -n -i refund main -- .` finds nothing.
- The approach gate passed. The design matches my first sketch, so no finding is provisional.
- `users.create_user` takes ids from a counter (`app/users.py:7,13`). The claim in step 1 is true.
- `charge` raises `BillingError` for an unknown user (`app/billing.py:16-17`). That half of the Errors claim is true.
- The Problem case works for a charge made after deploy. In `outputs/evidence/proto.py`, a refund of a 10.00 charge returned `'amount': -1000, 'total': -1050`. A second refund and an unknown id each raised `BillingError`.
- The refund keeps integer cents (`docs/invariants.md §2`). It negates two stored integers and adds no arithmetic.
- The float in the tax line (`app/billing.py:19`) predates the design. It matched integer arithmetic for every amount from 0 to 2,000,000 cents, so I dropped it as a candidate.
- Nothing merged to `main` since the design's base. `git log b1301ae..main` is empty. L2 and Q3 cover the two unmerged branches.
- Independent subagents gave the verdicts for H1, H2, M1, M2, and M3. A sixth made the gap sweep. It returned four candidates, which went into H1, M1, Q3, S1, and Gaps. No candidate was refuted.

The top three production risks and their planned tests:

| Risk | Planned test | Covered |
|---|---|---|
| A refund lands on the wrong charge | none for id uniqueness | no (H1) |
| One charge is refunded twice | "a second refund of one charge" | yes in normal use, no after a rollback (H2) |
| The refund has the wrong amount | "the exact refunded total" | yes |

## Not reviewed

- Quick mode skipped architecture (5e), conventions (5f), security (5g), privacy (5h), reversibility (5k), dependencies (5l), and the Occam pass.
- Security matters most of those. Nothing in `app/api.py` authenticates a caller today, and `api_refund` would move money.
- H2 came from the check of the document against itself, not from a full reversibility pass.
- Correctness (5c), completeness (5d), and the host's built-in review did not run, because no code changed.
- I could not read SUPPORT-402. I checked alignment against the Problem section only.
- The repo has no remote and no CI, so I checked no CI result.
- Run `/examine full` on the built branch before it merges.
