---
name: next
description: Check a finished task, inventory its leftovers and recommend the next step. Use on "/next", "merged", "what is next?", "clean up" or after a pull request lands. Only a direct invocation or a cleanup request authorizes removing verified leftovers.
---

# Next: close the finished task, name the next one

A merged pull request leaves things behind: a branch, a worktree, a stash, a scratch
database. Check what the task left and prove each removal safe before cleanup.

The skill never merges a pull request and never starts the next task. Both are the user's
call.

## Required references

Paths are relative to this file. `<plugin root>` is two directories above it. Read each
file at the step named.

| File | Read at | Holds |
|---|---|---|
| `../../assets/authorization.md` | first | scope and safe mode for automatic matches |
| `references/inventory.md` | step 4 | where leftovers hide, the proof each kind needs, the commands never to run |
| `../../assets/decisions.md` | step 6, when anything needs the user's word | the decision card: how to ask the user |
| `../../assets/writing.md` | step 8, before writing the report | the writing rules for every text a person reads |
| `references/rationalizations.md` | when tempted to delete without proof | why each shortcut fails |

## Consent

For “merged” or “what is next?” alone, run steps 1, 2, 4, 7 and 8 read-only.
Report what could be removed. Skip sync, deletion and cleanup questions.

A direct `/next` or a request to clean up authorizes steps 3, 5 and 6 within scope.
Remove only proven leftovers after step 2 passes. Keep dirty, unmerged, shared,
production or unrelated items until the user decides.

## Workflow

`/next [<PR, branch, or task>]`. Steps 1 and 2 are a gate. The skill can start by mistake,
for example on a stray "merged". Nothing is removed before both steps pass.

1. **Name the task.** Take the first of these that exists: the argument, the pull request
   this session submitted last, the pull request of the current branch. A task can be
   several pull requests, such as a stack. State the task in one line. If nothing names
   it, or more than one candidate fits, ask the user which task they mean, and stop.
2. **Check that it is done.** Read the state of every pull request of the task from the
   forge, such as `gh pr view <N> --json state,mergedAt,headRepositoryOwner,headRepository,headRefName,headRefOid,baseRefName`.
   All merged: continue. In every other case remove nothing, say what you found, and ask:
   - **Open.** Give its checks and reviews. Ask whether the user meant another task.
   - **Closed without a merge.** Ask whether the work is abandoned.
   - **The user's words and the forge disagree.** Name the mismatch.
3. **Sync the base.** Fetch the base from its verified remote. Move the local base branch forward by
   fast-forward only, and only in a clean checkout.
4. **Take the inventory.** Read `references/inventory.md` now. List everything the task
   left, with the proof that it belongs to the task, its state, and the action: remove,
   ask, or keep.
5. **Remove what is proven.** Go one item at a time, the worktree before its branch, and
   check each result. An item whose proof fails moves to "ask".
6. **Ask about the rest.** Group the "ask" items and put each group to the user as one
   decision card. Leftovers of other tasks are one such group. Never remove them unasked.
7. **Name what is next.** What the finished task still owes comes first. That can be a
   linked issue that is still open, a deploy, or a step its pull request promised for
   after the merge. Then look at the task's plan and at the next pull request of its stack. One that now
   needs `/rebase` leads. Then look at open review feedback on the user's other pull
   requests, and at the issue list. Recommend one item and say why. Name up to two
   alternatives.
8. **Report.** Read `../../assets/writing.md` now. Lead with the merge state. Then say
   what you removed, what you kept and why, and what is next. End with any decisions. Run
   `<plugin root>/scripts/prose-lint.py` on the report and fix every finding.

## Definition of done

- [ ] The task was named before anything else. An unclear task went to the user.
- [ ] Every pull request of the task is merged, by the forge's own state.
- [ ] Nothing was removed for a task that is open, closed without a merge, or unclear.
- [ ] Every removed item has its proof in the report. No command from the "never run" list
  was used.
- [ ] Cleanup left uncertain and shared items for the user to decide.
- [ ] The base is current or the cleanup report says why. Read-only runs changed nothing.
- [ ] One next item is recommended, with its reason. Nothing was started.
- [ ] The report passes `prose-lint.py` with no findings.

## Related skills

`/submit` opens the pull request that this skill closes out. `/rebase` moves the next pull
request of a stack onto the new base.
