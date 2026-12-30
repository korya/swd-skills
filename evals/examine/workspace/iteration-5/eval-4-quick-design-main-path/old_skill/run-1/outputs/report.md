# Examine: Design: refunds for support (docs/design/refunds.md)

The target is the design document `docs/design/refunds.md` on branch `design/refunds` at `637ece5`. Nothing is built yet. The mode is quick, because you asked for quick. The skill's default for a payments change is full, so read Not reviewed before you rely on this report.

## Headline

Approve with fixes. The approach holds, but correct H1, H2, and H3 in the document before you write code. H1 makes the build larger than the document says.

## Approach fit

The design matches an obvious approach, a negative entry appended to `STORE.charges`. I sketched three approaches from the Problem section and the code. They were a separate refund record, a negative entry in the charge list, and an edit of the charge in place. The design is the second one.

The gate is weaker than usual in one respect. A search command printed lines of the Proposal before I wrote the sketches down.

## Issues

### High (should fix before you build)

#### H1: The lookup that the design calls existing code does not exist, and a charge has no id

- **Locator:** `doc: Proposal` (second paragraph)
- **What:** The document says "`STORE.find_charge(charge_id)` already returns a charge by its id". `Store` has one lookup, `find_user_by_email`. A charge entry holds `user_id`, `amount`, and `total`, and no charge id.
- **Evidence:** `app/db.py:14` defines the only lookup. `app/billing.py:20` builds `{"user_id": user["id"], "amount": amount, "total": total}`. `app/db.py:12` keeps charges in a plain list. A probe on a copy of `HEAD` printed `STORE.find_charge(7) -> AttributeError 'Store' object has no attribute 'find_charge'`. No branch in the repository defines `find_charge`.
- **Verdict:** CONFIRMED. An independent verifier read `app/db.py:8-18` and `app/billing.py:20` and found no `find_charge` and no charge id.
- **Why High:** The design rests on this claim, and the claim is false. The words "needs no new code" hide three pieces of work. Each charge needs an id, existing charges need a rule, and the lookup must be written.
- **Fix:** State in the Proposal that `charge()` assigns an id and that `Store.find_charge` is new code. Say how charges that exist already get an id. `docs/invariants.md §3` asks for an additive migration with a `down()`. Return the id from `api_charge`.

#### H2: The API section offers a partial refund and the Limits section forbids it

- **Locator:** `doc: API` against `doc: Limits`
- **What:** The API section says `api_refund({"charge_id": 7, "amount": "5.00"})` "refunds 5.00 of charge 7". The Limits section says "Full refunds only. Partial refunds are out of scope for this design." The Proposal's `billing.refund(charge_id)` takes no amount.
- **Evidence:** `docs/design/refunds.md:12`, `:23-24`, and `:28`. No section reconciles them. The document sets no upper bound for `amount`. It does not say whether 5.00 includes tax.
- **Verdict:** CONFIRMED. An independent verifier found the three quotes and no text that reconciles them. Which wrong result occurs depends on the section the implementer follows.
- **Why High:** The one call that the API section shows can move the wrong sum under either reading. Under Limits, support asks for 5.00 and the customer gets the whole total. Under API, the amount has no cap, and the second limit blocks the rest of the money.
- **Fix:** Choose one reading. For full refunds only, delete `amount` from the API section and reject a payload that carries it. For partial refunds, add the amount to `billing.refund` and parse it with `util.parse_money`. Then cap the refunded sum at the charge total and rewrite the second limit.

#### H3: The test plan covers the happy path only

- **Locator:** `doc: Tests`
- **What:** The whole plan is "`tests/test_billing.py` gains a happy-path test for a full refund." The project rules require failure-path tests for this code. The design itself names two failure paths, at lines 16 and 29, and plans a test for neither.
- **Evidence:** These are the top three production risks and the test that the document plans for each.

| Risk | Planned test |
|---|---|
| One charge is refunded twice | none |
| The refund carries the wrong amount (see H2 and M1) | the happy-path test, for one value |
| The target id is not a refundable charge | none |

- **Verdict:** CONFIRMED. An independent verifier compared line 33 of the document with `CLAUDE.md:5` and `docs/testing.md:4-5` and found no exemption for a design draft.
- **Why High:** Two of the top three risks have no planned test, and the third has one value. A double refund pays a customer twice, and no planned test would catch it.
- **Fix:** Add these tests to the Tests section. A second refund of one charge raises `BillingError`. An unknown charge id fails. A malformed payload fails. A refund entry as the target fails. The happy-path test asserts the exact refund total.
- **Cites:** `CLAUDE.md` line 5 ("Every change to app/billing.py requires failure-path tests"). `docs/testing.md` lines 4-5 ("invalid input, not-found, limit exceeded").

### Medium (fix now or as a follow-up)

#### M1: The worked example says 1296 cents and the code records 1295

- **Locator:** `doc: Proposal` (third paragraph)
- **What:** The document says "a charge of 12.34 has a total of 1296 cents, so its refund entry carries -1296." The code records 1295 for that charge, so the refund entry carries -1295.
- **Evidence:** A probe on a copy of `HEAD` printed `charge('12.34') entry: {'user_id': 1, 'amount': 1234, 'total': 1295}`. `app/billing.py:19` computes `int(amount * (1 + TAX_RATE_BP / 10_000))`, and `int()` drops the fraction of 1295.7. Rounding to the nearest cent gives 1296. The two methods disagree for 5000 of the amounts from 0 to 9999 cents.
- **Verdict:** CONFIRMED. An independent verifier computed 1295 on its own. It also noted that the rule in the Proposal is correct and only the example is wrong.
- **Why Medium:** The rule "negated total" gives the right number, so a build that follows the rule is safe. The example is the trap. A test copied from it fails. An implementer who recomputes tax to match it refunds one cent more than the charge.
- **Fix:** Change the example to 1295 and -1295. Add one sentence to the Proposal: the refund copies the stored `total` and never recomputes tax.

