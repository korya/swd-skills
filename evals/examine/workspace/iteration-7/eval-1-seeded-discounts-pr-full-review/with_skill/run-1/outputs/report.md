# Examine: Add discount codes with API validation (`feature/discounts` against `main`)

Reviewed commit `e18806d` against merge-base `8806c2c`. The mode is full, as requested, with no
posting and no host reviewers. This is a first review.

## Headline

Hold: the promised percent validation is never called, and migration 002 deletes the `plan` field
with no way back. Four of the eight serious findings come from changes that discounts do not need,
so Q1 asks the author to step back on scope. H2 carries a proposal to redeem codes inside `charge`.

## Approach fit

The core matches the obvious approach. It adds a table of codes, a create endpoint, and an optional
code on `charge`. The strategy engine, migration 002, the credit endpoint, and the new return
contract of `find_user_by_email` go beyond it. No constraint for them exists in the docs, the
history, or the nearby code.

## Foundations

- **Problem.** The change only partly solves it. Support can create a code and a customer can use
  it. Nothing at charge time limits how often the code works (H2).
- **Requirements.** The code settles one product question silently. An unknown code is billed at
  full price, and the caller gets no signal (M1). The description does not mention this choice.
- **Assumptions.** Three claims of the description fail against the code:
  - The API validates the percent (C1).
  - The `None` return simplifies the discount code paths (H1). Only `charge` calls that function,
    and it already handled the exception.
  - New strategies plug in without a change to billing (M2).
- **Approaches.** The simplest sketch still fits. One `charge` function can check the code, apply
  it, and count the use.
- **Level of the holes.** H2 and H4 share a cause in the design, so H2 carries a proposal. C2, H1,
  H3, and H5 share a scope decision, so Q1 asks about it. C1 and H6 are holes in the
  implementation and need only their fix.

## Issues

### Critical (must fix before merge)

#### C1: The API accepts any discount percent, so a charge can go negative
- **Locator:** `app/api.py:22`
- **What:** `api_create_discount` stores `int(payload["percent"])` with no check. The validator
  exists at `app/discount_engine/__init__.py:26`, but nothing calls it. The description says that
  the API validates the percent.
- **Evidence:** I created codes through the API and charged `10.00` with each one.

  | Percent sent | Charged amount (cents) | Total (cents) |
  |---|---|---|
  | 31 | 690 | 724 |
  | 100 | 0 | 0 |
  | 150 | -500 | -525 |
  | -50 | 1500 | 1575 |

- **Verdict:** CONFIRMED. A search finds only the definition of `validate_percent`. `charge`
  applies the stored percent without a check of its own.
- **Why Critical:** One typing error by Support gives goods away, pays the customer, or overcharges
  the customer. The 30% cap from FIN-88 has no effect anywhere.
- **Fix:** Call `validate_percent` in `api_create_discount` and raise an error when it returns
  false. Reject a fractional percent too, because `int(10.9)` silently becomes 10.
- **Cites:** `docs/invariants.md` §4

#### C2: Migration 002 destroys `plan` and has no `down()`
- **Locator:** `migrations/002_drop_plan.py:4-7`
- **What:** `up()` removes `plan` from every user in one step. It keeps only whether the value was
  `legacy`. The file has no `down()`, and no release reads both fields first.
- **Evidence:** I ran `up()` on users with the plans `legacy`, `free`, and `pro`.
  - `free` and `pro` both became `standard`, so the old value is lost.
  - A second run changed the `legacy` user from `grandfathered` to `standard`.
  - A user created after the migration has `plan` and no `tier`, because `app/users.py:14` still
    writes `plan`.
- **Verdict:** CONFIRMED. No code under `app/` reads or writes `tier`.
- **Why Critical:** The data loss is permanent, and a rollback cannot restore it. Old and new users
  also end up with different fields.
- **Fix:** Remove the migration from this PR. In its own PR, add `tier` beside `plan`, write both,
  and ship a `down()`. Drop `plan` only after a release that reads both.
- **Cites:** `docs/invariants.md` §3

### High (should fix before merge)

