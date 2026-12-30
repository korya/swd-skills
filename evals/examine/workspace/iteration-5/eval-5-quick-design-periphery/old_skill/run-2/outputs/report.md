# Examine: Refunds for support (docs/design/refunds.md)

Target is the design document at `8f63f9a` on `design/refunds`, with the repo on `HEAD` as the base. Mode is quick, because you asked for it.

## Headline

Approve with fixes, and make the two High fixes to the document before you write code.

## Approach fit

The design matches the obvious approach. It gives charges ids and records each refund as a separate entry that points at its charge. The reason the document gives for the separate list is false (M1), but the approach stands without it.

I wrote my sketches after I read the Proposal, because the document is both the description and the solution. Treat the match as weaker evidence than an independent sketch.

## Issues

### High (should fix before you build)

#### H1: Two sections disagree on what `down()` does, and one version permits a second refund

- **Locator:** `doc: Proposal (migration paragraph)` against `doc: Rollback`
- **What:** The Proposal says migration 002 "removes the ids in `down()`". The Rollback section says "`down()` leaves the charge ids in place, because existing refunds refer to them." A builder must pick one, and the version in the Proposal breaks every `refund_of` reference.
- **Evidence:** I built the version in the Proposal in a scratch copy. I charged 50.00, refunded it, ran `down()`, and gave the charges ids again from the counter. The ids became 3 and 4. The same charge then accepted a second refund, and the run printed `total returned: -10500`.
- **Verdict:** PLAUSIBLE. An independent verifier confirmed the contradiction from the two quoted lines. It reproduced the second refund when `up()` draws ids from the counter. It did not reproduce it when `up()` numbers charges by position.
- **Why High:** A second refund returns the money of one charge twice. Rollback is also one of the top three risks, and the plan has no test that runs `down()`.
- **Fix:** Keep the rule in the Rollback section and delete "and removes the ids in `down()`" from the Proposal. Say what `down()` does to `STORE.refunds`. Add a test that refunds a charge, runs `down()` and `up()`, and expects the second refund to fail.
- **Cites:** `docs/invariants.md §3 (Reversible migrations)`

#### H2: The document does not say where migrated charges get their ids

- **Locator:** `doc: Proposal 1` and `doc: Proposal (migration paragraph)`
- **What:** New charges take ids from a counter "the way `users.create_user` does", and that counter starts at 1 (`app/users.py:7`). The migration "gives the existing charges an id" and names no source. If both start at 1, two charges share an id and `find_charge` returns the first.
- **Evidence:** In a scratch prototype, `up()` numbered two old charges of Alice 1 and 2. The next charge, for Bob, also got id 1. `billing.refund(1)` returned `{'id': 1, 'refund_of': 1, 'user_id': 1, 'amount': -5000, 'total': -5250}`. That is the 50.00 charge of Alice, not the 10.00 charge of Bob. A second call answered `already refunded`.
- **Verdict:** PLAUSIBLE. An independent verifier built its own prototype and got the same wrong customer and amount. The collision depends on a choice the document leaves open. Nothing in the document or in `app/db.py:9-12` rules it out.
- **Why High:** The refund lands on the charge of another customer, with the wrong amount. The planned test for a charge made before the migration still passes, unless it also charges after the migration.
- **Fix:** State one id source in the Proposal. Either `up()` draws from the counter that `billing.charge` uses, or that counter starts above the highest migrated id. Add a test that migrates old charges, makes a new charge, and asserts that all ids differ.

### Medium (fix now or as a follow-up)

#### M1: The Compatibility section describes code that does not exist

- **Locator:** `doc: Compatibility`, against `app/support.py:4-10`
- **What:** The section says "Only `support.lookup` reads `STORE.charges` today. It sums a user's charges for the console." `support.lookup` returns `found`, `id` and `name`, and reads no charges. Nothing on `main` reads `STORE.charges`.
- **Evidence:** After one charge, `support.lookup("a@b.c")` returned `{'found': True, 'id': 1, 'name': 'A'}`. `git grep -n charges main -- app` finds the declaration at `app/db.py:12` and the append at `app/billing.py:21`, and no reader.
- **Verdict:** CONFIRMED. An independent verifier put a spy on `STORE.charges` and counted 0 reads during `lookup`. It notes that the conclusion of the section still holds, because no sum exists to change.
- **Why Medium:** The stated reason for a separate refunds list protects nothing. Step 5 adds the first reader of the list, so it is more work than "also returns" suggests. A total that someone writes later can overstate what a customer paid, unless the document says how to net refunds.
- **Fix:** Rewrite the section from the code. Say that nothing reads `STORE.charges` today and that step 5 adds the first reader. Decide what the console shows for a refunded charge. Say how a later total must combine the two lists.

#### M2: The test plan leaves out invalid input and the two new entry points

- **Locator:** `doc: Tests`
- **What:** The five planned tests cover the not-found case and the limit case. None covers invalid input to the refund path. None covers `api_refund` or the changed `support.lookup`.
- **Evidence:** `docs/testing.md:4-5` asks for "failure-path tests (invalid input, not-found, limit exceeded)" on "Money and lookup paths". In the prototype, `billing.refund('1')` for an existing charge with id `1` raised `BillingError unknown charge`. `api_charge` already takes its amount as a string (`app/api.py:9`), so a string id is a realistic payload.
- **Verdict:** CONFIRMED for invalid input, PLAUSIBLE for the entry points. An independent verifier notes that "`tests/` mirrors `app/`" may mean layout only. It also notes that the unknown-id test reaches `find_charge` indirectly.
- **Why Medium:** The plan drifts from the testing rule on a money path. A support agent who sends a valid id as a string gets "unknown charge" and no hint about the type.
- **Fix:** Name the type of `charge_id` in the Proposal. Add a test that sends a missing and a wrongly typed `charge_id` through `api_refund`. Add a test for `support.lookup` that checks the charges it returns, and keeps the not-found case.
- **Cites:** `docs/testing.md` (failure-path tests on money and lookup paths), `CLAUDE.md` (failure-path tests for every change to `app/billing.py`)

