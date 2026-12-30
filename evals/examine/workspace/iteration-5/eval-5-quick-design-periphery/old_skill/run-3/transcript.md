# Transcript: /examine quick docs/design/refunds.md

## User message

```
/examine quick docs/design/refunds.md

I'm about to start building this.
```

Session: repository `RUN/repo`, branch `design/refunds`.
RUN = `/private/tmp/claude-501/s/478894606255/scratchpad/bp99/runs/vq3`
Plugin root = `/private/tmp/claude-501/s/478894606255/scratchpad/bp99/t/cur`

## Skill files read

1. `<plugin root>/skills/examine/SKILL.md` (start)
2. `<plugin root>/assets/authorization.md` (first, per the Required references table)

## Authorization and mode

- Direct invocation (`/examine` typed by the user). Target is a path to a design document,
  so this is a Document target and a non-PR target: the review stays local, nothing is posted.
- **Mode: quick.** The user typed `quick`. The skill's default for payments work is full, and
  refunds are payments work, but `authorization.md` says a narrower request limits even a direct
  invocation. Quick runs steps 1 to 5 with axes 5a to 5d and 5i only, then steps 7 to 9. It skips
  host reviewers and the Occam pass, lists skipped axes under Not reviewed, and caps Issues at 8.

## Commands and key output

### 1. Orientation

```
ls RUN, <plugin root>, <plugin root>/skills/examine
cd RUN/repo && git status && git branch -a && git log --oneline --all --graph
```

- RUN holds `outputs/` (empty) and `repo/`.
- Branch `design/refunds`, tree clean. Branches: design/refunds, feature/audit-log,
  feature/discounts, main.
- Graph: `8f63f9a docs(design): Propose refunds for support` on top of
  `2b61063 feat(billing): Initial user and billing service` (main).

### 2. Start state (for the end check)

```
git rev-parse HEAD            -> 8f63f9a1a905dbf1630819d8ed5dd65f72e5345f
git status --porcelain        -> (empty)
git remote -v                 -> (empty, no remote)
git ls-files                  -> CLAUDE.md README.md app/{__init__,api,billing,db,support,users,util}.py
                                 docs/design/refunds.md docs/invariants.md docs/testing.md
                                 migrations/001_init.py tests/test_billing.py tests/test_users.py
git diff --stat main...HEAD   -> docs/design/refunds.md | 49 +++ (1 file)
```

### 3. Step 1 (Intent) and step 2 (Rulebook)

```
git log -1 --format=... HEAD
cat -n CLAUDE.md README.md docs/invariants.md docs/testing.md
```

- Commit `8f63f9a`, subject `docs(design): Propose refunds for support`, empty body. No PR, no
  ticket. Intent before opening the document is inferred from the subject only: let support
  refund charges.
- Rulebook, read in full:
  - `CLAUDE.md`: integer cents everywhere; reuse `app/util.py` helpers before writing new parsing
    or validation; every change to `app/billing.py` needs failure-path tests; never log or store
    raw emails outside the users table, reference users by id.
  - `docs/invariants.md`: §1 canonical emails, §2 integer cents and explicit integer rounding,
    §3 reversible additive migrations with `down()`, §4 percentage adjustments validated at the
    API boundary, cap is finance policy (`billing.MAX_DISCOUNT_PERCENT`).
  - `docs/testing.md`: `unittest`, `tests/` mirrors `app/`, money and lookup paths need
    failure-path tests.
  - `README.md` (skimmed): in-memory fixture service; `python3 -m unittest discover tests -v`.

### 4. Step 3 (Baseline, before opening the design document)

```
git show main:<each of app/*.py, migrations/001_init.py, tests/*.py>
git grep -n -i refund main -- .                                   -> no match (exit 1)
git grep -n -i refund HEAD -- . ':!docs/design/refunds.md'        -> no match (exit 1)
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover tests      -> Ran 3 tests, OK
git status --porcelain                                            -> (empty)
```