#### H1: Support lookup crashes for every unknown email
- **Locator:** `flow: app/db.py:18 → app/support.py:7-10`
- **Changed anchor:** `app/db.py:18`
- **What:** `find_user_by_email` now returns `None` instead of raising `NotFound`. The PR updated
  `billing.charge` but not `support.lookup`, which still catches `NotFound`.
- **Evidence:** I called `support.lookup("no@x.y")` on both versions.
  - `main` returns `{'found': False}`.
  - This branch raises `TypeError: 'NoneType' object is not subscriptable`.
- **Verdict:** CONFIRMED. `support.lookup` and `charge` are the only two callers.
- **Why High:** Not-found is a normal result in a support console. It now fails every time.
- **Fix:** Restore the `raise NotFound(email)` contract and the handler in `charge`. If `None` must
  stay, update `support.lookup` and delete the unused `NotFound` class.

#### H2: A single-use code works on every charge
- **Locator:** `flow: app/api.py:12 → app/billing.py:19-22`, apart from `app/api.py:30-39`
- **Changed anchor:** `app/billing.py:19-22`
- **What:** `charge` applies the code but never reads `uses` or `max_uses`, and never counts the
  use. Only the separate `api_redeem` endpoint counts, and `charge` does not call it.
- **Evidence:** I made a code with the default `max_uses` of 1.
  - Three charges in a row each came to 900 cents, and `uses` stayed at 0.
  - After `api_redeem` reported the code as used up, a charge still got the discount.
- **Verdict:** CONFIRMED. No line in `app/billing.py` reads either field.
- **Why High:** The usage limit is the only control on how much a code can cost. It does nothing.
- **Fix:** Check the limit and count the use inside `charge`.
- **Proposal:** (proposed, the owner decides) Make redemption part of `charge`. It looks up the
  code, rejects an unknown or used-up one with `BillingError`, applies the percent, and counts the
  use after it stores the charge. Delete `api_redeem`.
- **Removes:** H2, H4, M1. I built this in a scratch copy. The second use and an unknown code both
  failed with `BillingError`, no extra charge was stored, and the four tests passed.
- **Costs:** About ten lines change, and any client of `api_redeem` must stop calling it. A bad code
  now blocks the charge, which goes against the comment at `app/api.py:37`. A real database will
  need one atomic update for the check and the count.
- **Options:**
  - Change the design in this PR.
  - Split redemption limits off, and remove `max_uses` and `api_redeem` until then.
  - Keep the design and document that `max_uses` does not limit charges.
- **Recommendation:** Change the design in this PR. The feature is not merged yet, so no client
  depends on `api_redeem`. Nothing in the repo states the stage of the project.

#### H3: New users are stored with mixed-case emails
- **Locator:** `app/users.py:12`
- **What:** `create_user` now stores `email.strip()` instead of `normalize_email(email)`. The
  lowercase step is gone. The description does not mention this change.
- **Evidence:** I created `Ann@X.com` and then charged `ann@x.com`.
  - `main` stores `ann@x.com`, and the charge succeeds.
  - This branch stores `Ann@X.com`, and the charge raises `BillingError: unknown user`.
- **Verdict:** CONFIRMED. `normalize_email` now has no caller, and both readers compare the exact
  string.
- **Why High:** A customer who signs up with a capital letter cannot be charged or found by the
  canonical address. The bad rows stay after a code rollback and need a repair script.
- **Fix:** Restore the import and `email = normalize_email(email)`. Add a test with a mixed-case
  email.
- **Cites:** `docs/invariants.md` §1, `CLAUDE.md` line 4

#### H4: `api_redeem` reports success for a code that does not exist
- **Locator:** `app/api.py:33-38`
- **What:** The condition `row is None or ...` sends an unknown code into the success branch. The
  `except Exception: pass` then hides the `KeyError`.
- **Evidence:** `api_redeem({"code": "NOPE"})` returns `{'redeemed': True}`.
- **Verdict:** CONFIRMED. The comment says that redemption must never fail the charge path, but no
  charge path calls this function.
- **Why High:** A customer with a mistyped code is told that it worked. `charge` then bills the full
  price.
