#!/usr/bin/env bash
# Build the examine eval fixture: a git repo with three branches.
#   main              — the base service
#   feature/discounts — the seeded PR under review (nine planted findings)
#   feature/audit-log — a clean, well-made PR (false-positive control)
# A mode adds one branch with a design document and leaves the repo on that branch:
#   design-main-path  — design/refunds, a design with defects on its main path
#   design-periphery  — design/refunds, a sound design with false side claims
#   design-neutral    — design/make-targets, a design outside every sensitive area
#   design-typo       — docs/make-targets, a spelling fix in a design that main holds
# Usage: make_fixture.sh <target-dir> [mode]   (target is wiped and recreated)
set -euo pipefail

TARGET="${1:?usage: make_fixture.sh <target-dir> [mode]}"
MODE="${2:-}"
case "$MODE" in
  ""|design-main-path|design-periphery|design-neutral|design-typo) ;;
  *) echo "unknown mode: $MODE" >&2; exit 2 ;;
esac
HERE="$(cd "$(dirname "$0")" && pwd)"

rm -rf "$TARGET"
mkdir -p "$TARGET"
cd "$TARGET"

git init -q -b main
git config user.email fixture@example.test
git config user.name "Fixture Bot"
git config commit.gpgsign false

cp -R "$HERE/fixture/base/." .
if [ "$MODE" = design-typo ]; then
  # main already holds the design, with one misspelled word that the branch corrects
  mkdir -p docs/design
  sed 's/A new contributor/A new contibutor/' "$HERE/fixture/designs/make-targets.md" \
    > docs/design/make-targets.md
fi
git add -A
git commit -qm "feat(billing): Initial user and billing service"

git checkout -qb feature/discounts
cp -R "$HERE/fixture/seeded/." .
git add -A
git commit -qF- <<'MSG'
feat(discounts): Add discount codes with API validation

Support can now create percentage discount codes and customers redeem
them at charge time (fixes the long-standing ask in SUPPORT-311).

- Discount percent is validated at the API boundary per
  docs/invariants.md §4.
- The discount cap is deliberately lowered from 50% to 30% per finance
  policy FIN-88; finance signed off, product notified.
- The new discount engine keeps strategies pluggable for upcoming
  fixed-amount and BOGO discounts.
- The legacy 'plan' field is dropped in migration 002; existing users
  are mapped onto the new 'tier' field.
- db.find_user_by_email now returns None instead of raising, which
  simplifies the new discount code paths; billing was updated to match.
MSG

git checkout -q main
git checkout -qb feature/audit-log
cp -R "$HERE/fixture/clean/." .
git add -A
git commit -qF- <<'MSG'
feat(audit): Record an audit event on user creation

Support asked for a trail of who was created and when. Adds an
in-memory append-only audit log; entries carry the user id, never the
raw email (CLAUDE.md logging rule). Additive only — no migration, no
behavior change for existing callers, failure paths covered in
tests/test_audit.py.
MSG

add_design() {  # <branch> <source file> <path in the repo> <commit subject>
  git checkout -q main
  git checkout -qb "$1"
  mkdir -p "$(dirname "$3")"
  cp "$HERE/fixture/designs/$2" "$3"
  git add "$3"
  git commit -qm "$4"
}

case "$MODE" in
  design-main-path)
    add_design design/refunds refunds-main-path.md docs/design/refunds.md \
      "docs(design): Propose refunds for support" ;;
  design-periphery)
    add_design design/refunds refunds-periphery.md docs/design/refunds.md \
      "docs(design): Propose refunds for support" ;;
  design-neutral)
    add_design design/make-targets make-targets.md docs/design/make-targets.md \
      "docs(design): Propose make targets for the local checks" ;;
  design-typo)
    add_design docs/make-targets make-targets.md docs/design/make-targets.md \
      "docs(design): Fix a spelling mistake" ;;
  *)
    git checkout -q feature/discounts ;;
esac
echo "fixture ready at $TARGET (on $(git branch --show-current); branches: $(git branch --format='%(refname:short)' | paste -sd, -))"
