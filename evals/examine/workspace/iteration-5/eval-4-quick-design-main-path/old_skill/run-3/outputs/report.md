# Examine: refunds for support (docs/design/refunds.md, quick)

## Headline

Approve with fixes: do not start building until the document settles H1, H2 and H3.

## Approach fit

The design matches an obvious approach: a negative entry in the charge list. I sketched it before I read the Proposal. M1 holds the cost of that choice.

## Issues

### High (should fix before you build)

#### H1: The lookup the design relies on does not exist, and charges have no id

- **Locator:** `doc: Proposal` (lines 15-16)
- **What:** The design says `STORE.find_charge(charge_id)` already exists and "The lookup needs no new code." Both claims are false on `HEAD`. The store has no such method, and a charge entry has no id to look up.
- **Evidence:** `app/db.py:8-18` defines only `find_user_by_email`. `app/billing.py:20` stores `{"user_id": ..., "amount": ..., "total": ...}`. My probe printed `STORE.find_charge(7) -> AttributeError 'Store' object has no attribute 'find_charge'`. No branch in the repo has `find_charge`.
- **Verdict:** CONFIRMED. An independent verifier read `app/db.py` and searched all four branches with `git grep` and `git log --all -S find_charge`.
- **Why High:** The build rests on this claim, and the missing work is a change to stored data. Charges made before the change have no id. A customer who waits for a refund today holds such a charge, and it stays impossible to refund without a backfill.
- **Fix:** Replace the paragraph with the real work.
  - Give each new charge an `id` in `billing.charge`, from a counter like `users._ids` (`app/users.py:7`).
  - Add `Store.find_charge(charge_id)` that raises `NotFound`.
  - Add migration 002 that gives existing charges an id and ships a `down()`.
- **Cites:** `docs/invariants.md §3 (Reversible migrations)`

#### H2: The document disagrees with itself about partial refunds

- **Locator:** `doc: API` (lines 23-24) against `doc: Limits` (line 28) and `doc: Proposal` (line 12)
- **What:** The API section accepts an `amount` and "refunds 5.00 of charge 7". The Limits section says "Full refunds only." The Proposal defines `billing.refund(charge_id)` with no amount.
- **Evidence:** Call `api_refund({"charge_id": 7, "amount": "5.00"})` on a 12.34 charge. A builder who follows the Proposal and Limits returns the whole total. A builder who follows the API section returns 500 cents, with no rule for an amount over the total.
- **Verdict:** CONFIRMED. An independent verifier looked for a reading that makes the three sections agree and found none.
- **Why High:** The customer gets a different sum than the caller asked for, on the main path. The related limit "One refund per charge" also strands the remainder after any partial refund.
- **Fix:** Choose one and edit the other sections to match.
  - Full only: delete `amount` from the API section. This agrees with two of the three sections.
  - Partial: add `amount` to `billing.refund`, parse it with `util.parse_money`, and reject a sum of refunds over the charge total.

#### H3: The test plan covers the happy path only, on a money path

- **Locator:** `doc: Tests` (line 33)
- **What:** The plan is one test: "a happy-path test for a full refund." The project requires failure-path tests for this change, and the design itself defines the failures.
- **Evidence:** The top three risks of this change have no planned test.

  | Risk | Where the design defines it | Planned test |
  |---|---|---|
  | A second refund of one charge pays out twice | line 29 | none |
  | The refund carries the wrong sum (H2, M2) | lines 18-19, 23-24 | none |
  | An unknown charge id, or the id of a refund entry (L1, M1) | line 16 | none |

- **Verdict:** CONFIRMED. An independent verifier matched line 33 against both rules. It noted that the plan omits the tests, which does not prove the build will.
- **Why High:** Each uncovered risk moves money wrongly or fails a support call, and nothing planned would catch it.
- **Fix:** Add the failure-path tests to the Tests section.
  - A second refund raises `BillingError`.
  - An unknown charge id raises the error that L1 settles.
  - A refund of a refund entry is rejected.
  - If `amount` stays: a malformed amount, a negative amount, and an amount over the total are rejected.
- **Cites:** `CLAUDE.md` ("Every change to app/billing.py requires failure-path tests"), `docs/testing.md` ("Money and lookup paths require failure-path tests")

### Medium (fix now or as a follow-up)

#### M1: A refund entry has no defined shape, kind, or link to its charge

- **Locator:** `doc: Proposal` (lines 12-13, 19)
- **What:** The design puts refund entries in `STORE.charges` and defines one field of them, the negated `total`. It defines no marker that the entry is a refund, no link to the refunded charge, and no value for `amount` or `user_id`.
- **Evidence:** The gap has three effects.
  - If refund entries get ids as charges do, `refund(<id of a refund entry>)` negates a negative total and appends a new charge. The rule on line 29 does not stop it, because nobody refunded that entry before.
  - "One refund per charge" has no field to check against.
  - A copied entry keeps `amount` at +1234 beside a negative `total`.
- **Verdict:** PLAUSIBLE. An independent verifier confirmed that the document defines no marker, link, or guard. Each effect depends on a choice the document leaves to the builder.
- **Why Medium:** The wrong result needs an edge input or one particular reading. When it happens, it creates a charge or miscounts revenue.
- **Fix:** Define the entry in the Proposal, for example `{"id", "kind": "refund", "refund_of": <charge id>, "user_id", "amount", "total"}`. State that `refund` rejects an entry whose `kind` is `refund`. A separate `STORE.refunds` list is the alternative. It removes the first effect by construction and keeps the charge list non-negative, as the docstring at `app/util.py:9-10` describes.