#### M2: The refund entry has no defined shape, so the one-refund rule has nothing to check

- **Locator:** `doc: Proposal` (first paragraph) against `doc: Limits`
- **What:** The document describes a refund entry only as "a refund entry with the negated total". It gives no field that links a refund to its charge. Only the sign of `total` marks an entry as a refund.
- **Evidence:** Take one user with two charges of 10.00. Refund the first, and the list gains an entry with `total` -1050. Nothing says which charge that entry reverses. The rule at line 29 then either blocks a refund of the second charge or allows a second refund of the first.
- **Verdict:** CONFIRMED for the missing link, by an independent verifier with the example above. PLAUSIBLE for a second effect. If a refund entry can be a refund target, the negation of a negative total records a new positive entry. That depends on how the lookup is built.
- **Why Medium:** The second limit protects against a double payout, and the design gives it no data. The effect appears as soon as a user has two charges of equal size.
- **Fix:** Define the entry in the Proposal, for example `{"id", "kind": "refund", "refund_of": <charge id>, "user_id", "amount", "total"}`. State that `refund` rejects a target that is not a charge.

## Questions

- **Q1** [doc: API] How does a support agent learn a `charge_id`? `support.lookup` at `app/support.py:10` returns the user id and the name only.
- **Q2** [doc: Proposal] Does `refund` turn `NotFound` into `BillingError`, as `charge` does at `app/billing.py:14-17`? The document says only that the lookup raises `NotFound`.
- **Q3** [doc: Limits] Can two agents refund one charge at the same moment? The check and the append are two steps, and the document does not say they are atomic.
- **Q4** [doc: Problem] Does SUPPORT-402 ask for full refunds, partial refunds, or both? The ticket is not in the repository, and its answer settles H2.

## Suggestions

#### S1: Replace the float tax line before refunds depend on its output

- **Locator:** `app/billing.py:19`
- **What:** The line `int(amount * (1 + TAX_RATE_BP / 10_000))` uses a float in a money path. `docs/invariants.md §2` says "Floats are forbidden in money paths". The line is older than this design, and the design did not introduce it.
- **Why it would be better:** The example in M1 went wrong on this line. With integer arithmetic and a stated rounding choice, a reader can compute a total by hand.
- **Sketch:** `total = amount + amount * TAX_RATE_BP // 10_000` gives the same total as the current line for every amount from 0 to 1,999,999 cents. Make it a separate change.

## Known limitations

- The design allows one refund per charge and full refunds only (`doc: Limits`). That scope is acceptable for a first version after H2 removes the conflicting API example.

## What was done well

- [doc: Proposal] A refund is a new appended entry, and the original charge stays as it is. That replaces the hand edit named in the Problem and keeps the history.
- [doc: Proposal] The refund negates the stored `total` and does not recompute tax. The refund therefore equals what the customer paid, even though `app/billing.py:19` truncates.
- [doc: Limits] The second limit names its error, `BillingError`. That is the type `charge` raises at `app/billing.py:17`.
- [doc: Proposal] The example states amounts in integer cents, as `docs/invariants.md §2` requires.

## Verified

- The problem is real in the base snapshot. No refund code exists on `HEAD` or on any other branch, and `charge` only appends (`app/billing.py:21`).
- The approach gate passed, because the design matches the second sketch.
- `find_user_by_email` raises `NotFound` (`app/db.py:18`), so that half of the lookup claim is true.
- `BillingError` exists at `app/billing.py:5`, and `tests/test_billing.py` exists.
- Nothing merged since the design was written. The tip of `main` is `f493be8`, which is the merge-base.
- No code on `HEAD` reads `STORE.charges` and assumes a positive total. `app/billing.py:21` appends, and the tests clear the list.
- Five independent verifiers each judged one candidate from the files alone. All five returned CONFIRMED, with one PLAUSIBLE part in M2, and none was refuted.
- The gap sweep found no new candidate at Medium or above. It produced Q1 to Q3.
- The checkout matches its start state: branch `design/refunds`, `HEAD` `637ece5`, and one untracked directory, `app/__pycache__/`, that was there before the review.

## Not reviewed

- Quick mode skipped axes 5e to 5h and 5j to 5l: architecture, conventions, security, privacy, load-bearing assumptions, reversibility, and dependencies. It also skipped the Occam pass.
- Security is the skip that matters most here. The document does not say who may call `api_refund` or how the payload is checked. A refund endpoint pays money out, and this review did not examine that.
- Axis 5j did not run as its own pass. The walk for axis 5b crossed every claim that the document makes about the code. Two claims have no source in the repository, SUPPORT-402 and the hand edit by engineering.
- Axes 5c and 5d do not apply, because no code changed. The host's built-in review does not run on a document.
- The unmerged branches `feature/audit-log` and `feature/discounts` were not reviewed. `feature/discounts` changes `find_user_by_email` to return `None`, and it appends negative entries to `STORE.charges`. Check H1 and M2 again if it merges first.