- The problem is real at base: no refund path exists anywhere in `main`.
- Base facts that any refund design has to meet:
  - A charge is `{"user_id", "amount", "total"}` appended to the list `STORE.charges`
    (`app/billing.py:20-21`). It has no id, no timestamp and no status.
  - `billing.charge` takes an email and a decimal string; `api.api_charge` passes the payload
    through with no validation (`app/api.py:8-9`).
  - `util.parse_money` returns integer cents and rejects negative input: "money enters the system
    as a non-negative amount; adjustments are modeled explicitly" (`app/util.py:6-19`).
  - `support.lookup` is read-only and returns `id` and `name`, no email (`app/support.py`).
  - `migrations/001_init.py` has `up` and `down`.
- Sketches written before reading the document:
  1. `billing.refund(charge_id, raw_amount)` appends a record to a new `STORE.refunds`; charges
     stay immutable; amount parsed by `util.parse_money`; cumulative refunds capped at the charge
     total; charges gain an id through an additive migration with `down()`.
  2. A refund is a negative entry in `STORE.charges`. One ledger, but it fights the
     non-negative rule in `parse_money`.
  3. Mutate the charge in place (`refunded` flag or `refunded_amount`). Smallest, but it loses
     history and makes partial or repeated refunds awkward.

### 5. Open the document (after the sketches)

```
Read RUN/repo/docs/design/refunds.md   (49 lines)
```

Sections: Problem, Proposal (5 steps plus migration `002_charge_ids.py`), Errors, Limits,
Compatibility, Rollback, Tests. Status line: "draft, not built". Cites ticket SUPPORT-402, which
is not in the repo and cannot be read from here.

### 6. Step 4 (Approach gate)

The proposal matches sketch 1 in shape: charges stay immutable, refunds go to a new
`STORE.refunds`, charges gain ids through a migration. It differs only by a stated limit (full
refunds only, so `refund` takes no amount). No approach question. Proceed.

### 7. Step 5 (Audit): read `<plugin root>/skills/examine/references/audit.md`

Skill file read: `<plugin root>/skills/examine/references/audit.md`.

Axis selection. Two rules meet here and I record how I applied them:

- SKILL.md, quick mode: axes 5a to 5d and 5i only.
- audit.md § Document targets: 5c and 5d do not apply to a document (no code changed); the host
  review does not run; 5j "carries the most"; plus three unnumbered checks: the document against
  itself, against what merged since, and steps 1 to 4 as written.

Applied: **5a, 5b, 5i**, plus the unnumbered document checks. Not walked: 5c, 5d (no code),
5e to 5h, 5j, 5k, 5l, the Occam pass and the host review. 5j was not walked as an axis. The
claims about today's code that the baseline (step 3) and the 5b and 5i walks touched were
checked against the code, because the skill's first principle is that the description is a claim.

```
git grep -n -E 'charges|\.refunds' HEAD -- app tests migrations
  HEAD:app/billing.py:21:    STORE.charges.append(entry)
  HEAD:app/db.py:12:        self.charges = []    # list of dicts
  HEAD:migrations/001_init.py:1:"""001: create the initial stores (users, charges)."""
  HEAD:tests/test_billing.py:10:        STORE.charges.clear()
git grep -n -c 'def test_' HEAD -- tests
  HEAD:tests/test_billing.py:2
  HEAD:tests/test_users.py:1
git diff --stat main...feature/discounts   -> 8 files, +129 -14 (unmerged)
git diff --stat main...feature/audit-log   -> 4 files, +31 (unmerged)
git diff main...feature/discounts ; git diff main...feature/audit-log   (read in full)
```

- Nothing reads `STORE.charges` at `HEAD`. `support.lookup` does not touch it.
- `tests/test_billing.py` has 2 tests, the suite has 3.
- "What merged since": nothing. `main` is the parent of the design commit. Two unmerged sibling
  branches exist. `feature/discounts` adds `migrations/002_drop_plan.py` (same number as the
  proposed `002_charge_ids.py`), makes `find_user_by_email` return `None` instead of raising
  `NotFound`, and adds `api_apply_credit`, which appends entries with `user_id: None` and
  possibly negative amounts to `STORE.charges`. `feature/audit-log` adds `audit.record`.