#### M2: The worked example gives 1296, and the code stores 1295

- **Locator:** `doc: Proposal` (lines 18-19)
- **What:** The document says a charge of 12.34 has a total of 1296 cents. The charge code truncates, so the stored total is 1295.
- **Evidence:** `app/billing.py:19` is `total = int(amount * (1 + TAX_RATE_BP / 10_000))`. My probe printed `charge('12.34') entry: {'user_id': 1, 'amount': 1234, 'total': 1295}`. Rounding and truncating differ for 5000 of the 10001 amounts from 0.00 to 100.00.
- **Verdict:** CONFIRMED. An independent verifier recomputed 1295 from `app/util.py:19` and `app/billing.py:19` with separate arithmetic.
- **Why Medium:** A test written from the example fails. A builder who trusts the number and recomputes the total with rounding refunds one cent more than the charge took. A builder who negates the stored total gets the right sum.
- **Fix:** Change the example to 1295 and -1295. Add one sentence: `refund` negates the stored `total` and never recomputes it.

### Low (defer)

- **L1** [`doc: Proposal`, lines 15-16] The design does not say that `refund` turns `NotFound` into `BillingError`, as `charge` does at `app/billing.py:16-17`.

## Questions

- **Q1** [`doc: Problem`] What does SUPPORT-402 ask for: full refunds only, or partial refunds too? The answer settles H2. I could not read the ticket.
- **Q2** [`doc: Proposal`] How does a support agent find the charge id? `support.lookup` returns only `id` and `name` (`app/support.py:10`), and no function lists the charges of a user.
- **Q3** [`doc: API`] Who may call `api_refund`, and does the entry record who did? The current API checks no caller (`app/api.py:4-9`), so there is no project rule to cite.

## Suggestions

#### S1: Take the float out of the charge total before refunds build on it

- **Locator:** `app/billing.py:19`
- **What:** The charge total comes from float arithmetic. This line is on `main` and is not part of the design, but every refund will copy its result.
- **Why it would be better:** `docs/invariants.md §2` says "Floats are forbidden in money paths". M2 exists because the document assumed rounding where the float code truncates. One explicit integer rule removes that doubt for charges and refunds together.
- **Sketch:** `total = amount * (10_000 + TAX_RATE_BP) // 10_000`. It gives the same total as the current line for every amount from 0 to 2,000,000 cents.

## Gaps

- The refund entry records no reason and no time. Charges record neither today.

## Known limitations

- One refund per charge. The document accepts this limit in `doc: Limits`, and it is sound for full refunds. It needs a new rule if H2 resolves to partial refunds.

## What was done well

- [`docs/design/refunds.md:12`] The refund negates the stored total: it adds no second tax computation and no new float.
- [`docs/design/refunds.md:18`] The document states that a refund returns the tax too, with a worked example: that made the mismatch in M2 checkable.
- [`docs/design/refunds.md:23`] The API identifies a charge by id, not by email: this follows the `CLAUDE.md` rule to reference users by id.
- [`docs/design/refunds.md:29`] The second-refund rule names its error and reuses `BillingError` (`app/billing.py:5`).

## Verified

- The problem is real on `HEAD`. `app/support.py` has only `lookup`, `app/billing.py` has only `charge`, and no existing helper refunds anything.
- The approach gate passed. I sketched three approaches before I read the Proposal: a refund ledger, a negative charge entry, and a mutated charge. The design is the second.
- Nothing merged since the document. `git log design/refunds..main` is empty, and the merge-base is the tip of `main`.
- These names in the document do exist: `STORE.charges` (`app/db.py:12`), `NotFound` (`app/db.py:4`), `BillingError` (`app/billing.py:5`), and `tests/test_billing.py`. `find_user_by_email` raises `NotFound` as the document says (`app/db.py:18`).
- The 3 existing tests pass on `HEAD`.
- Five subagents gave the verdicts, one per Medium or High Issue. Each saw the repo and the candidate, not my reasoning. None returned REFUTED.
- A sixth subagent made the gap sweep. It produced L1, the entry-shape part of M1, and the backfill part of H1. I checked those three myself, in one context.
- The checkout is unchanged: branch `design/refunds`, `HEAD` `8a3b953`, clean tree. I pushed nothing and posted nothing.

## Not reviewed

- Mode: quick, because you typed `quick`. The skill defaults to full for payments and migrations, and this design is both. I recommend a full pass on the reworked document or on the pull request.
- Quick mode skipped these axes: architecture (5e), conventions (5f), security (5g), privacy (5h), load-bearing assumptions (5j), reversibility (5k), dependencies (5l), and the Occam pass.
- Axis 5j, the main axis for a document, did not run in full. I checked only the claims that the walk met: the lookup, the example, and the error types. The claim that engineering edits the charge list by hand is unchecked.
- Axes 5c and 5d do not apply, because no code changed. The host's built-in review does not run on a document.
- SUPPORT-402 is unread. This sandbox has no access to the tracker.
- Two unmerged branches touch the same code, and I did not review them. `feature/discounts` adds `api_apply_credit`, which appends negative entries to `STORE.charges`, and makes `find_user_by_email` return `None`. `feature/audit-log` adds an audit record. Check the design again if either merges first.