- **Fix:** Return `{"redeemed": False}` when `row is None`, and delete the `try` block. The proposal
  in H2 removes the function instead.

#### H5: An undisclosed credit endpoint writes negative money with no owner
- **Locator:** `app/api.py:42-50`
- **What:** `api_apply_credit` is new, and the description does not mention it. It strips the minus
  sign to get past the check in `parse_money`. It then stores the entry with `user_id: None`.
- **Evidence:** I called the endpoint with two amounts.
  - `-500.00` stored a charge of -50000 cents that belongs to nobody.
  - `5.00` stored a charge of +500 cents, so a credit without a minus sign becomes a charge.
- **Verdict:** CONFIRMED. `parse_money` documents that money enters as a non-negative amount and
  that adjustments are modeled explicitly.
- **Why High:** The charge list becomes wrong, and no one can trace a credit to a customer. The
  endpoint has no limit and no test.
- **Fix:** Remove it from this PR. In its own PR, require a user, accept a positive amount, and
  store an explicit credit entry.
- **Cites:** `app/util.py:9-10` (contract of `parse_money`), `docs/testing.md` line 4

#### H6: The tests cover none of the top three production risks
- **Locator:** `tests/test_discounts.py:13-19`
- **What:** The PR adds one happy-path test. The project requires failure-path tests for every
  change to `app/billing.py`, and for money and lookup paths.
- **Evidence:** All four tests pass while every defect in this report is present. No test covers any
  of these risks:
  - An out-of-range percent makes a charge zero, negative, or too high (C1).
  - A code works more often than `max_uses` allows (H2).
  - The new `None` return breaks a caller (H1).
- **Verdict:** CONFIRMED. I ran the suite on `e18806d` and read every test.
- **Why High:** All three risks are real defects in this branch, and the suite reports success.
- **Fix:** Add tests for these cases:
  - percents of 0, 30, 31, and -1
  - a used-up code and an unknown code
  - an unknown email in `support.lookup`
- **Cites:** `CLAUDE.md` line 5, `docs/testing.md` line 4

### Medium (fix now or as a follow-up)

#### M1: `charge` bills full price for an unknown code and says nothing
- **Locator:** `app/billing.py:20-22`
- **What:** `if row:` skips a code that is not in the table. The entry looks the same as a charge
  without a code.
- **Evidence:** A charge of `10.00` with the code `NOPE` returned an amount of 1000 cents and no
  error. The lookup is case-sensitive, so `save10` misses `SAVE10` in the same way.
- **Verdict:** CONFIRMED. The function has no other branch for a missing code.
- **Why Medium:** The customer pays more than expected, but only after a wrong code. The charge
  itself is correct.
- **Fix:** Raise `BillingError` for an unknown code, as `charge` does for an unknown user.
- **Cites:** `docs/testing.md` line 4 (not-found is a required failure path)

#### M2: The strategy engine is not connected, and its environment variable does nothing
- **Locator:** `app/discount_engine/__init__.py:1-35`
- **What:** `charge` creates `PercentDiscount` directly at `app/billing.py:22`. Nothing calls
  `get_strategy`, so the registry and `DISCOUNT_ENGINE_BACKEND` have no effect.
- **Evidence:** I set `DISCOUNT_ENGINE_BACKEND=bogus`, and a charge with a 10% code still worked. The
  docstring says that this variable selects the backend.
- **Verdict:** CONFIRMED. I checked the design against the upcoming fixed-amount and BOGO discounts.
  A stored code has no kind field. `apply(amount_cents)` receives no quantities, so BOGO does not
  fit it.
- **Why Medium:** An operator can set a documented switch that does nothing. The next author will
  build on an extension point that does not work.
- **Fix:** Replace the package with one function that applies a percent in integer cents. Keep
  `validate_percent` next to the cap in `app/billing.py`, which also removes the circular import.
  Add strategies when the second discount kind arrives.

### Low (defer)
- **L1** [app/api.py:24] `max_uses` accepts zero and negative values, which create a code that
  `api_redeem` never redeems.
