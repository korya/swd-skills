# Push the verified branch with a lease

## Before the rebase

At step 1, identify the upstream remote and full destination ref, such as
`refs/heads/topic`. Require one push URL for that same repo. Never force-push
the default branch. Without a clear target or push authorization, keep the rebase local.

For a planned push, set `REMOTE` and `REF` to that destination. Run these checks on
the original branch with `curr` checked out. Stop the push plan on any failure.

```bash
git fetch "${REMOTE:?}" "${REF:?}" &&
OLD=$(git rev-parse --verify 'FETCH_HEAD^{commit}') &&
git merge-base --is-ancestor "$OLD" HEAD
```

Record the destination and the full `OLD` hash in the plan. The original branch must
include that commit. Never refresh the expected hash during verification or after a
refusal. Keep a local backup of `OLD` under a unique name before rewriting.

Before creating the backup, find dependent branches with `gh pr list --base <branch>` and
`git branch --contains "$OLD"`. Name the stack in the plan. Rebase from the bottom up.
Push a stack only when authorized for every branch. Use `--atomic` and a saved lease
per branch, or leave the stack local.

## After verification

At step 11, push only if the user authorized it, step 10 passed and the rebase followed
the approved plan. Keep `--no-push` local. If verification fails or the plan changes,
stop before pushing. Show the old head, new head and PR, and ask how to proceed.

Use the saved destination and hash. Set `NEW` to the exact commit that passed verification.
The shell stops on empty values. An empty source would tell Git to delete the branch.

```bash
git push --force-with-lease="${REF:?}:${OLD:?}" "${REMOTE:?}" "${NEW:?}:${REF}"
```

A refused lease stops the run. Show what changed and ask. Never fetch and retry,
use a bare lease or use plain `--force`.

Keep the backup. Report its name and this undo command with the actual values filled in.
Rollback requires a separate request and must stop if the branch has moved again.

```bash
git push --force-with-lease="${REF:?}:${NEW:?}" "${REMOTE:?}" "${OLD:?}:${REF}"
```

## After the push

For an open PR, follow `/submit` phases 5b and 6 within the original authorization.
Check the title and body for stale claims and commit IDs. Wait for CI.
