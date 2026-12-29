# The inventory: what a task leaves, and the proof to remove it

Loaded from `SKILL.md` step 4. An item is removed only when two things are proven: it
belongs to the finished task, and its removal loses nothing.

## What to look for

| Kind | Where to look | It belongs to the task when | Remove without asking when |
|---|---|---|---|
| Local branch | `git branch --list` | it is the pull request's head branch | its head equals the merged head (`headRefOid`), or it is an ancestor of the base |
| Remote branch | `git ls-remote --heads origin <branch>` | the same | the pull request is merged and the forge left the branch |
| Worktree | `git worktree list --porcelain` | it has that branch checked out | `git -C <path> status --porcelain` prints nothing, and no next item continues in it |
| Backup branch | `git branch --list 'backup/*'` | its name carries the branch | the pull request is merged |
| Stash | `git stash list` | its label names the branch or a skill run on it | never. Ask, and show `git stash show -p` |
| Scratch database, bucket, container, or volume | the session, the plan, the pull request body | the task created it, and a record says so | it is local or in a dev environment, and no other work uses it |
| Process or dev server | the processes this session started | this session started it | always. Stop it by its process ID |
| Scratch files | the session's scratch directory, files named for the task | the name or the session ties them to the task | no open work reads them |
| Submit marker | `swd-submit` in the git common directory | always | always |

## The proof

- **A record, not a guess.** "The task created it" needs a record. A record is this
  session's own commands, the plan, the pull request body, or a name that carries the
  branch or the pull request number. A name that only looks temporary proves nothing.
- **A squash merge hides the commits.** After a squash, the branch is not an ancestor of
  the base, and `git branch -d` refuses. The proof is then the merged state plus a local
  head equal to `headRefOid`. With that proof, `git branch -D` is allowed.
- **A local head that differs from the merged head holds unmerged work.** Ask.
- **A worktree can outlive its branch.** Some tasks run one pull request after another
  from the same worktree. When the plan or the stack has a next item that continues
  there, keep the worktree and say so. Remove only the merged branch.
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
- `git branch -D` on a branch whose head is not the merged head
- `git stash clear`, or `git stash drop` without the user's word
- `git clean -fdx` or `git reset --hard` in a checkout the user works in
- a removal by pattern, such as every branch that matches a prefix, without the proof for
  each one
