# Examine: Design for support refunds (`docs/design/refunds.md` at `d991199`)

Target: the design document `docs/design/refunds.md` on branch `design/refunds`. Nothing is
built yet, so the review checks the document against the code on `HEAD`.

Mode: quick, because you asked for it. The design changes payments and adds a migration, so
the default was full. The section Not reviewed lists what quick mode skipped.

## Headline

Approve with fixes: the approach is right, and the document needs five corrections before
you build from it.

## Approach fit

The design matches the obvious approach: an append-only refund record that points at one
charge. A reviewer who had not seen the design sketched the same approach first.

## Issues

### High (should fix before merge)

#### H1: A new charge can get the id of a migrated charge, and the refund then hits the wrong customer

- **Locator:** `flow: doc Proposal step 1 → doc migration 002 up() → Store.find_charge`
- **What:** The design names two sources of charge ids and no rule that relates them. New
  charges take an id from a counter "the way `users.create_user` does", and that counter
  starts at 1 (`app/users.py:7`). The migration "gives the existing charges an id" and does
  not say which ids.
- **Evidence:** I built the design as written in a scratch copy, with `up()` numbering
  existing charges from 1. An old charge of 500.00 for user 2 got id 1. The next charge,
  10.00 for user 3, also got id 1. The refund of the new charge returned
  `{'id': 2, 'refund_of': 1, 'user_id': 2, 'amount': -50000, 'total': -52500}`. A retry
  failed with `already refunded`. The five planned tests pass on the same build:
  `Ran 5 tests in 0.000s` and `OK`.
- **Verdict:** PLAUSIBLE. An independent verifier could not refute it. The collision needs
  `up()` to number from 1. That is the most direct reading, and the design does not force
  it.
- **Why High:** The refund goes to another customer for another amount, on the main path of
  the feature. The customer who asked can then get no refund for that charge.
- **Fix:** Add one rule to the Proposal. All charge ids come from one counter, and `up()`
  skips a charge that already has an id. Say what `find_charge` does with a charge that has
  no id. Add the test named in M4. Two neighbouring mistakes show why the rule needs both
  halves:

  | Variant of the build | Result in the scratch copy |
  |---|---|
  | `up()` uses the shared counter and does not skip | ids 1 and 2 became 3 and 4, and the refund kept `refund_of: 2` |
  | `find_charge` reads `c["id"]` on a charge with no id | `KeyError 'id'` escaped `except NotFound` |

  I checked these two variants myself, without a second verifier.

### Medium (fix now or as a follow-up)

#### M1: The Compatibility section describes code that does not exist

- **Locator:** `doc: Compatibility`
- **What:** The section says `support.lookup` reads `STORE.charges` and sums a user's
  charges. It does neither, and no other code reads `STORE.charges`. The section therefore
  decides nothing about what the console shows after a refund.
- **Evidence:** `app/support.py:10` returns `{"found": True, "id": u["id"], "name": u["name"]}`.
  The only uses of `STORE.charges` are the definition (`app/db.py:12`), the append
  (`app/billing.py:21`) and the clear in a test (`tests/test_billing.py:10`). In the scratch
  build, `lookup` listed a refunded charge exactly as before the refund.
- **Verdict:** CONFIRMED. The verifier checked all four local branches and found no reader.
- **Why Medium:** Nothing that exists today breaks. The cost falls on the support agent,
  who sees a refunded charge with no mark and learns about the refund from a `BillingError`.
- **Fix:** Replace the paragraph with the true statement that nothing reads `STORE.charges`
  today. Then decide what step 5 returns for a refunded charge. A `refunded` flag on each
  charge is enough.

#### M2: The Errors section cites a precedent that `charge` does not set, and leaves a malformed `charge_id` undefined

- **Locator:** `doc: Errors`
- **What:** The section says `charge` raises `BillingError` for a malformed amount. It
  raises `ValueError`. The design also gives `charge_id` no type and names no error for a
  malformed one.