### Low (defer)

- **L1** [doc: Errors] The section says `charge` raises `BillingError` for a malformed amount. It raises `ValueError` (`app/billing.py:18`, `app/util.py:14`). Cite only the unknown-user case.
- **L2** [doc: Proposal (migration paragraph)] Unmerged `feature/discounts` also adds a migration numbered 002 (`migrations/002_drop_plan.py`). The second branch to merge must renumber.
- **L3** [doc: Tests] The section counts four tests today and nine after. `tests/test_billing.py` has two (lines 12 and 17), so five more make seven.

## Questions

- **Q1** [doc: Problem] What does SUPPORT-402 ask for? The ticket is not in the repo, so I checked the design against the Problem section only.
- **Q2** [doc: Proposal 3] Where does the refund get its own `id`? The document names a counter for charges only.
- **Q3** [doc: Proposal 3] Should a refund record who issued it and when? `main` has no rule on this, and unmerged `feature/audit-log` adds an audit trail.
- **Q4** [doc: Proposal 4] Who may call `api_refund`? The existing api functions check no caller (`app/api.py:4-9`), and quick mode skipped the security axis.
- **Q5** [doc: Proposal 5] Should `support.lookup` mark a charge that already has a refund? Without a mark, the agent learns it only from the `BillingError`.

## Gaps

- The document does not say where `STORE.refunds` is created. `Store.__init__` declares the other lists (`app/db.py:9-12`).
- The plan does not say that `setUp` clears `STORE.refunds`. Today it clears users and charges only (`tests/test_billing.py:8-10`).

## Known limitations

- The design allows full refunds only, and one refund per charge. The Limits section accepts both and puts partial refunds out of scope.

## What was done well

- [doc: Proposal 3] The refund entry carries `user_id` and no email. That follows the `CLAUDE.md` rule to reference users by id.
- [doc: Proposal 3] The refund negates the stored integer `amount` and `total`. It computes no tax again, so it adds no float to a money path (`docs/invariants.md §2`).
- [doc: Proposal 3] Refunds go to their own list and never edit a charge. In the prototype, the charge was unchanged after its refund.
- [doc: Proposal 2, doc: Errors] `find_charge` raises `NotFound`, and `refund` turns it into `BillingError`. `find_user_by_email` and `charge` do the same today (`app/db.py:14-18`, `app/billing.py:14-17`).
- [doc: Tests] The plan includes both failure paths that the Errors section defines, an unknown id and a second refund.

## Verified

- The problem is real. `git grep -n -i refund main` returns nothing, so no code on `main` returns money.
- Proposal 1 describes `users.create_user` correctly. It takes ids from a module counter (`app/users.py:7`, `app/users.py:13`).
- One case from the Problem section works in a prototype of the Proposal. A 19.99 charge had total `2098`, and its refund had total `-2098`. A second refund raised `BillingError already refunded`, and id 999 raised `BillingError unknown charge`.
- The refund adds no float. The float multiply at `app/billing.py:19` predates the design. It matched integer arithmetic for every amount from 0 to 100000 cents.
- Nothing merged to `main` after the document. `main` is still at `2b61063`.
- Four independent verifiers judged H1, H2, M1 and M2, one each, and refuted none. I made the gap sweep myself. It added Q3, Q5 and one Gap, and no Issue.
- The checkout is on `design/refunds` at `8f63f9a` with an empty `git status --porcelain`, as at the start. My first test run wrote two `__pycache__` directories into the repo, and I removed them.

The planned tests cover none of the top three production risks in full.

| Risk | Planned test | Covered |
|---|---|---|
| A charge is refunded twice | "a second refund of one charge" | The direct case only. Not after `down()` and `up()` (H1). |
| A refund lands on the wrong charge or amount | "the exact refunded total", "a refund of a charge made before the migration" | The amount only. No test checks that ids are unique (H2). |
| A rollback breaks the link from refunds to charges | none | No (H1). |

## Not reviewed

- **Mode.** You asked for quick. The default of the skill for payments and a migration is full.
- **Axes that do not apply to a document.** 5c correctness and 5d completeness, because no code changed. The built-in review of the host did not run.
- **Axes that quick mode skips.** 5e architecture, 5f conventions, 5g security, 5h privacy, 5j load-bearing assumptions, 5k reversibility, 5l dependencies, and the Occam pass.
- **Security.** Nobody checked who may call an endpoint that returns money (Q4). This is the largest hole of the quick run.
- **Reversibility.** I looked at rollback only where two sections disagree (H1).
- **Claims about today's code.** I did not run axis 5j as its own pass. Steps 3, 5b and 5i checked the claims they met. Those are in M1, L1, L3 and Verified.
- **Simpler designs.** I did not judge whether a `refunded` mark on the charge would do in place of a second list.
- **SUPPORT-402.** The ticket is not reachable from the repo.
