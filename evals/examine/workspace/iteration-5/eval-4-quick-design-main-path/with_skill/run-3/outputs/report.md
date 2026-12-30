# Examine: Design: refunds for support (docs/design/refunds.md)

Target: the design document `docs/design/refunds.md` at `deca95d` on `design/refunds`. Nothing is built yet.

Mode: quick, because you asked for it. The skill's default for a payments design is full. Not reviewed lists what quick skipped.

## Headline

Approve with fixes, and put the fixes for H1, H2 and M1 into the document before you write any code.

## Approach fit

Matches the obvious approach: append a compensating negative entry that points at the original charge. I read the document before I wrote my sketches, so this match is weaker evidence than usual.

## Issues

### High (fix before you build)

#### H1: The design has no way to name a charge, and it says the lookup already exists

- **Locator:** `flow: doc: Proposal (lines 15-16) → app/db.py:8-18 → app/billing.py:20 → app/support.py:10`
- **What:** The document says `STORE.find_charge(charge_id)` already exists and the lookup needs no new code. No such method exists, and a charge entry has no id. A support agent also has no way to learn a charge id.
- **Evidence:** `Store` has one method, `find_user_by_email` (`app/db.py:14`). A charge entry is `{"user_id": user["id"], "amount": amount, "total": total}` (`app/billing.py:20`). `support.lookup` returned `{'found': True, 'id': 1, 'name': 'A'}`, with no charges. `git grep find_charge` finds only the document, on every branch. A call to `STORE.find_charge(7)` on `HEAD` printed `AttributeError: 'Store' object has no attribute 'find_charge'`.
- **Verdict:** CONFIRMED. An independent verifier ran the same call and got the same error. The fresh-eyes sweep separately confirmed that support cannot learn a charge id.
- **Why High:** The design rests on this claim, and the claim is false. The real work is larger than the document says. It needs an id on each charge, the lookup, and a way for support to find the charge. Without that last part, support still asks engineering, and SUPPORT-402 stays open.
- **Fix:** Add four decisions to the Proposal.
  1. How a charge gets its id.
  2. `Store.find_charge`, which raises `NotFound` for an unknown id.
  3. How support gets the id, for example a list of a user's charges in `app/support.py`.
  4. What happens to charges stored before ids exist. If that needs a migration, it must be additive and ship a `down()`.
- **Cites:** `docs/invariants.md §3 (Reversible migrations)` for item 4. No project rule covers the false claim itself.

#### H2: The test plan covers no failure path of a money path

- **Locator:** `doc: Tests (line 33)`
- **What:** The whole test plan is one happy-path test for a full refund. The project rules require failure-path tests for this change. The document defines two failure paths itself and plans a test for neither.
- **Evidence:** `docs/testing.md:4-5` says "Money and lookup paths require failure-path tests (invalid input, not-found, limit exceeded)". `CLAUDE.md:5` says "Every change to app/billing.py requires failure-path tests". The existing code follows the rule (`tests/test_billing.py:17`). The top three risks of this change and their planned tests are below.

  | Risk | Planned test |
  |---|---|
  | A second refund of one charge succeeds (line 29) | none |
  | A refund of an unknown id, or of a refund entry (line 16, M3) | none |
  | The refund differs from the amount charged (M1, M2) | happy path only, built on a wrong figure |

- **Verdict:** CONFIRMED. An independent verifier found both rules, confirmed that they apply to `billing.refund`, and found no other planned test.
- **Why High:** Two of the top three risks have no planned test. A double refund is the path where this feature returns money twice.
- **Fix:** Add four tests to the Tests section.
  1. A second refund of one charge raises `BillingError`.
  2. An unknown id raises the error that L1 settles.
  3. A refund of a refund entry is rejected.
  4. The happy path asserts the negated stored `total`.
- **Cites:** `docs/testing.md (Testing conventions, second item)`, `CLAUDE.md:5`

### Medium (fix now or as a follow-up)

#### M1: The API section offers partial refunds and the Limits section forbids them

- **Locator:** `doc: API (lines 23-24)` against `doc: Limits (line 28)`
- **What:** The API example refunds 5.00 of a charge through an optional `amount`. Limits says full refunds only. The builder cannot satisfy both sections.
- **Evidence:** Line 23 says "refunds 5.00 of charge 7". Line 28 says "Full refunds only. Partial refunds are out of scope for this design." Line 12 defines `billing.refund(charge_id)` with no amount, so `api_refund` has nowhere to pass `amount`.
- **Verdict:** CONFIRMED. An independent verifier found no line in the document or the project docs that says which section wins.
- **Why Medium:** Lines 12, 18 and 33 lean to full refunds, so a careful builder probably guesses right. If `amount` is built, the document gives no cap. `parse_money` rejects only malformed or negative input, so an amount above the total passes. Line 29 then blocks a second refund for the remainder.
- **Fix:** Delete `amount` from the API section, and say that `api_refund` rejects a payload that carries it. If SUPPORT-402 needs partial refunds, write that as a separate design with a cap and a remaining balance.

#### M2: The worked example states a total that the code does not produce

- **Locator:** `doc: Proposal (lines 18-19)` against `app/billing.py:19`
- **What:** The document says a charge of 12.34 has a total of 1296 cents. The code stores 1295. A test written from the example fails, or it pushes the builder to recompute the total.
- **Evidence:** `billing.charge("a@b.c", "12.34")` returned `{'user_id': 1, 'amount': 1234, 'total': 1295}` on `HEAD`. `app/billing.py:19` is `total = int(amount * (1 + TAX_RATE_BP / 10_000))`, and `int()` truncates 1295.7.

  | Rule | Total for 12.34 |
  |---|---|
  | The code today (truncate) | 1295 |
  | The document (round half up) | 1296 |