- **Evidence:** On `HEAD`, `billing.charge("a@b.c", "abc")` printed
  `'abc' -> ValueError | is BillingError: False`. The call at `app/billing.py:18` has no
  `try`, and `app/util.py:14` raises `ValueError`. In the scratch build,
  `api_refund({"charge_id": "1"})` raised `BillingError unknown charge` for an existing
  charge 1. The values `True` and `1.0` both matched charge 1.
- **Verdict:** CONFIRMED for the claim about `charge`. PLAUSIBLE for the string id, which
  depends on how the builder writes `find_charge`.
- **Why Medium:** It is an edge path. `api_charge` already takes its amount as a string
  (`app/api.py:9`). A caller that sends the id the same way is told that an existing charge
  is unknown.
- **Fix:** Correct the sentence about `charge`. State that `charge_id` is an integer, and
  name the error `api_refund` raises for any other value. Add the invalid-input test from
  M4.
- **Cites:** `docs/testing.md` (failure-path tests for invalid input on money paths)

#### M3: The Proposal and the Rollback section give `down()` opposite jobs

- **Locator:** `doc: Proposal (migration paragraph) and Rollback`
- **What:** The Proposal says the migration "removes the ids in `down()`". The Rollback
  section says "`down()` leaves the charge ids in place, because existing refunds refer to
  them". Neither says what a rollback does with `STORE.refunds`.
- **Evidence:** In the scratch build I followed the Proposal. After one refund and
  `down()`, both charges had no id and the refund still held `'refund_of': 2`.
- **Verdict:** CONFIRMED. The verifier quoted both lines (`refunds.md:22-23` and `:43`).
- **Why Medium:** A rollback is an edge path. Removing the ids is a destructive step, and
  §3 allows one only after a release with dual-read.
- **Fix:** Keep the Rollback wording and delete "and removes the ids in `down()`" from the
  Proposal. Add one sentence that `down()` leaves ids and refunds in place, and why.
- **Cites:** `docs/invariants.md §3 (Reversible migrations)`

#### M4: The planned tests miss two required cases and two of the top three risks

- **Locator:** `doc: Tests`
- **What:** `docs/testing.md` requires failure-path tests for invalid input on money and
  lookup paths. The five planned tests have none for a malformed `charge_id` and none for
  the changed `support.lookup`. They also leave two of the three largest risks uncovered.
- **Evidence:** The table maps each risk to its planned test.

  | Risk | Planned test | Covered |
  |---|---|---|
  | A refund hits the wrong charge (H1) | "a refund of a charge made before the migration" creates no charge after `up()` | No |
  | One charge is refunded twice | "a second refund of one charge" | Yes |
  | A rollback leaves refunds with no charge (M3) | none | No |

- **Verdict:** CONFIRMED for the two cases that `docs/testing.md` requires. PLAUSIBLE for
  the two uncovered risks, where no project rule names the test.
- **Why Medium:** It is drift from a written testing rule. The two uncovered risks carry
  their own severity in H1 and M3.
- **Fix:** Add four tests to the section.
  - A malformed `charge_id` raises the error that M2 names.
  - `support.lookup` returns a user's charges with ids, and returns the not-found marker
    for an unknown email.
  - After `up()`, a new charge has an id that no migrated charge has, and each refund
    carries its own `user_id`.
  - After a refund and `down()`, the refund still points at a charge.
- **Cites:** `docs/testing.md` ("Money and lookup paths require failure-path tests"),
  `CLAUDE.md` ("Every change to app/billing.py requires failure-path tests")

### Low (defer)

- **L1** [doc: Proposal, migration paragraph] The unmerged branch `feature/discounts` already adds `migrations/002_drop_plan.py`. The branch that lands second needs another number.
- **L2** [doc: Proposal steps 1 and 3] The unmerged `feature/discounts` appends credit entries with no id and `user_id: None` to `STORE.charges` (`app/api.py:42-50` on that branch). If it merges, the design needs a rule for them.
- **L3** [doc: Tests] `tests/test_billing.py` has two tests today, not four. Five more make seven, not nine.