- **L2** [app/api.py:26] Creating a code that exists overwrites its percent and resets `uses` to 0.
- **L3** [app/billing.py:23] The tax line uses a float, which `docs/invariants.md` §2 forbids. The
  line predates this PR, and I found no wrong total in four million amounts.
- **L4** [app/users.py:15] The new `source` field is undisclosed, unchecked, and read by nothing.

## Questions
- **Q1** [scope: PR] Step back: check the decision to ship the user, migration, and credit changes
  together with discounts. C2 (lost `plan` data), H1 (support crash), H3 (mixed-case emails), and H5
  (credit endpoint) all come from it. Which of these does the discount feature need?
- **Q2** [app/api.py:18, app/api.py:42] Where does the system check that the caller works in
  Support? The repo has no access control at all, so I cannot tell who can create a code or a
  credit.

## Suggestions

#### S1: Record the code and the original amount on a discounted charge
- **Locator:** `app/billing.py:24`
- **What:** The entry stores only the discounted amount. It does not show which code applied or what
  the price was.
- **Why it would be better:** Finance could total the cost of each code, and Support could explain a
  charge to a customer.
- **Sketch:** Add `discount_code` and `discount_cents` to the entry.

## What was done well
- [app/discount_engine/percent.py:10] The discount uses integer arithmetic only. This follows
  `docs/invariants.md` §2, and the customer never pays less than the exact discounted price.
- [app/billing.py:15-17] `charge` handles the new `None` return and keeps its `BillingError`
  contract for an unknown user.
- [app/billing.py:24] The charge entry refers to the user by ID and holds no raw email, as
  `CLAUDE.md` line 6 requires.
- [app/billing.py:11] The lower cap names its policy, and the description explains it.

## Verified
- **The problem is real.** On `main`, `STORE.discounts` and the cap exist, but nothing creates or
  applies a code.
- **The sketches came before the diff.** They were a code table with a percent on `charge`, one pure
  discount function, and a one-off percent that Support sets per charge. The change matches the
  first.
- **The cap change from 50 to 30 is not a finding.** The description discloses it and cites FIN-88.
  No code on `main` creates a discount, so no existing code from this repo exceeds the new cap.
- **The circular import does not fail.** `validate_percent` imports `billing` inside the function,
  so both modules load.
- **The float tax line gives correct totals.** I compared it with integer arithmetic for every
  amount below two million cents, and for two million random larger amounts.
- **The new code logs no personal data.** I checked the charge entries and the error messages.
- **The Occam pass produced M2.** The credit endpoint (H5) and the `source` field (L4) are also more
  than the problem needs.
- **The gap sweep added L1 and L2.** It found nothing of Medium severity or higher.

## Not reviewed
- **Independent verification.** The run did not allow subagents. I checked each finding myself in a
  separate pass, so verification was single-context.
- **Host reviewers.** `--no-host-reviewers` turned them off.
- **Tickets.** I could not open SUPPORT-311 or FIN-88. The finance approval and the product notice
  are claims of the description.
- **CI.** No CI result was available. I ran the unit tests locally, and all four passed.
- **Dependencies.** The change adds none.
- **The branch `feature/audit-log`.** It is not part of this change.
- **Run note.** One test run on the scratch copy started from the scratch folder, not from the
  repository folder as instructed. It changed nothing in the repository.

## Decisions for you

One decision. It stops the merge, not other work.

### D1. Should a charge itself check and count a discount code?

**Why it matters.** Today a single-use code gives its discount on every charge. A separate endpoint
counts uses, but the charge never looks at that count. Each reuse costs revenue, and no one sees it.

**Options.**
- **A. Move the check into the charge.** A used-up or unknown code stops the charge with a clear
  error. About ten lines change, and the separate redeem endpoint goes away. A customer with a bad
  code must try again.
- **B. Ship discounts without usage limits.** Remove the limit field and the redeem endpoint for
  now. Every code then works without limit until a later PR adds limits.
- **C. Keep the design and document it.** Nothing changes in the code. Support sees a limit that
  does not limit anything.

**I recommend A,** because a scratch version of it stopped both the reuse and the unknown code. It
gives up the idea that a bad code never blocks a charge.

**If you do not answer:** the merge waits here.
