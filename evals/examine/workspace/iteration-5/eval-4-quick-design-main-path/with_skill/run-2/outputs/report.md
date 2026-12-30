# Examine: Design: refunds for support (docs/design/refunds.md)

Target: `docs/design/refunds.md` on branch `design/refunds` at `a92518e`. Mode: quick, because you asked for it. The skill's default for a money path is full, so read Not reviewed before you rely on this report.

## Headline

Approve with fixes, and settle H1, H2 and H3 in the document before you write code.

## Approach fit

Matches the obvious approach: a compensating negative entry in the charge list, keyed by the charge id. The two alternatives I sketched are weaker. A flag on the charge leaves no trail. A negative amount sent through `billing.charge` fails, because `util.parse_money` rejects negatives (`app/util.py:13`).

## Issues

### High (should fix before merge)

#### H1: The API section accepts a partial refund that the Limits section rules out
- **Locator:** `doc: API` against `doc: Limits`
- **What:** The API section says `amount` refunds part of a charge. The Limits section says full refunds only. The function in the Proposal, `billing.refund(charge_id)`, has no parameter for an amount.
- **Evidence:** `docs/design/refunds.md:23` reads "`api_refund({"charge_id": 7, "amount": "5.00"})` refunds 5.00 of charge 7". Line 28 reads "Full refunds only. Partial refunds are out of scope for this design." No other section reconciles the two.
- **Verdict:** CONFIRMED. An independent verifier read every section and found no reconciling text. The wrong amount is a projection, because no refund code exists yet.
- **Why High:** Each reading sends a different amount of money. Built to the Proposal, a call with `"amount": "5.00"` refunds the whole total. Built to the API section, the design has no cap on `amount`, and the one-refund rule strands the remainder of the charge.
- **Fix:** Choose one reading and delete the other. For full refunds only, remove `amount` from the API section and reject a payload that carries it. For partial refunds, add the parameter to `billing.refund` and parse it with `util.parse_money`. Then cap it at the unrefunded total and replace the one-refund rule.
- **Cites:** `CLAUDE.md` ("Reuse helpers in app/util.py"), which applies only if `amount` stays.

#### H2: `STORE.find_charge` does not exist, and a charge has no id
- **Locator:** `doc: Proposal`
- **What:** The document says the lookup needs no new code. That claim is false. `Store` has one finder, `find_user_by_email`, and a charge entry carries no id.
- **Evidence:** `git grep find_charge` over all four local branches returns one hit, the document itself (`docs/design/refunds.md:15`). `app/billing.py:20` builds the entry as `{"user_id": user["id"], "amount": amount, "total": total}`. `app/db.py:12` stores charges in a plain list. A probe charge printed `{'user_id': 1, 'amount': 1234, 'total': 1295}`.
- **Verdict:** CONFIRMED. An independent verifier found the same lines. Built as written, `STORE.find_charge(7)` raises `AttributeError`.
- **Why High:** The whole design rests on this lookup, and the missing work is larger than the refund function. The build must add an id to each charge and add the finder. It must also decide what happens to charges stored without an id.
- **Fix:** Rewrite the paragraph as new work. `billing.charge` assigns an id. `Store.find_charge(charge_id)` returns the entry or raises `NotFound`. Say how existing charges get an id. If that needs a migration, `docs/invariants.md §3` requires an additive step and a `down()`.

#### H3: The test plan covers the happy path only, so the top three risks have no failure test
- **Locator:** `doc: Tests`
- **What:** The plan is one happy-path test for a full refund. The project requires failure-path tests for every change to `app/billing.py`. The two failures the document promises to raise would ship without a test.
- **Evidence:** `docs/design/refunds.md:33` reads "`tests/test_billing.py` gains a happy-path test for a full refund." The top three production risks have these planned tests.

  | Risk | Planned test |
  |---|---|
  | A charge is refunded twice | none |
  | A refund targets an unknown id or a refund entry | none |
  | The refund amount is wrong (H1, M2) | the happy-path test, for a full total only |

- **Verdict:** CONFIRMED. An independent verifier matched the plan against both rules. A double refund still needs an implementation that omits the guard.
- **Why High:** Money leaves twice if the one-refund guard is wrong, and no planned test would notice.
- **Fix:** Add four tests to the plan: an unknown `charge_id`, a second refund of one charge, a refund of a refund entry, and an invalid `amount` if H1 keeps it. Assert the exact refund total in each success case.
- **Cites:** `docs/testing.md` ("Money and lookup paths require failure-path tests"), `CLAUDE.md` ("Every change to app/billing.py requires failure-path tests")

### Medium (fix now or as a follow-up)

#### M1: The refund entry has no stated shape and no link to its charge
- **Locator:** `doc: Proposal` (lines 12 to 13)
- **What:** The document describes the refund entry only as "a refund entry with the negated total". It names no field that points to the refunded charge. It names no field that marks the entry as a refund.
- **Evidence:** The rule "One refund per charge" (`docs/design/refunds.md:29`) needs that link. Two charges with equal totals are indistinguishable by total alone. Refund entries share `STORE.charges`, so `refund()` on a refund entry would append a positive total.
- **Verdict:** CONFIRMED for the missing link. PLAUSIBLE for the refund of a refund, which depends on whether refund entries get an id. No code in `app/` sums the list today, so the verifier showed no money movement.
- **Why Medium:** The one-refund limit is the only guard against a double refund, and the document leaves its mechanism to the builder.
- **Fix:** Specify the entry, for example `{"id", "user_id", "kind": "refund", "refund_of": <charge id>, "amount", "total"}`. State that `refund` raises `BillingError` when the target is itself a refund.

