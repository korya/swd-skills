# Examine: refunds for support (docs/design/refunds.md)

- **Target:** the design document `docs/design/refunds.md`, branch `design/refunds`, commit `daa984c`. The design is not built.
- **Mode:** quick, because you asked for it. The skill defaults to full for a payments path, so read Not reviewed before you rely on this report.

## Headline

Rework the document before you build. The approach can stay, but the lookup it depends on does not exist, and every section after Problem needs a change.

## Approach fit

Matches the obvious approach: a negative entry in the charge list, keyed by a charge id.

## Issues

### High (should fix before you build)

#### H1: The charge lookup that the design reuses does not exist

- **Locator:** `doc: Proposal` (lines 15-16), with `app/db.py:8-18` and `app/billing.py:20`
- **What:** The design says "The lookup needs no new code" because `STORE.find_charge(charge_id)` already exists. `Store` has one method, `find_user_by_email`. A stored charge has no id.
- **Evidence:** A call to `STORE.find_charge(7)` on `HEAD` ends with `AttributeError: 'Store' object has no attribute 'find_charge'`. `git grep find_charge` matches nothing outside this document on any of the four local branches. `app/billing.py:20` builds the charge as `entry = {"user_id": user["id"], "amount": amount, "total": total}`.
- **Verdict:** CONFIRMED. An independent verifier searched all four branches and the history, and found only the design commit.
- **Why High:** The design rests on an assumption that is false. The build grows by three parts that the design does not plan.
- **Fix:** Add these parts to the design.
  - `charge()` gives each charge an id.
  - `Store.find_charge` returns a charge by id and raises `NotFound`.
  - Migration `002` gives the existing charges an id. It is additive and ships a `down()`.
- **Cites:** `docs/invariants.md §3 (Reversible migrations)`

#### H2: The test plan covers none of the top three risks

- **Locator:** `doc: Tests` (line 33)
- **What:** The design plans one test: "a happy-path test for a full refund". The project requires failure-path tests for every change to `app/billing.py`, and for money and lookup paths.
- **Evidence:** The table lists the top three ways this change can lose money, with the test the design plans for each.

  | Risk | Planned test |
  |---|---|
  | A second refund of one charge pays the customer twice | none |
  | A refund of an unknown id, or of an entry that is itself a refund | none |
  | The refund carries the wrong amount | the happy path only, and its expected number is wrong (L1) |

- **Verdict:** CONFIRMED. An independent verifier quoted both rules and found no other planned test in the document.
- **Why High:** All top three risks are uncovered on a money path, and two project rules require the tests.
- **Fix:** Plan one test for each failure path: an unknown id, a second refund, a refund of a refund entry, and a payload that carries `amount`.
- **Cites:** `CLAUDE.md` line 5, `docs/testing.md` lines 4-5

### Medium (fix now or as a follow-up)

#### M1: The API section offers a partial refund that Limits rules out

- **Locator:** `doc: API` (lines 23-24), against `doc: Limits` (line 28) and `doc: Proposal` (line 12)
- **What:** The API section says the call "refunds 5.00 of charge 7". Limits says "Full refunds only." The function `billing.refund(charge_id)` has no parameter for an amount.
- **Evidence:** The three quotes are from the document. No reading makes them agree, because line 23 states the result of a partial amount.
- **Verdict:** CONFIRMED. An independent verifier looked for a consistent reading and found none.
- **Why Medium:** The builder must guess. One guess ships a partial refund with no upper bound on the amount. The other guess ships an API that ignores `amount` without an error.
- **Fix:** Remove `amount` from the API section, and state that `api_refund` rejects a payload that carries it. If SUPPORT-402 needs partial refunds, specify them in full instead.

#### M2: The refund entry cannot support the rule of one refund per charge

- **Locator:** `flow: doc: Proposal (lines 12-13) → doc: Limits (line 29)`
- **What:** The design describes a refund entry only by its negated total. It names no link to the refunded charge, and no field that separates a refund from a charge. Both kinds of entry live in `STORE.charges`.
- **Evidence:** A build that follows the text has two failure cases.
  - A second `refund(7)` has no record to check, so the customer is paid twice.
  - The lookup can return a refund entry. A refund of that entry negates a negative total and appends a positive one.
