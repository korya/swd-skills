# Examine: Design for refunds for support (docs/design/refunds.md)

## Headline

Approve with fixes. The approach is right, and the document needs H1 and M1 settled before you build.

- **Target:** the document `docs/design/refunds.md` at `f74574d` on `design/refunds`. Nothing is built yet.
- **Mode:** quick, because you asked for it. The skill's default here is full, because the design covers payments and a migration.
- **Not posted:** a document has no PR.

Three of the four claims the document makes about today's code are false (L1, L2, L3). None of them changes the design, but recheck the document against `HEAD` before you rely on it.

## Approach fit

The design matches the obvious approach: a separate refund record that points at a charge id. It limits that approach to full refunds, which is the smallest version that solves the problem.

## Issues

### High (should fix before you build)

#### H1: New charge ids can repeat the ids that migration 002 assigns

- **Locator:** `doc: Proposal` (step 1 and the migration paragraph)
- **What:** The document takes new charge ids "from a counter, the way `users.create_user` does". That counter starts at 1 (`app/users.py:7`). Migration 002 also gives ids to existing charges. The document does not say how the two sets of ids stay apart.
- **Evidence:** I built the design as written on a copy of the repo. `up()` numbered two existing charges of user 1 as 1 and 2. The next new charge, $5.00 for user 2, also got id 1. The refund of that charge returned `{'id': 1, 'refund_of': 1, 'user_id': 1, 'amount': -10000, 'total': -10500}`. A second call raised `BillingError`. `migrations/001_init.py:4` passes only the store to `up()`, so a migration cannot reach a counter in `billing`.
- **Verdict:** PLAUSIBLE. An independent verifier found the same gap from `app/users.py:7` and the document, and found nothing that weakens it. The collision needs the builder to number existing charges from 1, which the document does not rule out.
- **Why High:** Support refunds $105.00 to user 1 when it meant to refund $5.25 to user 2. The intended charge then cannot be refunded. No planned test checks that ids stay unique after the migration.
- **Fix:** Name one source of ids in the document. For example, `billing.charge` takes the highest id in the store plus one. Add a test that migrates, charges again, and asserts that all ids differ.

### Medium (fix now or as a follow-up)

#### M1: Two sections give opposite instructions for `down()`

- **Locator:** `doc: Proposal` (migration paragraph) and `doc: Rollback`
- **What:** Proposal says migration 002 "removes the ids in `down()`". Rollback says "`down()` leaves the charge ids in place, because existing refunds refer to them". A builder can implement only one. The document also does not say what `down()` does with `STORE.refunds`.
- **Evidence:** `docs/design/refunds.md:22-23` against `docs/design/refunds.md:43`. If `down()` removes the ids while a refund exists, every `refund_of` points at an id that no charge carries. Nothing in the document makes a later `up()` give a charge its old id back.
- **Verdict:** CONFIRMED. An independent verifier quoted both lines and named the trigger: one refund exists, then `down()` runs as Proposal describes it.
- **Why Medium:** Rollback is an edge path, and the store is in memory. The cost is a refund record that no longer identifies its charge, which can allow a second refund of that charge.
- **Fix:** Keep the Rollback version and correct the sentence in Proposal. Say that `down()` is then a no-op for ids, as in `migrations/001_init.py:8-9`. Say what `down()` does with `STORE.refunds`, and plan one test that runs `down()` with a refund present.
- **Cites:** `docs/invariants.md §3 (Reversible migrations)`

#### M2: The test plan covers `billing.refund` only

- **Locator:** `doc: Tests`
- **What:** The five planned tests all target `billing.refund`. The design also changes `support.lookup` and adds `api_refund`. No test is planned for either.
- **Evidence:** `docs/testing.md:4` requires failure-path tests for "Money and lookup paths". `docs/testing.md:3` says that `tests/` mirrors `app/`, and no `tests/test_support.py` exists today.
- **Verdict:** CONFIRMED. An independent verifier quoted the rule and found no planned test that touches the lookup or `api_refund`. It noted that the lookup has no test today either.
- **Why Medium:** The plan drifts from `docs/testing.md` on the path that shows charges to support agents. A committed follow-up is acceptable.
- **Fix:** Add lookup tests for a user with no charges and for an unknown email. Add one `api_refund` test with an unknown `charge_id`.
- **Cites:** `docs/testing.md` (failure-path tests for money and lookup paths)

### Low (defer)