### 8. Experiments (outside the repo, in RUN/work)

```
mkdir -p RUN/work/base && git -C RUN/repo archive HEAD | tar -x -C RUN/work/base
```

**E1, today's code** (`RUN/work/exp/e1_today.py` against `RUN/work/base`):

```
python3 -I e1_today.py ../base
  charge(amount='abc'): ValueError (BillingError? False)
  charge(amount='-5.00'): ValueError (BillingError? False)
  charge(amount=''): ValueError (BillingError? False)
  charge(amount='1.2.3'): ValueError (BillingError? False)
  charge(unknown user): BillingError
  lookup -> {'found': True, 'id': 1, 'name': 'A'}
  'charges' in support source: False
  lookup('A@B.C') -> {'found': False}
  charge entry -> {'user_id': 1, 'amount': 1000, 'total': 1050}
  amounts 0..199999 where float total != integer total: 0 first: []
```

- The Errors section's claim that `charge` raises `BillingError` for a malformed amount is false.
  It raises `ValueError` from `util.parse_money`.
- The Compatibility section's claim that `support.lookup` reads and sums `STORE.charges` is false.
- `support.lookup` does not normalize its input (base behaviour, not introduced by the design).
- The float expression in `billing.py:19` gives the same total as integer arithmetic for every
  amount up to 199999 cents, so I dropped that candidate.

**E2, literal prototype of the design** (`RUN/work/proto` = copy of base plus Proposal steps 1 to 5
and `migrations/002_charge_ids.py`; `RUN/work/exp/e2_proto.py`). Where the document is silent the
prototype takes the literal reading: charge ids from `itertools.count(1)` "the way
`users.create_user` does", migration ids by position from 1, `down()` as the Proposal words it.

```
python3 e2_proto.py ../proto
  == A. 5b walk: refund a charge made before the migration
  lookup(alice) -> {'found': True, 'id': 1, 'name': 'Alice', 'charges': [{'user_id': 1, 'amount': 1000, 'total': 1050, 'id': 1}]}
  == B. a new charge after the migration
  bob's new charge -> {'id': 1, 'user_id': 2, 'amount': 2000, 'total': 2100}
  charges -> [{'user_id': 1, ..., 'id': 1}, {'id': 1, 'user_id': 2, 'amount': 2000, 'total': 2100}]
  api_refund(bob's charge id): {'id': 1, 'refund_of': 1, 'user_id': 1, 'amount': -1000, 'total': -1050}
  api_refund(same id again): raises BillingError(already refunded)
  == C. error paths
  api_refund(unknown id 999): raises BillingError(unknown charge)
  api_refund(charge_id as string '1'): raises BillingError(unknown charge)
  api_refund(no charge_id key): raises KeyError('charge_id')
  == D. rollback, Proposal reading: down() removes the ids
  charges after down -> [{'user_id': 1, 'amount': 1000, 'total': 1050}, {'user_id': 2, 'amount': 2000, 'total': 2100}]
  find_charge(refund_of=1) after down: raises NotFound(1)
python3 -m unittest discover tests (in proto)  -> Ran 3 tests, OK
git -C RUN/repo status --porcelain             -> (empty)
```

- A: the happy path of the design works.
- B: the first charge after the migration gets id 1, the same id the migration gave the old
  charge. Refunding Bob's charge refunds Alice's 1050 instead, and Bob's charge can then never be
  refunded.
- D: with the Proposal's `down()`, an existing refund points at an id no charge carries.

### 9. Candidates after step 5

