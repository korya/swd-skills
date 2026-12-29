# Push: the remote branch follows the rebase

Loaded from `SKILL.md` step 11. A rebase rewrites the branch, so the remote copy can only
follow through a force-push. Until it does, an open PR shows the old commits and CI tests
the old code.

## When to push

Push without asking when all of these hold:

- The branch has an upstream. `git rev-parse --abbrev-ref @{u}` succeeds.
- Step 10 passed.
- The rebase followed the plan from step 7.
- The invocation does not carry `--no-push`.
- The branch is not the default branch. Never force-push the default branch.

Stop and ask in each of these cases. Show the old head, the new head, and the PR.

| Case | Why |
|---|---|
| `--no-push` was given | The user wants to look first. |
| Verification failed | A broken branch must not replace a working one. |
| The rebase left the plan: a commit was dropped, split, or resolved another way | The user approved a different result. |
| The lease was refused | The remote holds commits you have not seen. |

## How

```bash
BRANCH=$(git branch --show-current)
OLD=$(git rev-parse @{u})
git branch -f "backup/$BRANCH-pre-rebase" "$OLD"
git push --force-with-lease="$BRANCH:$OLD" origin "$BRANCH"
```

- **Always name the expected head in the lease.** A bare `--force-with-lease` trusts the
  last fetch, and a fetch in the background defeats it. Never use plain `--force`.
- **Keep the backup branch.** It is local. Name it in the report with the command that
  undoes the push: `git push --force-with-lease origin "backup/$BRANCH-pre-rebase:$BRANCH"`.
- **A refused lease stops the run.** Someone else pushed. Never fetch and push again. Show
  the commits on the remote that the rebase did not include, and ask.

## Stacks

Other branches can sit on top of this one. After the push they still stand on the old
commits. Find them with `gh pr list --base "$BRANCH"` and `git branch --contains "$OLD"`.
Rebase and push the whole stack from the bottom up, or push none of it. Name the stack in
the plan at step 7.

## After the push

An open PR goes through `/submit` phase 5b and phase 6. Check the title and the body again,
because the rebase can change the scope. Commit IDs quoted in the body are now stale. Then
wait for CI.