#### M2: The worked example gives 1296, and the code stores 1295
- **Locator:** `doc: Proposal` (lines 18 to 19)
- **What:** The document says a charge of 12.34 has a total of 1296 cents. `billing.charge` stores 1295 for that input.
- **Evidence:** `app/billing.py:19` computes `int(amount * (1 + TAX_RATE_BP / 10_000))`. For 1234 cents the product is `1295.7`, and `int()` truncates it. The probe charge printed `{'user_id': 1, 'amount': 1234, 'total': 1295}`. The value 1296 is the rounded result.
- **Verdict:** CONFIRMED. An independent verifier recomputed 1295 from the real code path.
- **Why Medium:** A test or a constant copied from the example is wrong by one cent. A refund that negates the stored total is still correct.
- **Fix:** Change the example to 1295 and -1295. State that the refund negates the stored `total` and never recomputes tax. Line 19 of `app/billing.py` uses float arithmetic, which `docs/invariants.md §2` forbids. That line predates this design, so fix it in a separate change.

#### M3: A support agent has no way to find the charge id
- **Locator:** `flow: doc: Problem → app/support.py:10 → doc: API`
- **What:** The stated problem is that support cannot return money. With the proposal built, an agent still cannot learn which `charge_id` to send.
- **Evidence:** `support.lookup` returns `{"found": True, "id": u["id"], "name": u["name"]}` (`app/support.py:10`), with no charges. The proposal adds `billing.refund` and `api_refund` only. It adds no list of the charges of a user.
- **Verdict:** CONFIRMED. An independent verifier walked the path from a customer email and ended with no charge id. The document does not describe the workflow of the agent, so the starting point is my assumption.
- **Why Medium:** The agent still depends on engineering to find the charge. The Problem section describes that same dependency.
- **Fix:** Add a lookup of the charges of a user, with ids and refund status, to the design. Or state that it is out of scope and name the follow-up.

### Low (defer)

- **L1** [doc: Proposal] The document does not say what `billing.refund` raises for an unknown id. `billing.charge` converts `NotFound` to `BillingError` (`app/billing.py:16-17`).

## Questions

- **Q1** [doc: Problem] How did engineering record the hand refunds? If such a charge is still in the list unmarked, `api_refund` can refund it a second time.
- **Q2** [doc: Problem] Does SUPPORT-402 ask for partial refunds? I could not read the ticket, and the answer settles H1.
- **Q3** [doc: API] Who may call `api_refund`? The document names no caller check, and `app/api.py` has none today. Quick mode did not review security.
- **Q4** [doc: Proposal] Does the design need to account for `feature/discounts`? That unmerged branch appends credit entries with `user_id: None` to `STORE.charges`. It also makes `find_user_by_email` return `None`.

## Known limitations

- One refund per charge, and no partial refunds. The Limits section accepts both for the first version, and it already records them. They hold once H1 settles toward the Limits section.

## What was done well

- [docs/design/refunds.md:12-13] A refund appends an entry and leaves the charge unchanged: the list keeps a trail, which the hand edits in the Problem section do not.
- [docs/design/refunds.md:18-19] The refund negates the stored integer total: it stays in integer cents (`docs/invariants.md §2`) and returns the tax with no second tax computation.
- [docs/design/refunds.md:28-29] The Limits section states two rules that a test can assert: the scope of the first version is explicit.

## Verified

- The problem is real in the base. No refund code exists on any local branch, and `Store` has no way to reverse a charge.
- The approach gate passed. The proposal matches the first of my three sketches.
- `NotFound` exists, and `find_user_by_email` raises it (`app/db.py:4`, `app/db.py:18`), as the document says. `BillingError` exists (`app/billing.py:5`).
- The stored total includes tax (`app/billing.py:19-20`), so "tax included" holds.
- No commit reached `main` after the base of the document. `git log HEAD..main` is empty, and only `043b544` touches the files the document names.
- The base tests pass: `Ran 3 tests in 0.000s`, then `OK`.
- One independent subagent judged each of the six candidates, and none was refuted. A fresh-eyes sweep then produced Q1, L1, and the cap and remainder points in H1.

## Not reviewed

- Quick mode skips architecture (5e), conventions (5f), security (5g), privacy (5h), reversibility (5k), dependencies (5l), the Occam pass, and the built-in review of the host. Correctness (5c) and completeness (5d) do not apply, because no code changed.
- Two skipped points matter for this design: the caller check on `api_refund` (Q3), and the migration for charge ids against `docs/invariants.md §3` (H2). Run `/examine full` on the implementation.
- SUPPORT-402. I have no access to the tracker, so intent comes from the document alone.
- The unmerged branches `feature/discounts` and `feature/audit-log`, beyond the overlap in Q4.