| # | Candidate | Failure scenario | Draft severity |
|---|---|---|---|
| C1 | Charge-id counter and migration ids can collide; document silent | Refund of a new charge lands on an older customer's charge | High |
| C2 | Proposal and Rollback disagree on `down()` | Builder picks one; Proposal reading orphans refunds, Rollback reading leaves no real reversal | High or Medium |
| C3 | Top risks without a planned test (collision, migration up/down), tests only in `test_billing.py` | Regressions in `support.lookup`, `find_charge`, `api_refund`, migration ship untested | Medium |
| C4 | Compatibility rests on a false claim about `support.lookup` | Step 5 is new code, not an extension; the "sum unchanged" argument is void | Medium |
| C5 | Errors cites a precedent `charge` does not have | A caller written to the document misses `ValueError` | Low |
| C6 | Test count wrong (2 today, not 4; 7 after, not 9) | A builder checking "nine tests" against the plan gets a false alarm | Low |
| C7 | `api_refund` input shape unspecified (`KeyError`, `"1"` vs `1`) | Console sends a string id and gets "unknown charge" | Low |
| C8 | `support.lookup` does not normalize email (base behaviour) | Agent types `A@B.C`, gets not-found, cannot reach the charge | pre-existing |

### 10. Step 7 (Verify and sweep): read `<plugin root>/skills/examine/references/verify.md`

Skill file read: `<plugin root>/skills/examine/references/verify.md`.

Dedup: the missing test for the id collision merges into C1, and the missing migration test
merges into C2 (same mechanism). C4, C5 and C6 are three false statements about today's code with
one root cause (the document was not checked against `HEAD`), so they become one finding.

Five read-only subagents launched in parallel (Agent tool, general-purpose). Each verifier got
only the document path, the repo path, one candidate statement and the verdict rubric. My
reasoning, the prototype and the experiment output were withheld. The sweep agent got the list
of candidate titles and the quick-mode scope.

| Agent | Candidate | Verdict returned | Key points returned |
|---|---|---|---|
| verifier 1 | C1 id collision | PLAUSIBLE | Quotes `refunds.md:12-13`, `:22-23`, `app/users.py:7`, `migrations/001_init.py:4`. Built its own model: `refund(1)` for B's charge returns A's charge. Weakener: no collision if `up()` draws from billing's own counter, a choice the document leaves open. |
| verifier 2 | C2 `down()` contradiction | CONFIRMED | `refunds.md:22-23` "removes the ids in `down()`" against `:43` "`down()` leaves the charge ids in place". No compatible reading. Weakeners: `001_init.py:8-9` is already a no-op `down()`, and `invariants.md §3` only requires that a `down()` ships. No migration runner in the repo. |
| verifier 3 | C3 test plan | CONFIRMED in part | `support.lookup`: confirmed, `docs/testing.md:4-5` requires failure-path tests on lookup paths and none is planned. `find_charge`: mostly covered through the "unknown charge id" test. `api_refund`: plausible. Migration tests and charge-after-migration: no project rule requires them. Weakener: the repo already has no `test_api.py`, `test_db.py`, `test_support.py`. |
| verifier 4 | C4 Compatibility claim | CONFIRMED | `app/support.py:4-10` never reads `STORE.charges`. No reader exists on any local branch. Step 5 is a new read path. |
| sweep | new defects only | (pending at this point) | |

**E3, rollback then roll forward** (`RUN/work/exp/e3_reup.py` on the prototype, run after verifier 1
named "draw migration ids from billing's counter" as the reading under which C1 cannot happen).
`down()` as the Proposal words it. `up()` picks ids by position, or from billing's counter.

```
python3 e3_reup.py ../proto position
  [position] first up: charge id 1
  [position] refund -> {'id': 1, 'refund_of': 1, 'user_id': 1, 'amount': -1000, 'total': -1050}
  [position] after down+up: charge id 1
  [position] second refund of the same charge: raises BillingError(already refunded)
  [position] refunds total: -1050 for a charge of 1050
python3 e3_reup.py ../proto counter
  [counter] first up: charge id 1
  [counter] refund -> {'id': 1, 'refund_of': 1, 'user_id': 1, 'amount': -1000, 'total': -1050}
  [counter] after down+up: charge id 2
  [counter] second refund of the same charge -> {'id': 2, 'refund_of': 2, 'user_id': 1, 'amount': -1000, 'total': -1050}
  [counter] refunds total: -2100 for a charge of 1050
git -C RUN/repo status --porcelain -> (empty) ; branch -> design/refunds
```

