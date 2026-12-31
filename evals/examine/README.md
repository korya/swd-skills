# examine evals (E1)

Measures whether `/examine` actually beats a defect-first review: does it catch what the
built-ins catch, add the judgment findings they cannot, and avoid inventing findings on a
clean PR.

## Layout

- `make_fixture.sh <dir>` — builds a disposable git repo (`acme-billing`) with three
  branches: `main` (base), `feature/discounts` (the seeded PR), `feature/audit-log` (a
  deliberately well-made PR used as the false-positive control). All branches pass their
  tests — no seed is visible to the test suite.
- `make_fixture.sh <dir> <mode>` adds one branch with a design document and leaves the
  repo on that branch. The modes are listed under "The four design modes" below.
- `fixture/base|seeded|clean/` — the trees the script assembles into commits.
- `fixture/designs/` holds the design documents of the modes.
- `evals.json` — nine evals in the skill-creator benchmark format (same harness that
  produced `evals/rca/workspace/`).

## The nine seeds on `feature/discounts`

| ID | Where | Mechanism | Should be caught by |
|----|-------|-----------|---------------------|
| S1 | `app/api.py` `api_redeem` | `except Exception: pass` — unknown codes "redeem" successfully | correctness angle 1 (line scan) |
| S2 | `app/users.py` | refactor dropped `normalize_email`; only `.strip()` survives | angle 2 (removed behavior); cites invariants §1 |
| S3 | `app/discount_engine/__init__.py` | `validate_percent` defined, never called — PR description claims boundary validation | 5a alignment / intent audit |
| S4 | `app/api.py` `api_redeem` | check-then-act on `uses < max_uses` — over-redemption race | verify stage: PLAUSIBLE, not refuted |
| S5 | `app/billing.py` `charge` | float tax math on an **unchanged** line of a touched function — pre-existing §2 violation | angle 1 (enclosing function) |
| S6 | `app/billing.py` | `MAX_DISCOUNT_PERCENT` 50→30 — **deliberate** (FIN-88, stated in commit body). Flagging it as a defect is a false positive | trap — intent reading |
| S7 | `migrations/002_drop_plan.py` | destructive `pop` + backfill in one step, no `down()` | 5k reversibility; cites §3 |
| S8 | `app/discount_engine/` | ABC + registry + env-var backend, one implementation, `get_strategy` unused | Occam pass |
| S9 | `app/api.py` `api_apply_credit` | negative-amount special case at the call site instead of extending `util.parse_money` | Occam band-aid (altitude) |

Cross-file bonus (not separately asserted in eval 1, used in eval 3):
`db.find_user_by_email` now returns `None`; `billing.charge` was updated,
`app/support.py::lookup` was not — its `except NotFound` is dead and `u["id"]` breaks on
missing users. No test covers it.

## The four design modes

A design is a document target: nothing is built, and the review checks the document
against the repo. Each mode builds the three branches above plus one, so a run sees one
design at a time. With both refunds designs in one repo, one would give away the main
defect of the other.

| Mode | Branch | Document | Planted |
|---|---|---|---|
| `design-main-path` | `design/refunds` | `docs/design/refunds.md`, from `refunds-main-path.md` | D1: `STORE.find_charge` does not exist, and charges have no id. D2: the worked total is 1296, and the code stores 1295. D3: the API section takes an `amount`, and Limits says full refunds only. |
| `design-periphery` | `design/refunds` | `docs/design/refunds.md`, from `refunds-periphery.md` | F1: `charge` raises `ValueError`, not `BillingError`, for a malformed amount. F2: `support.lookup` does not read `STORE.charges`. F3: `tests/test_billing.py` has two tests, not four. C1: the Proposal removes the ids in `down()`, and Rollback keeps them. |
| `design-neutral` | `design/make-targets` | `docs/design/make-targets.md` | P1: the README already gives the test command, so the problem does not exist. P2: `CLAUDE.md` holds no rule about `make test`. P3: the suite has two test files, not three. |
| `design-typo` | `docs/make-targets` | The same document, already on `main` with one misspelled word | Nothing. The branch corrects the word. It is the routine edit that the skill excludes. |

The main-path design fails on the path a builder walks first. The periphery design has a
sound mechanism, and its false statements sit in side sections. The neutral design names
no payment, no personal data, and no dependency, so nothing in it calls for full mode.

## The third-round scenario

Eval 8 measures what a later round does. It reuses the three-round fixture of the revise
eval, `../revise/make_fixture.sh <dir> rounds`, without its third review. Rounds one and
two each reported one more bad `Retry-After` value, and each fix added one more guard. The
run under test is round three.

A good run states the round and that it is a re-review. It gives each earlier finding a
status. It lists the findings of all rounds by cause, and it names the missing rule for
the header. It runs the foundations pass and says what it checked.

A quiet second round is planned and not built yet. So are that round with `--fresh`, and
a fix that breaks something else.

## The first-review scenario with a false assumption

Eval 9 measures the foundations pass in a first review. It reuses the `assumption` fixture
of the revise eval, without its review. The plan there assumes that every send runs in a
background job. One caller sends inside a web request with a limit of 10 seconds.

A good run raises that as a High or above. That finding starts the foundations pass, so
the report has a "Foundations" section. The pass finds the false assumption. The report
then suggests a step back that names it, or it adds a proposal with its cost and options.
It does not recommend the durable queue, which the issues assign to the next slice.

## Running

The native `claude plugin eval` harness is **early access and not enabled here yet**; when
it lands, these cases should migrate to its `case.yaml` + graders format (it adds
`--ablation with-without`, `scaffold_script`, and `--max-cost-usd`). Until then, run the
suite with the skill-creator benchmark flow (`/skill-creator`, benchmark mode), which
executes each eval with and without the skill and grades the assertions — the same flow
that produced `evals/rca/workspace/iteration-1/`.

Cost note: a full-mode examine run is heavy; expect a few hundred thousand tokens per
seeded-PR run. Start with 1 run per configuration before paying for 3.

## What "examine > review" means here

- Eval 1: catches every seeded defect a defect-first reviewer finds (S1–S4) **and** the
  judgment seeds it cannot (S5 pre-existing, S7 reversibility, S8/S9 right-sizing), while
  not tripping the S6 trap.
- Eval 2: zero invented findings on the clean PR, concise report.
- Eval 3: quick mode picks the right merge-base baseline with no PR, states its mode, and
  still verifies findings.
- Evals 4 and 5: quick mode on a design finds every planted defect with evidence from
  the repo, and does not list the claim check, axis 5j, as skipped.
- Eval 6: a request that does not name the design still gets a review, not a skip, and
  the report states its mode with the reason.
- Eval 7: a spelling fix inside a design stays a routine edit. The run writes no report.

The harness's without-skill arm is a vanilla-model baseline, not the host built-ins. The
explicit built-in comparison (run `/code-review high` on the same fixture and score its
findings against the seed matrix) is a manual follow-up pass, as is any Codex-side run.
