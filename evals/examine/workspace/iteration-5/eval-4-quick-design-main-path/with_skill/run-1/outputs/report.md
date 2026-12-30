# Examine: refunds for support (`docs/design/refunds.md`)

The target is the document `docs/design/refunds.md`, on branch `design/refunds` at `3eace4e`. It is a design for a change that is not built.

The mode is quick, because the command asked for quick. A design that touches payments defaults to full, so this review is narrower than the default. I recommend a full pass on the revised design.

## Headline

Rework before you build. The lookup that the design relies on does not exist, and the design disagrees with itself on partial refunds.

## Approach fit

The proposal matches an obvious approach, a negated entry appended to `STORE.charges`. I sketched three approaches before I read the proposal. They were a separate refund list linked to the charge, a negative entry in the charge list, and a mark on the charge. The design picks the second. S1 says why the first may fit this code better.

## Issues

### High (should fix before you build)

#### H1: The design both offers and forbids partial refunds
- **Locator:** `doc: API`, against `doc: Limits` and `doc: Proposal`
- **What:** The API section accepts an optional `amount` and refunds part of a charge. The Limits section allows full refunds only. The function in the Proposal takes no amount.
- **Evidence:** `refunds.md:23-24` says "refunds 5.00 of charge 7. `amount` is optional." `refunds.md:28` says "Full refunds only. Partial refunds are out of scope for this design." `refunds.md:12` says "Add `billing.refund(charge_id)`". The design also does not say whether `amount` is before tax or after tax.
- **Verdict:** CONFIRMED. An independent verifier looked for a reading that makes the sections agree and found none.
- **Why High:** The builder must guess the contract of an endpoint that returns money. If the code ignores `amount`, a request for 5.00 refunds the whole total. If the code honors `amount`, the rule of one refund per charge means the rest can never be refunded.
- **Fix:** Pick one. For full refunds only, delete `amount` from the API section and reject a payload that carries it. For partial refunds, add `amount` to `billing.refund` and parse it with `util.parse_money`. Then cap it at the unrefunded total and replace the rule of one refund per charge.
- **Cites:** `CLAUDE.md` line 4 (reuse the helpers in `app/util.py`), for the partial option

#### H2: The lookup that "needs no new code" does not exist, and charges have no id
- **Locator:** `doc: Proposal`, against `app/db.py:8-18` and `app/billing.py:20`
- **What:** The design says `STORE.find_charge(charge_id)` exists already. `Store` has one method, `find_user_by_email`. A charge entry has no id, so `charge_id` matches nothing.
- **Evidence:** `refunds.md:15-16` says "The lookup needs no new code. `STORE.find_charge(charge_id)` already returns a charge by its id". `app/billing.py:20` builds `{"user_id": user["id"], "amount": amount, "total": total}`. In a copy of the base commit, `STORE.find_charge(7)` fails with `AttributeError: 'Store' object has no attribute 'find_charge'`. A `git grep find_charge` over all four branches finds only the design.
- **Verdict:** CONFIRMED. An independent verifier ran the same call on the base copy and got the same error.
- **Why High:** The design rests on this claim, and the claim is false. The real work is larger than the design states. It includes an id on every charge, a new lookup, and a decision for the charges that exist already.
- **Fix:** Add the missing work to the design. Give each charge an id in `billing.charge`. Add `Store.find_charge`. Plan a migration with a `down()` that gives an id to each existing charge. Say how a support agent learns a charge id (Q2).
- **Cites:** `docs/invariants.md §3 (Reversible migrations)`

### Medium (fix now or as a follow-up)

#### M1: The design gives no data to enforce one refund per charge
- **Locator:** `doc: Limits`, against `doc: Proposal`
- **What:** The Limits section states the rule. The Proposal describes the refund entry only as a negated total in `STORE.charges`. Nothing links the entry to its charge, marks the charge as refunded, or tells a refund entry from a charge.
- **Evidence:** `refunds.md:12-13` is the only description of the entry, and it names no fields. `refunds.md:29` says "A second refund of the same charge raises `BillingError`." The unmerged branch `feature/discounts` appends credit entries to the same list, with `"user_id": None` (`feature/discounts:app/api.py:48-49`).
- **Verdict:** PLAUSIBLE. The gap is confirmed from the text, and the failure depends on how the builder fills it. An independent verifier found no sentence that specifies a link, a marker, or an entry type.
- **Why Medium:** A builder can fill the gap in ways that fail. A check that scans for a negative total cannot tell which charge the total belongs to. If refund entries and credit entries get ids, `refund` can target one and append a positive entry.
- **Fix:** Define the refund entry in the design. Give it a `charge_id` and a kind. State that `refund` accepts only an entry of the charge kind that has no refund linked to it.

#### M2: The worked example is one cent off the code
- **Locator:** `doc: Proposal`, against `app/billing.py:19`
- **What:** The design says a charge of 12.34 has a total of 1296 cents. The code stores 1295. The exact product is 1295.7 cents, and the code truncates it.
- **Evidence:** In a copy of the base commit, `charge('12.34') -> {'user_id': 1, 'amount': 1234, 'total': 1295}`. `app/billing.py:19` is `total = int(amount * (1 + TAX_RATE_BP / 10_000))`.
- **Verdict:** CONFIRMED. An independent verifier ran the same charge and got 1295.
- **Why Medium:** A test copied from the example asserts -1296 and fails. A builder who trusts the example may recompute the total with rounding. That refund is one cent more than the charge.
- **Fix:** Change the example to 1295 and -1295. State that a refund copies the stored `total` and never recomputes the tax.
- **Cites:** `docs/invariants.md §2 (Integer cents)`, which requires explicit rounding decisions