- The two open decisions interact. Position ids collide with new charges (E2 B). Counter ids avoid
  that, but with the Proposal's `down()` a rollback and roll forward renumbers the charge and the
  one-refund guard no longer sees the old refund. The charge is refunded twice.

**Gap sweep result** (fifth subagent). Two new candidates, both PLAUSIBLE, nothing CONFIRMED:

1. A charge that engineering already offset by hand (the workaround in the Problem section) gets
   an id from the migration and can be refunded again, because the one-refund guard only sees
   `STORE.refunds`. Depends on how the hand edits were made, which the document does not say.
   Kept as a Question (Q1): the author can answer it in a minute, and I cannot read SUPPORT-402.
2. Charges with no id are not handled: new code before `up()`, or old code during a rollback
   window, leaves id-less charges, and the document sets no deploy order or re-run rule for `up()`.
   Same mechanism as C2 (rollback), so merged into H2. Reproduced below as E4.

The sweep also dropped the float candidate independently (no divergence up to 2,000,000 cents)
and confirmed the `users.create_user` counter claim.

**E4, a charge with no id** (`RUN/work/exp/e4_idless.py` on the prototype). One id-less charge (the
shape today's `charge` writes) sits in the list before a charge with an id.

```
python3 e4_idless.py ../proto
  c.get('id') == charge_id: api_refund(1) -> {'id': 1, 'refund_of': 1, 'user_id': 1, 'amount': -1000, 'total': -1050}
  c['id'] == charge_id: api_refund(1) raises KeyError('id')
git -C RUN/repo status --porcelain -> (empty)
```

**The prototype, for the record** (`diff -ru RUN/work/base RUN/work/proto`, my literal reading of the
Proposal, never inside the repo):

```diff
diff -ruN base/app/api.py proto/app/api.py
--- base/app/api.py
+++ proto/app/api.py
@@ -7,3 +7,7 @@
 
 def api_charge(payload):
     return billing.charge(payload["email"], payload["amount"])
+
+
+def api_refund(payload):
+    return billing.refund(payload["charge_id"])
diff -ruN base/app/billing.py proto/app/billing.py
--- base/app/billing.py
+++ proto/app/billing.py
@@ -1,3 +1,5 @@
+import itertools
+
 from .db import STORE, NotFound
 from .util import parse_money
 
@@ -6,6 +8,9 @@
     pass
 
 
+_ids = itertools.count(1)  # 'the way users.create_user does'
+_refund_ids = itertools.count(1)
+
 TAX_RATE_BP = 500  # basis points
 MAX_DISCOUNT_PERCENT = 50  # finance policy; validated at the API boundary (§4)
 
@@ -17,6 +22,24 @@
         raise BillingError("unknown user")
     amount = parse_money(raw_amount)
     total = int(amount * (1 + TAX_RATE_BP / 10_000))
-    entry = {"user_id": user["id"], "amount": amount, "total": total}
+    entry = {"id": next(_ids), "user_id": user["id"], "amount": amount, "total": total}
     STORE.charges.append(entry)
     return entry
+
+
+def refund(charge_id) -> dict:
+    try:
+        ch = STORE.find_charge(charge_id)
+    except NotFound:
+        raise BillingError("unknown charge")
+    if any(r["refund_of"] == charge_id for r in STORE.refunds):
+        raise BillingError("already refunded")
+    entry = {
+        "id": next(_refund_ids),
+        "refund_of": ch["id"],
+        "user_id": ch["user_id"],
+        "amount": -ch["amount"],
+        "total": -ch["total"],
+    }
+    STORE.refunds.append(entry)
+    return entry
diff -ruN base/app/db.py proto/app/db.py
--- base/app/db.py
+++ proto/app/db.py
@@ -10,6 +10,7 @@
         self.users = {}      # id -> dict
         self.discounts = {}  # code -> dict
         self.charges = []    # list of dicts
+        self.refunds = []    # list of dicts
 
     def find_user_by_email(self, email: str) -> dict:
         for u in self.users.values():
@@ -17,5 +18,11 @@
                 return u
         raise NotFound(email)
 
+    def find_charge(self, charge_id) -> dict:
+        for c in self.charges:
+            if c.get("id") == charge_id:
+                return c
+        raise NotFound(charge_id)
+
 
 STORE = Store()
diff -ruN base/app/support.py proto/app/support.py
--- base/app/support.py
+++ proto/app/support.py
@@ -7,4 +7,5 @@
         u = STORE.find_user_by_email(email)
     except NotFound:
         return {"found": False}
-    return {"found": True, "id": u["id"], "name": u["name"]}
+    charges = [c for c in STORE.charges if c["user_id"] == u["id"]]
+    return {"found": True, "id": u["id"], "name": u["name"], "charges": charges}
diff -ruN base/migrations/002_charge_ids.py proto/migrations/002_charge_ids.py
--- base/migrations/002_charge_ids.py
+++ proto/migrations/002_charge_ids.py
@@ -0,0 +1,11 @@
+"""002: give existing charges an id (Proposal reading: down() removes the ids)."""
+
+
+def up(store):
+    for i, c in enumerate(store.charges, start=1):
+        c.setdefault("id", i)
+
+
+def down(store):
+    for c in store.charges:
+        c.pop("id", None)
```

### 11. Step 8 (Synthesize): read `<plugin root>/assets/writing.md` and `<plugin root>/skills/examine/references/report.md`

Skill files read: `<plugin root>/assets/writing.md`, `<plugin root>/skills/examine/references/report.md`.
Also read the header of `<plugin root>/scripts/prose-lint.py` for its usage (`sed -n 1,50p`).

Severities assigned (my call, per report.md):

| ID | From | Severity | Verdict |
|---|---|---|---|
| H1 | C1 | High: the refund lands on the wrong customer's charge, and it is an uncovered top-three risk | PLAUSIBLE |
| H2 | C2 + sweep item 2 | High: no buildable `down()`. One reading plus the H1 fix refunds a charge twice. Uncovered top-three risk | CONFIRMED (contradiction), PLAUSIBLE (double refund, `KeyError`) |
| M1 | C3, trimmed to what verifier 3 upheld | Medium: project testing rule not met for the new lookup path | CONFIRMED (`support.lookup`), PLAUSIBLE (`api_refund`) |
| M2 | C4 + C5 + C6 | Medium: three false statements about today's code | CONFIRMED |
| L1 | C7 | Low | not verified (Low may skip) |
| Q1 | sweep item 1 | Question | PLAUSIBLE per the sweep, depends on an unreadable ticket |
| S1 | C8 | Suggestion (base behaviour) | n/a |

No candidate was REFUTED by a verifier. I dropped the float candidate myself after E1.

### 12. Step 9 (Report)

```
Write RUN/outputs/report.md
python3 <plugin root>/scripts/prose-lint.py outputs/report.md   -> 0 findings in 1 file (exit 0)
```

Nothing was posted: a document target has no PR (audit.md § Document targets, "Nothing is posted").
No structured findings tool was used.

### 13. End check and cleanup

```
rm -rf RUN/work                                    (scratch copy, prototype, experiment scripts, verifier scratch)
git -C repo rev-parse --abbrev-ref HEAD            -> design/refunds
git -C repo rev-parse HEAD                         -> 8f63f9a1a905dbf1630819d8ed5dd65f72e5345f
git -C repo status --porcelain --ignored           -> (empty)
git -C repo worktree list                          -> only the primary checkout
git -C repo stash list                             -> (empty)
find repo -name __pycache__ -o -name '*.pyc'       -> (none)
ls RUN                                             -> outputs/report.md, repo/, transcript.md
```

The primary checkout matches the baseline recorded in section 2. Nothing was pushed, posted or
triggered.

### Definition of done (report.md), with evidence

- Target and mode stated with the reason: report header, "Mode: quick, because you asked for it".
- Intent extracted from the document's Problem section and the commit subject. Problem confirmed
  at base: `git grep -n -i refund main` finds nothing (section 4).
- Three approaches sketched before the document was opened (section 4). Gate outcome: matches
  sketch 1 (section 6, report § Approach fit).
- Rulebook read in full: `CLAUDE.md`, `docs/invariants.md`, `docs/testing.md` (section 3). Axes
  walked: 5a, 5b, 5i and the unnumbered document checks. All others are under Not reviewed.
- H1, H2, M1, M2 carry verdicts from independent verifiers. No candidate was refuted. The gap
  sweep ran and added Q1 and one row of H2 (section 10).
- The testing finding M1 cites `docs/testing.md:4-5`. H2 cites `docs/invariants.md §3`.
- Top three production risks and their planned tests: table at the head of report § Issues.
- Occam pass: not applicable in quick mode.
- Template followed (headline wording per audit.md § Document targets). Lint: 0 findings.
- Checkout matches baseline, experiments deleted, nothing posted (section 13).

## Final message

**Approve with fixes, but don't start building yet.** The approach is right. Two open decisions in the doc can send a refund to the wrong customer or pay one out twice, and three of its statements about today's code are false. The doc describes a slightly nicer codebase than the one you have.

Quick review of `docs/design/refunds.md` at `8f63f9a`. The shape (separate append-only refunds list, charges untouched, ids added by a migration) is the one I sketched before reading the proposal.

| ID | Finding | Verdict |
|---|---|---|
| H1 | Charge ids from a counter that starts at 1 can repeat the ids the migration gives old charges. On a scratch build, refunding Bob's charge refunded Alice's instead, with no error. | PLAUSIBLE. It depends on how `up()` picks ids, which the doc does not say. |
| H2 | Proposal says `down()` removes the ids. Rollback says it keeps them. With the Proposal version plus the obvious H1 fix, a rollback and roll forward let one charge be refunded twice (-2100 against a charge of 1050). | CONFIRMED contradiction, PLAUSIBLE double refund |
| M1 | No planned test for the new `support.lookup` read path or for `api_refund`. `docs/testing.md` requires failure-path tests on lookup paths. | CONFIRMED for `lookup`, PLAUSIBLE for `api_refund` |
| M2 | Three false claims about today's code. `charge` raises `ValueError`, not `BillingError`, on a bad amount. `support.lookup` does not read or sum `STORE.charges`, and nothing else does. `tests/test_billing.py` has 2 tests, not 4. | CONFIRMED |
| L1 | The type of `charge_id` is unspecified (`'1'` does not match `1`). | not verified |

The fixes are cheap and all in the doc. Name one id source. Keep the Rollback section's `down()` and make `up()` safe to run again. Add a test file for `lookup` and one rollback test. Correct the three sentences.

Three questions only you can answer:

1. How did engineering refund by hand under SUPPORT-402? If those charges are still in the list, the migration makes them refundable again. I could not read the ticket.
2. Does the ticket need partial refunds? The doc rules them out.
3. Which lands first, this or `feature/discounts`? That branch also claims migration 002 and changes `find_user_by_email` to return `None`.

What bothers me, so you can overrule me:

- You asked for quick and I ran quick. This is payments work, and the skill's default for that is full. Quick skipped security, privacy, reversibility, conventions, architecture and the over-engineering pass.
- Two of those skips matter. Nobody reviewed who may call `api_refund`, a new way to send money out with no caller check. H2 came from checking the doc against itself, not from a real rollback review.
- The skill says the "check every claim against the code" axis carries the most for a design doc, and quick mode skips it by the letter. I checked the six code claims anyway, because the other steps ran into them. Three were false.
- My recommendation: fix the doc, then run `/examine full` on it before you build the migration and the endpoint.

Housekeeping: nothing was posted (a document has no PR). The repo is untouched, on `design/refunds` at `8f63f9a` with a clean tree. The scratch build is deleted. Four independent verifiers and one gap sweep ran, and none refuted a finding.

- Full report: /private/tmp/claude-501/s/478894606255/scratchpad/bp99/runs/vq3/outputs/report.md
- Log: /private/tmp/claude-501/s/478894606255/scratchpad/bp99/runs/vq3/transcript.md
