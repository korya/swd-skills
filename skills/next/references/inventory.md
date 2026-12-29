# The inventory: what a task leaves, and the proof to remove it

Loaded from `SKILL.md` step 4. An item is removed only when two things are proven: it
belongs to the finished task, and its removal loses nothing.

## What to look for

| Kind | Where to look | It belongs to the task when | Remove without asking when |
|---|---|---|---|
| Local branch | `git branch --list` | it is the PR head in this repo | the tip equals the merged head and no worktree uses it |
| Remote branch | The PR head repository and full ref | both match the push destination | the lease below matches the merged head |
| Worktree | `git worktree list --porcelain` | a linked checkout of the merged head branch at the merged commit | it is idle, disposable and unused by the next task |
| Backup branch | `git branch --list 'backup/*'` | a record ties this backup to the task | its tip is already reachable from the base and nobody needs it |
| Stash | `git stash list` | its label names the branch or a skill run on it | never. Ask, and show `git stash show -p` |
| Scratch database, bucket, container, or volume | the session, the plan, the pull request body | the task created it, and a record says so | it is local or in a dev environment, and no other work uses it |
| Process or dev server | the processes this session started | this session started it | the process ID still belongs to that process |
| Scratch files | the session's scratch directory, files named for the task | the session ties them to the task | no open work reads them |

Leave the shared `swd-submit` marker to `/submit`. Another worktree may be using it.

## Before removing a branch or worktree

Use the PR's head commit at merge as `MERGED`. Recheck the target before removal.
Protect the default branch and the base. Keep a PR branch whose tip changed.
If ownership or the merged commit is uncertain, keep the item and say why.

- **Worktree.** Run `git -C <path> status --porcelain --ignored=matching --untracked-files=all`.
  Ignore routine caches and build outputs when deciding. Keep the worktree for tracked
  edits or files of uncertain value. If ordinary `git worktree remove` refuses, keep it.
- **Remote branch.** Match the push URL to the PR head repo, including the owner.
  Set `REMOTE` to that remote and `REF` to the exact `refs/heads/<headRefName>`.
  Check `git ls-remote --refs "$REMOTE" "$REF"`. Skip an absent or changed branch.
  Delete only with this lease. A refusal ends this removal.

```bash
git push --force-with-lease="${REF}:${MERGED}" "$REMOTE" ":${REF}"
```

## The proof

- **A record, not a guess.** "The task created it" needs a record. A record is this
  session's commands, the plan or the pull request body. A name alone proves nothing.
- **A squash merge hides the commits.** After a squash, the branch is not an ancestor of
  the base, and `git branch -d` refuses. The proof is then the merged state plus a local
  head equal to `MERGED`. With that proof, `git branch -D` is allowed.
- **A worktree can outlive its branch.** Some tasks run one pull request after another
  from the same worktree. When the plan or the stack has a next item that continues
  there, keep the worktree and its checked-out branch.
- **Production is never scratch.** A resource in a shared or production environment goes
  to the user, whatever its name says.

## Leftovers of other tasks

The inventory often shows more: old worktrees, branches of pull requests merged long ago,
stashes with no label. They are not this task's. Count them, apply the same proof, and put
them to the user as one decision card. The card says how many are provably merged and
clean, and how many are not.

## Never run

Each of these deletes work without a proof:

- `git worktree remove --force` on a worktree with changes
- `git branch -D` on a branch whose head differs from the merged head
- `git stash clear`, or `git stash drop` without the user's word
- `git clean -fdx` or `git reset --hard` in a checkout the user works in
- a removal by pattern, such as every branch that matches a prefix, without the proof for
  each one