- **L1** [`doc: Compatibility`] `support.lookup` does not read `STORE.charges` and sums nothing (`app/support.py:4-10`). No code reads that list today.
- **L2** [`doc: Errors`] `charge` raises `ValueError`, not `BillingError`, for a malformed amount. `app/billing.py:18` does not catch what `parse_money` raises.
- **L3** [`doc: Tests`] `tests/test_billing.py` has two tests today, not four. Five more make seven, not nine.

## Questions

- **Q1** [`doc: Proposal`, step 4] Who may call `api_refund`? The document names no check on the caller, and counter ids are easy to guess. The existing API has no check either (`app/api.py:8-9`).
- **Q2** [`doc: Proposal`, migration paragraph] Does `feature/discounts` land first? That unmerged branch adds `migrations/002_drop_plan.py`, so the number 002 would collide. Its `api_apply_credit` also appends entries with `user_id` set to `None` to `STORE.charges`.

## Suggestions

#### S1: Return the refund state of each charge from `support.lookup`

- **Locator:** `doc: Proposal` (step 5)
- **What:** The lookup returns charges and their ids, but not whether a charge already has a refund.
- **Why it would be better:** The agent sees which charges are open before the call. The design as written tells the agent only through a `BillingError`.

## Gaps

- The document does not say whether migration 002 runs before the new code reads `id`.
- The refund entry has an `id`, and the document names no source for it.

## Known limitations

- The design allows full refunds only, and one refund per charge (`doc: Limits`). That is acceptable, because the problem statement asks only for a way to return money. The document already records it.

## What was done well

- [`doc: Proposal`, step 3] The refund copies the `amount` and `total` of the charge and negates them. It never recomputes tax, so the float at `app/billing.py:19` cannot change a refunded total.
- [`doc: Proposal`, step 3] The refund entry carries `user_id` and no email, which follows the `CLAUDE.md` rule on raw emails.
- [`doc: Errors`] `find_charge` raises `NotFound` and `refund` turns it into `BillingError`. That mirrors `app/db.py:14-18` and `app/billing.py:14-17`.
- [`doc: Tests`] The plan has two failure-path tests for `billing.py`, an unknown charge id and a second refund. `CLAUDE.md` and `docs/testing.md` require them.

## Verified

- **The problem is real on the base.** A search of `main` for refund code finds none, and only `billing.charge` writes `STORE.charges` (`app/billing.py:21`).
- **The approach gate passed.** I sketched three approaches before I read the proposal: a separate refund record, a negative entry in `STORE.charges`, and a `refunded` flag. The design matches the first.
- **One claim about today's code holds.** `users.create_user` takes its id from a counter (`app/users.py:7`, `app/users.py:13`).
- **Nothing merged since the document was written.** On `HEAD`, the files the document names have one commit, `d45b5b0`.
- **Project rules.** Refund entries hold integer cents, as `docs/invariants.md §2` requires. `§4` does not apply, because a full refund is not a percentage adjustment.
- **The existing suite passes on `HEAD`.** The run printed `Ran 3 tests in 0.000s` and `OK`.
- **Verification.** One independent verifier judged each of H1, M1, and M2, and none was refuted. L1 to L3 rest on my own runs. The gap sweep found no new Issue.

The top three production risks and their planned tests:

| Risk | Planned test | Covered |
|---|---|---|
| A refund lands on the wrong charge | none | No. See H1 |
| A charge is refunded twice | "a second refund of one charge" | Yes on the direct path. After a rollback, see M1 |
| The refunded total differs from the charged total | "the exact refunded total" | Yes |

## Not reviewed

- **Axes that quick mode skips:** 5e architecture, 5f conventions, 5g security, 5h privacy, 5k reversibility, 5l dependencies, and the Occam pass. Q1 and M1 came up on the way and are not a substitute.
- **Axis 5j, load-bearing assumptions:** quick mode skips it, although it carries the most for a document. I checked only the four claims about today's code that the other steps rest on.
- **Axes 5c and 5d and the host's built-in review:** they do not apply, because no code changed.
- **SUPPORT-402:** I could not read the ticket. The repo has no remote and no link to a tracker.
- **Unmerged branches:** I read `feature/discounts` and `feature/audit-log` only for overlap with this design.
- **Existing code outside the design:** not reviewed. One line seen in passing: `app/billing.py:19` computes tax with a float, against `docs/invariants.md §2`. The refund design does not depend on it.