- **Verdict:** PLAUSIBLE for both cases. The mechanism is real. The trigger depends on the fields the builder adds, and the document leaves them open.
- **Why Medium:** The design states the rule but not the data that enforces it. The wrong result is money on an edge path.
- **Fix:** Define the entry in the design, for example `{"id", "kind": "refund", "refund_of", "user_id", "amount", "total"}`. `refund()` raises `BillingError` for a refund entry and for a charge that already has a refund. A separate `STORE.refunds` list removes the second case by construction.

#### M3: A support agent has no way to get a charge id

- **Locator:** `flow: app/support.py:10 → doc: API (line 23)`
- **What:** The problem is that support cannot return money. The whole interface takes a `charge_id`. Nothing in the system shows a charge id to a support agent, and the design adds nothing that does.
- **Evidence:** `support.lookup` returns `{"found": True, "id": u["id"], "name": u["name"]}` (`app/support.py:10`). `app/api.py:4-9` has two functions, `api_create_user` and `api_charge`, and neither lists charges.
- **Verdict:** CONFIRMED for this repository, by an independent verifier. A support console outside this repository was not checked.
- **Why Medium:** Built as designed, the agent holds an email and still asks engineering. The stated problem stays open.
- **Fix:** Add a list of the charges of a customer, with ids, to the support lookup. Or name it a non-goal and say which follow-up delivers it.

### Low (defer)

- **L1** [`doc: Proposal`, lines 18-19] The example is wrong by one cent. `billing.charge` stores a total of 1295 for 12.34, so the refund entry carries -1295, not -1296.

## Questions

- **Q1** [`app/billing.py:19`] Is the correct total for 12.34 the 1295 that the code stores, or the 1296 in the design? The code truncates 1295.7 through a float, and `docs/invariants.md §2` forbids floats in money paths.
- **Q2** [`doc: Proposal`, line 16] Which error does `refund()` raise for an unknown id? `charge()` turns `NotFound` into `BillingError` at `app/billing.py:16-17`. The design names only `NotFound`.
- **Q3** [`doc: Problem`, line 8] Does SUPPORT-402 ask for partial refunds? The answer decides M1.
- **Q4** [`feature/discounts`, unmerged] Which lands first, this design or that branch? The branch adds `api_apply_credit`, a second writer of negative entries to `STORE.charges`. It also makes `find_user_by_email` return `None`, and it adds its own migration `002`.

## What was done well

- [`doc: Proposal`, lines 12-13 and 18] The refund negates the stored total and does not compute tax again. The customer gets back exactly what `charge()` took, and the refund path needs no arithmetic.
- [`doc: Limits`, lines 28-29] The design states its limits and names the error for a second refund. That gives the builder a rule to test.
- [`doc: Problem`, lines 7-8] The problem is stated in the words of support and carries its ticket.

## Verified

- The problem exists in the base snapshot. `app/` has no refund path, and `parse_money` rejects a negative amount (`app/util.py:13`).
- The approach gate passed. I sketched three approaches before I read the Proposal: a separate refund list, a negative entry in the charge list, and a refunded field on the charge. The Proposal is the second.
- No commit landed on `main` after the base of the design, `f493be8`.
- No code on `HEAD` reads `STORE.charges`, so a negative entry breaks no existing reader. `app/billing.py:21` is the only use.
- `BillingError`, `NotFound`, and `tests/test_billing.py` exist as the design assumes. On `HEAD`, `find_user_by_email` raises `NotFound` (`app/db.py:18`).
- The 3 existing tests pass on `HEAD`.
- Five independent verifiers each judged one candidate of Medium or higher, and none was refuted. The gap sweep added Q2 and Q4, and nothing at Medium or above.

## Not reviewed

- Axes 5c and 5d do not apply, because no code changed. The built-in review of the host does not run on a document.
- Quick mode skipped axes 5e (architecture), 5f (conventions), 5g (security), 5h (privacy), 5j (assumptions), 5k (reversibility), and 5l (dependencies). It also skipped the Occam pass.
- Axis 5j did not run as a full pass, and the skill says it carries the most for a document. Steps 3 and 5b reached the claims in H1 and L1. The claim that engineering edits the charge list by hand is unchecked.
- Security is the largest skipped area for a money path. The design does not say who may call `api_refund`, and `app/api.py` has no authorization check on `HEAD`.
- I did not read SUPPORT-402. The sandbox has no tracker and no git remote.
- I did not review the unmerged branches `feature/discounts` and `feature/audit-log`. I read only what they change in the areas the design names.