#### M3: The test plan covers the happy path only
- **Locator:** `doc: Tests`
- **What:** The design plans one test, for a full refund that succeeds. The project requires failure-path tests for money paths, for lookup paths, and for every change to `app/billing.py`.
- **Evidence:** `refunds.md:33` says "`tests/test_billing.py` gains a happy-path test for a full refund." The table lists the top three production risks and the test the design plans for each.

  | Production risk | Test in the plan |
  |---|---|
  | The same charge is refunded twice | none |
  | The id is unknown, or it is not the id of a charge | none |
  | The refund amount is wrong, through `amount` or a total off by one cent | the happy-path test, for a full refund only |

- **Verdict:** CONFIRMED. An independent verifier compared the Tests section with both rules.
- **Why Medium:** The plan drifts from two written rules, and the top risks of a money path have no planned test. I rate it Medium and not High because no code exists and one paragraph fixes the plan.
- **Fix:** Plan tests for a second refund of one charge, an unknown charge id, and a refund of an entry that is not a charge. If `amount` stays, add tests for a malformed amount, a negative amount, and an amount over the total.
- **Cites:** `docs/testing.md` ("Money and lookup paths require failure-path tests (invalid input, not-found, limit exceeded)") and `CLAUDE.md` line 5

### Low (defer)

- **L1** [doc: Proposal] The design does not say what `billing.refund` raises for an unknown id. `billing.charge` turns `NotFound` into `BillingError` (`app/billing.py:16-17`), and unmerged `feature/discounts` makes the user lookup return `None` (`feature/discounts:app/db.py:18`).

## Questions

- **Q1** [doc: Problem] Does SUPPORT-402 ask for partial refunds? I could not read the ticket from this repo, and the answer settles H1.
- **Q2** [doc: API] How does a support agent learn a charge id? `support.lookup` returns only the id and the name of the user (`app/support.py:10`).
- **Q3** [doc: API] Who may call `api_refund`? No function in `app/api.py` checks the caller today, and quick mode did not review security.
- **Q4** [doc: Problem] What returns the money to the customer? The design appends an entry to a list, and nothing in this repo calls a payment provider.

## Suggestions

#### S1: Keep refunds in their own list, linked to the charge
- **Locator:** `doc: Proposal`
- **What:** Append each refund to a new `STORE.refunds` list with a `charge_id`. Leave `STORE.charges` for charges.
- **Why it would be better:** The check for one refund per charge becomes one lookup by `charge_id`. A refund entry cannot be refunded, because `refund` never reads that list. The shape also matches `app/util.py:9-10`, which says "adjustments are modeled explicitly". A new list is an additive change under `docs/invariants.md §3`.

#### S2: Compute the tax with integers, in a separate change
- **Locator:** `app/billing.py:19`
- **What:** The line computes the total through a float, and `docs/invariants.md §2` forbids floats in money paths. The line is older than this design.
- **Why it would be better:** A refund copies the stored total, so it inherits what this line stores. My probe found no wrong total yet. For every amount from 0 to 200000 cents, the float result equals the integer floor.

## What was done well

- [`refunds.md:12-13`] The refund negates the stored total. The customer gets back what the charge took, even after a change of the tax rate.
- [`refunds.md:12-13`] The refund appends an entry and leaves the charge unchanged. A record replaces the hand edits that the Problem section describes.
- [`refunds.md:28-29`] The Limits section states the scope and the error type before any code exists.
- [`refunds.md:18-19`] The example counts money in integer cents, as `docs/invariants.md §2` requires.

## Verified

- The problem is real in the base commit. A `git grep` for refund code at `0ec1535` finds only the word "credit" in `docs/invariants.md:16`.
- The approach gate passed. The proposal matches the second of my three sketches.
- The design is right that `find_user_by_email` raises `NotFound` (`app/db.py:14-18`).
- No commit landed after the design in the areas it names. `git log` on `app/billing.py`, `app/db.py`, `app/api.py`, and `tests/test_billing.py` shows only the initial commit.
- The base tests pass in a copy of the base commit. The run printed `Ran 3 tests` and `OK`.
- Axis 5a holds for full refunds. The Problem and the Proposal agree on that case. I could not compare the design with SUPPORT-402.
- Axis 5b fails at the first step. A support agent who wants to refund one charge has no charge id to send (H2, Q2).
- Five subagents each judged one High or Medium candidate without my reasoning. None refuted a candidate.
- A sixth subagent made the gap sweep. It added the credit entries of `feature/discounts` (M1), the lookup change in that branch (L1), and the migration rule (H2). I read the branch to check each addition.
- `feature/audit-log` does not collide with the design. It adds only `STORE.audit`.

## Not reviewed

- Axes 5c and 5d, and the host's built-in review. No code changed.
- Axes 5e to 5h, 5k, and 5l, and the Occam pass. Quick mode skips them.
- Security (5g) and reversibility (5k) matter most for this design. `api_refund` moves money out with no stated caller check, and charge ids need a migration.
- SUPPORT-402. The ticket is not reachable from this repo.
- The two unmerged branches, beyond their collisions with this design.
- Posting. The document is not in a pull request, so the report stays local.