- **Verdict:** CONFIRMED. An independent verifier ran the charge and got 1295. It found the code one cent below round-half-up for half of all amounts from 0 to 99,999 cents.
- **Why Medium:** If `refund` negates the stored total, as lines 12-13 say, the code is right and only the example is wrong. If the builder recomputes with rounding to match the example, half of all refunds return one cent more than the charge.
- **Fix:** Change the example to 1295 and -1295. State that `refund` copies the stored `total` and never recomputes tax. Q2 asks which figure you intend.

#### M3: The refund entry has no defined fields, so the one-refund limit has nothing to check

- **Locator:** `doc: Proposal (lines 12-13)` against `doc: Limits (line 29)`
- **What:** The document gives the refund entry one field, the negated total. Nothing links the entry to its charge, and nothing marks it as a refund. The entry sits in the same list that the lookup searches.
- **Evidence:** Lines 12-13 say "appends a refund entry with the negated total to `STORE.charges`". Line 29 names no mechanism for its rule. If every entry gets an id, `refund` of a refund entry negates a negative total and appends a positive entry.
- **Verdict:** PLAUSIBLE. An independent verifier could not refute either part. The outcome depends on the id scheme, which the document leaves open (H1).
- **Why Medium:** A refund of a refund would add a charge that the customer never made. Nothing reads `STORE.charges` today, so the damage is a wrong ledger row and no money moves. `app/util.py:9-10` says "adjustments are modeled explicitly".
- **Fix:** Define the entry, for example `{"id", "user_id", "kind": "refund", "refund_of": <charge id>, "total": -<stored total>}`. Make `refund` reject an entry that is not a charge. Make it reject a charge that already has an entry with `refund_of` equal to its id.

### Low (defer)

- **L1** [`doc: Proposal (line 16)`] The document does not say whether `refund` converts `NotFound` to `BillingError` for an unknown id, as `charge` does at `app/billing.py:14-17`.

## Questions

- **Q1** [`doc: Problem`] Does SUPPORT-402 ask for partial refunds? I could not read the ticket. The answer settles M1.
- **Q2** [`app/billing.py:19`] Is truncated tax the intended rule, or is 1296 the intended total? The answer decides whether M2 is a document fix or a billing fix.
- **Q3** [`doc: API`] Who may call `api_refund`, and does the design record who refunded which charge? The existing API does not check its caller (`app/api.py:4-9`). Quick mode did not review security.
- **Q4** [`feature/discounts:app/api.py:42-50`] Will `feature/discounts` merge before you build this? That branch appends negative credit entries with `user_id: None` to `STORE.charges`. It also makes `find_user_by_email` return `None`. Both change what `refund` must handle.

## Suggestions

#### S1: Compute the tax in integer arithmetic, in a separate change

- **Locator:** `app/billing.py:19`
- **What:** The line that computes the total uses a float. `docs/invariants.md §2` forbids floats in money paths. The line predates this design.
- **Why it would be better:** The refund copies this total. An explicit integer rule also answers Q2 in the code.
- **Sketch:** `total = amount * (10_000 + TAX_RATE_BP) // 10_000`. In my run it gave the same total as the current line for every amount from 1 to 10,000 cents.

## Known limitations

- The design allows full refunds only, and one refund per charge (`doc: Limits`). The document accepts both on purpose. They keep the first version small once M1 is fixed.

## What was done well

- [`doc: Proposal (lines 12-13)`] The refund negates the stored total: it stays in integer cents (`docs/invariants.md §2`) and equals what the customer paid.
- [`doc: Proposal (line 12)`] The refund is a new entry and the charge is not edited: the history stays intact, which fits "adjustments are modeled explicitly" (`app/util.py:9-10`).
- [`doc: Limits (line 29)`] The second-refund rule names its error: it reuses `BillingError` (`app/billing.py:5`).
- [`doc: Problem`] The problem is concrete and names a ticket: I confirmed that `HEAD` has no refund path.

## Verified

- The problem is real. `git grep -i refund` on `HEAD` finds only the document.
- `find_user_by_email` raises `NotFound` for an unknown email, as the document says (`app/db.py:14-18`).
- `BillingError` exists (`app/billing.py:5`), and `tests/test_billing.py` exists. The 3 tests on `HEAD` pass.
- `parse_money("5.00")` returns 500, so the amount format in the API example fits the existing helper.
- Nothing reads `STORE.charges` on `HEAD`, so a negative entry breaks no reader today.
- Nothing merged to `main` after the document. `git log HEAD..main` is empty.
- Each Medium or higher candidate got a verdict from its own subagent, which saw the repo and the candidate only. No candidate was refuted.
- The fresh-eyes sweep ran. It added the support lookup and the stored charges to H1, and it produced L1 and Q4.
- The checkout is unchanged. The branch is `design/refunds`, `HEAD` is `deca95d`, and the tree is clean.

## Not reviewed

- Quick mode skipped axes 5e to 5h, 5k and 5l, and the Occam pass. Those cover architecture, conventions, security, privacy, reversibility and dependencies. Security and reversibility matter most for a design that moves money, so run a full review on the implementation.
- Axes 5c and 5d and the host's built-in review do not apply, because no code changed.
- SUPPORT-402 is not in the repo, and I had no access to the tracker.
- I read the unmerged branches `feature/discounts` and `feature/audit-log` only for their effect on this design.
- The approach sketches were not independent, because I saw the document's solution before I wrote them.