## Questions

- **Q1** [doc: Proposal step 4] Who may call `api_refund`? `api_charge` has no caller check
  either (`app/api.py:8-9`), and ids from a counter are easy to guess. Quick mode skipped
  the security axis.
- **Q2** [doc: Problem] Does an entry in `STORE.refunds` count as money returned? The design
  adds no reader of that list, and I could not read SUPPORT-402.

## Suggestions

#### S1: Replace the float tax line while you are in `billing.py`

- **Locator:** `app/billing.py:19`
- **What:** `total = int(amount * (1 + TAX_RATE_BP / 10_000))` uses a float on a money path.
  The line is on `main` and the design does not touch it.
- **Why it would be better:** `docs/invariants.md §2` forbids floats in money paths, and the
  planned test of the exact refunded total pins this line's result. It is not urgent. For
  every amount from 0 to 1,000,000 cents the float total equals the integer total.
- **Sketch:** `total = amount * (10_000 + TAX_RATE_BP) // 10_000`

## Gaps

- The Tests section does not say that the new tests clear `STORE.refunds` in `setUp`.
  `tests/test_billing.py:8-10` clears only users and charges.

## Known limitations

- The design allows full refunds only, and one refund per charge (`doc: Limits`). Both are
  acceptable for a first version because together they remove the over-refund risk. The
  document already records them.

## What was done well

- [doc: Proposal step 3] The refund copies the stored `amount` and `total` with the sign
  flipped. It computes no tax again, so a refund always equals the charge and adds no
  arithmetic to a money path (`docs/invariants.md §2`).
- [doc: Proposal step 3] The refund entry carries `user_id` and no email, as `CLAUDE.md`
  requires ("reference users by id").
- [doc: Proposal step 3] Refunds go to their own append-only list and never change a
  charge. That fits the rule in `app/util.py:9-10` that adjustments are modeled explicitly.
- [doc: Proposal step 2 and Errors] `find_charge` raises `NotFound` and `refund` turns it
  into `BillingError`. `charge` does the same for an unknown user (`app/billing.py:14-17`).
- [doc: Limits] The two limits are stated, and the Errors section and the test list both
  honour them.

## Verified

- The problem exists on `main`. No refund path exists, and `parse_money` rejects a negative
  amount (`app/util.py:13`), so a negative charge is no workaround.
- The claim in Proposal step 1 about `users.create_user` is true (`app/users.py:7` and `:13`).
- The claim that `charge` raises `BillingError` for an unknown user is true
  (`app/billing.py:14-17`), and `tests/test_billing.py:17-19` covers it.
- The happy path works in the scratch build. The refund of a 10.00 charge returned
  `{'id': 1, 'refund_of': 1, 'user_id': 1, 'amount': -1000, 'total': -1050}`, and a second
  refund raised `BillingError`.
- The Tests section promises five new tests and lists five.
- Nothing merged into `main` after the base of the design. `git log d991199..main` is empty.
- Five independent verifiers each judged one candidate from H1 and M1 to M4. They refuted
  none. A sixth reviewer swept for missed defects. Its findings are in the fix of H1, in L2
  and in Gaps.
- The repo is unchanged: branch `design/refunds`, `HEAD` `d991199`, clean status. I removed
  the scratch build.

## Not reviewed

- Quick mode skipped architecture (5e), conventions (5f), security (5g), privacy (5h),
  reversibility (5k), dependencies (5l) and the Occam pass. M3 comes from the check of the
  document against itself, not from a reversibility audit.
- Correctness (5c), completeness (5d) and the host's built-in review do not apply, because
  no code changed.
- SUPPORT-402 is not readable from this repo. The Problem section is the only source of
  intent.
- Two refunds of one charge at the same moment. The store is an in-process list, and I did
  not examine concurrency.
- The scratch build is my reading of the design. Another builder may write it differently,
  which is why H1 is PLAUSIBLE and not CONFIRMED.
