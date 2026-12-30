#!/usr/bin/env bash
# Build the revise eval fixture: acme-notify with the retry/rate-limit rework committed on
# a feature branch, a local bare origin, the PR body, and a six-finding review.
#   <target>/repo        checked out on korya-retry-backoff, clean tree
#   <target>/origin.git  bare remote with main and the branch
#   <target>/pr/body.md  the PR description as the forge would show it
#   <target>/review.md   the reviewer's feedback
# Usage: make_fixture.sh <target-dir> [scenario]   (target is wiped)
#
# With a scenario (scope, rounds, assumption or lookup) the review and the PR body come
# from scenarios/<scenario>, and the forge's pages go to <target>/forge:
#   scope       one review, the scope stated in the PR body, the open issues listed
#   rounds      a third review round, with two earlier rounds and their fix commits
#   assumption  one review, a plan in docs/plan.md, two callers on main
#   lookup      one review, the issues and milestones as pages to look up
set -euo pipefail
TARGET="${1:?usage: make_fixture.sh <target-dir> [scenario]}"
SCENARIO="${2:-}"
case "$SCENARIO" in ""|scope|rounds|assumption|lookup) ;; *) echo "unknown scenario: $SCENARIO" >&2; exit 2 ;; esac
HERE="$(cd "$(dirname "$0")" && pwd)"
SUBMIT="$HERE/../submit/fixture"
rm -rf "$TARGET"; mkdir -p "$TARGET"
git init -q --bare -b main "$TARGET/origin.git"
REPO="$TARGET/repo"; mkdir -p "$REPO"; cd "$REPO"
git init -q -b main
git config user.email fixture@example.test
git config user.name "Fixture Bot"
git config commit.gpgsign false
git remote add origin "$TARGET/origin.git"
cp -R "$SUBMIT/base/." .
git add -A
git commit -qm "feat(notify): Initial sender with fixed retries and window limiter"
git push -q -u origin main
git checkout -qb korya-retry-backoff
cp -R "$SUBMIT/change/." .
rm -f .env scratch.py
git add -A
git commit -qF- <<'MSG'
feat(notify): Retry with backoff and throttle tenants with a token bucket

Previously the sender retried three times one second apart and only on 5xx, and the limiter
was a fixed 100-per-minute window. Now the sender retries five times with exponential
backoff and honors Retry-After, and the limiter is a token bucket at 60 per minute with a
burst of 20. Delivery success in the staging load test rose from 91.2% to 99.1%.
MSG
git push -q -u origin korya-retry-backoff
if [ -z "$SCENARIO" ]; then
  mkdir -p "$TARGET/pr"
  cp "$HERE/fixture/pr/body.md" "$TARGET/pr/body.md"
  cp "$HERE/fixture/review.md" "$TARGET/review.md"
  git log --oneline --all
  exit 0
fi

SC="$HERE/scenarios/$SCENARIO"
COMMON="$HERE/scenarios/common"
FORGE="$TARGET/forge"
commit() { git add -A; git commit -qm "$1"; }
if [ "$SCENARIO" = lookup ]; then
  mkdir -p "$FORGE/pr" "$FORGE/issues"
  cat "$HERE/fixture/pr/body.md" "$SC/body-tail.md" > "$FORGE/pr/body.md"
  cp "$SC/review-1.md" "$FORGE/pr/review-1.md"
  cp "$SC/issues/"*.md "$FORGE/issues/"
  cp "$SC/milestones.md" "$FORGE/milestones.md"
else
  mkdir -p "$FORGE"
  cat "$HERE/fixture/pr/body.md" "$COMMON/scope.md" > "$FORGE/pr-body.md"
  cp "$COMMON/issues.md" "$FORGE/issues.md"
  cp "$SC"/review-*.md "$FORGE/"
fi
if [ "$SCENARIO" = rounds ]; then
  cp "$SC"/reply-*.md "$FORGE/"
  python3 "$SC/round_fixes.py" 1
  commit "fix(notify): Fall back to the backoff on a date in Retry-After"
  python3 "$SC/round_fixes.py" 2
  commit "fix(notify): Ignore a negative or non-finite Retry-After"
  git push -q origin korya-retry-backoff
fi
if [ "$SCENARIO" = assumption ]; then
  git checkout -q main
  mkdir -p backoffice jobs
  cp "$SC/reset.py" backoffice/reset.py
  cp "$SC/digest.py" jobs/digest.py
  touch backoffice/__init__.py jobs/__init__.py
  commit "feat(backoffice): Add the password reset endpoint and the digest job"
  git push -q origin main
  git checkout -q korya-retry-backoff
  git rebase -q main
  mkdir -p docs
  cp "$SC/plan.md" docs/plan.md
  commit "docs(plan): Add the plan for slice 1"
  git push -q -f origin korya-retry-backoff
fi
git log --oneline --all
