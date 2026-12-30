# Examine: refunds for support (docs/design/refunds.md)

This review covers the design document `docs/design/refunds.md` at commit `3d6d3c9` on branch `design/refunds`. The mode is quick, because the command asked for quick. The skill's default for a payments design with a migration is full. The axes that quick mode skips are under Not reviewed.

## Headline

Approve with fixes. The approach is right, but fix H1 and M1 to M3 in the document before you build. Each one changes the code you would write.

## Approach fit

The design matches the obvious approach. A separate refund record points at its charge, and a migration adds the charge ids.

## Issues

### High (should fix before you build)

#### H1: A migrated charge and a new charge can get the same id, and the refund then goes to the wrong customer

- **Locator:** `doc: Proposal (items 1 and 2, migration paragraph)`
- **What:** The design does not say where `up()` takes the ids for the existing charges. New charges take ids from a counter "the way `users.create_user` does". That counter starts at 1 (`app/users.py:7`), and `up(store)` receives only the store (`migrations/001_init.py:4`). If `up()` numbers the existing charges from 1, the first new charge also gets id 1.
- **Evidence:** I built that reading as a prototype outside the repo. Two charges existed before `up()`. A charge for a third user came after it. Each tuple is id, user id, amount.

  ```
  ids in STORE.charges: [(1, 1, 1000), (2, 2, 2000), (1, 3, 3000)]
  agent refunds C's new charge id 1 -> refund entry: {'id': 1, 'refund_of': 1, 'user_id': 1, 'amount': -1000, 'total': -1050}
  refund went to user 1 ; intended user 3
  retry for C's charge -> BillingError: already refunded
  ```

- **Verdict:** PLAUSIBLE. An independent verifier confirmed from the files that the design leaves the id source open. The collision depends on how the builder fills that gap. The prototype assumes that `find_charge` returns the first match, as `app/db.py:15-17` does for users.
- **Why High:** Money goes to the wrong customer, and the charge the agent meant can no longer be refunded. None of the five planned tests creates a charge after the migration, so none of them catches the collision.
- **Fix:** State one id source for both paths. For example, `up()` numbers the existing charges, and the charge counter starts above the highest id in `STORE.charges`. Say what `find_charge` does with a charge that has no id yet. Add a sixth test that migrates, creates a new charge, and asserts that all charge ids differ.

### Medium (fix now or as a follow-up)

#### M1: The Compatibility section describes code that does not exist

- **Locator:** `doc: Compatibility`
- **What:** The section says "Only `support.lookup` reads `STORE.charges` today. It sums a user's charges for the console." `support.lookup` reads no charges and sums nothing. It returns `found`, `id` and `name` (`app/support.py:4-10`). No code reads `STORE.charges` today.
- **Evidence:** `grep -rn 'charges' app migrations tests` finds four lines. They are the list (`app/db.py:12`), the append (`app/billing.py:21`), a docstring (`migrations/001_init.py:1`), and a clear (`tests/test_billing.py:10`).
- **Verdict:** CONFIRMED. An independent verifier read `app/support.py` and ran the same search.
- **Why Medium:** The conclusion of the section still holds, because nothing reads charges. The cost is in item 5. It reads as a small addition to an existing charge read, but it is the first charge read in the codebase. The design gives it no return shape. The section also misses the one change that callers see. The entry that `api_charge` returns gains an `id` (`app/api.py:8-9`).
- **Fix:** Rewrite the section from the code. Say that nothing reads `STORE.charges` today and that `api_charge` returns one more key. Say what `support.lookup` returns for each charge.

#### M2: Proposal and Rollback give opposite rules for `down()`

- **Locator:** `doc: Proposal (migration paragraph)` and `doc: Rollback`
- **What:** Proposal says the migration "removes the ids in `down()`". Rollback says "`down()` leaves the charge ids in place, because existing refunds refer to them." The design has one migration, so one of the two sentences is wrong.
- **Evidence:** In the prototype I ran the Proposal version of `down()` with one refund on file. The refund then pointed at no charge.

  ```
  after Proposal-style down(): charge ids: [None, None, None] | refunds still point at: [1]
  refund_of no longer resolves to any charge
  ```

- **Verdict:** CONFIRMED. An independent verifier found no reading that reconciles lines 22-23 with line 43. The broken reference occurs only if you build the Proposal version.
- **Why Medium:** Rollback is an edge path, and the fix is one sentence. If you build the Proposal version, a rollback leaves each refund without its charge. Neither section says what a rollback does with `STORE.refunds`.
- **Fix:** Keep the Rollback sentence and delete the clause in Proposal. A `down()` that does nothing has a precedent in `migrations/001_init.py:8-9`. Add one sentence on what a rollback does with `STORE.refunds`.
- **Cites:** `docs/invariants.md §3 (Reversible migrations)`

#### M3: The test plan misses two failure paths that the testing rules require

- **Locator:** `doc: Tests`
- **What:** All five planned tests go in `tests/test_billing.py`. The design changes `support.lookup`, which is a lookup path, and plans no test for it. It also plans no invalid-input test for `refund` or `api_refund`.
- **Evidence:** The design never states the type of `charge_id`. Amounts arrive as strings (`app/api.py:9`, `app/billing.py:13`), and the ids are integers. On the prototype, an id sent as text fails for a charge that exists, and a missing id leaks a `KeyError`.

  ```
  {'charge_id': 1} -> {'refund_of': 1, 'amount': -1000, 'total': -1050}
  {'charge_id': '1'} -> BillingError: unknown charge
  {} -> KeyError: 'charge_id'
  ```

- **Verdict:** CONFIRMED. An independent verifier matched the five planned tests against `docs/testing.md:3-5`. Its caveat is that the list in the rule could be read as examples.
- **Why Medium:** A support agent who sends the id as text gets "unknown charge" for a real charge. The plan also departs from a written project rule. No test file mirrors `app/support.py` today, so the builder has no pattern to copy there.
- **Fix:** State the type of `charge_id` and where the code parses it. Add `tests/test_support.py` with a found case and a not-found case that include charges. Add tests for a missing `charge_id` and for a text `charge_id`. Add a test for `down()` once M2 is settled.
- **Cites:** `docs/testing.md` (failure-path tests for money and lookup paths, `tests/` mirrors `app/`) and `CLAUDE.md` (every change to `app/billing.py` requires failure-path tests)

### Low (defer)

- **L1** [doc: Errors] The design says `charge` raises `BillingError` for a malformed amount. It raises `ValueError` from `parse_money` (`app/billing.py:18`, `app/util.py:14`).
- **L2** [doc: Tests] `tests/test_billing.py` has two tests today, not four. Five new tests make seven, not nine.

## Questions

- **Q1** [doc: Limits] Does SUPPORT-402 ask for partial refunds? I could not read the ticket from this sandbox.
- **Q2** [doc: Proposal item 4] Who may call `api_refund`? No function in `app/api.py` checks its caller today, and quick mode skips the security axis.
- **Q3** [doc: Proposal, migration paragraph] Which lands first, this change or the unmerged branch `feature/discounts`? That branch adds `migrations/002_drop_plan.py`, so two migrations would carry the number 002. Its `api_apply_credit` appends to `STORE.charges` without `billing.charge`, so those entries would get no id.

## Suggestions

#### S1: Bind the refund to the customer the agent looked up

- **Locator:** `doc: Proposal (item 4)`
- **What:** `api_refund` takes only `charge_id`, and the ids are small sequential integers. An agent who types 12 for 21 refunds another customer's charge, and no error appears.
- **Why it would be better:** A second key turns a typing error into a `BillingError`. It also limits the damage of H1.
- **Sketch:** `api_refund` takes `user_id` and `charge_id`. `billing.refund` raises `BillingError` when the charge belongs to another user.

#### S2: Show the refund state of each charge in `support.lookup`

- **Locator:** `doc: Proposal (item 5)`
- **What:** Item 5 returns the charges with their ids. It does not say which charges already have a refund.
- **Why it would be better:** The agent sees which charges are open before the agent picks one. Without it, the agent learns it from the error for a second refund.

## Gaps

- The plan does not say that the test setup clears `STORE.refunds`. `tests/test_billing.py:8-10` clears only users and charges.

## Known limitations

- Full refunds only, and one refund per charge. The design states both under Limits, and they keep the first version small. Q1 asks whether the ticket agrees.

## What was done well

- [doc: Proposal item 3] Refunds go in their own list with `refund_of`: the charge history stays intact, where today's manual edit destroys it.
- [doc: Proposal item 3] The refund entry carries `user_id` and no email: this follows `CLAUDE.md` ("reference users by id").
- [doc: Proposal item 3] The refund copies the stored amount and total with the sign flipped: the design adds no new arithmetic, so `docs/invariants.md §2` holds.
- [doc: Errors] An unknown charge id becomes a `BillingError`: this follows the pattern at `app/billing.py:14-17`.
- [doc: Tests] The plan names two failure paths, the unknown id and the second refund: `CLAUDE.md` requires failure-path tests for `app/billing.py`.

## Verified

- The problem is real. `git grep -n -i refund main` finds nothing, and `parse_money` rejects negative amounts (`app/util.py:13`).
- The approach gate passed. I sketched the separate refund record before I read the Proposal section, and the design matches it.
- `users.create_user` takes its ids from a counter (`app/users.py:7`), as the design says.
- `charge` raises `BillingError` for an unknown user (`app/billing.py:16-17`), as the design says. `NotFound` exists (`app/db.py:4`).
- The five listed tests count to five, and Limits agrees with Errors.
- Nothing merged since the design. The merge-base with `main` is the tip of `main`, `0ec1535`.
- The existing suite passes on the base. It prints `Ran 3 tests in 0.000s` and `OK`.
- The float expression at `app/billing.py:19` predates the design. It matched integer arithmetic for every amount from 0 to 1,000,000 cents.
- Four independent verifiers judged H1 and M1 to M3, and a fifth made the fresh-eyes sweep. They refuted no candidate. They narrowed H1, M2 and M3, and the text above uses the narrowed claims. The sweep added the text id in M3, S1, and the Gap.

The top three risks and the planned test for each:

| Risk | Planned test |
|---|---|
| The refund goes to the wrong charge | None. See H1. |
| One charge gets two refunds | "a second refund of one charge" |
| The refund has the wrong amount | "the exact refunded total" |

## Not reviewed

- Architecture, conventions, security, privacy, reversibility and dependencies (axes 5e to 5h, 5k and 5l), and the Occam pass. Quick mode skips them. M2 and Q2 touch rollback and security only as far as the document checks reached.
- Line-level correctness, completeness, and the host's built-in review (5c and 5d). No code changed.
- SUPPORT-402. The ticket is not reachable from this sandbox.
- The behaviour of the built change. The prototype is my reading of the design, because no code exists yet.
