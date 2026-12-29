---
name: next
description: Close out a finished task and name the next one — confirm the pull request merged, remove what the task left behind (the merged branch, its worktree, backup branches, scratch databases and other resources the task created), list anything else that looks stale and ask before touching it, then say what to work on next from the plan, the stack, or the issue list. Use when the user says "/next", "merged", "it's merged, clean up", "clean up", "what is next?", or right after a pull request of theirs lands.
---

# Next: close the finished task, name the next one

A merged pull request leaves things behind: a branch, a worktree, a stash, a scratch
database. Each one is small. Seventy of them make a checkout nobody trusts. This skill
removes what the finished task left, proves each removal first, and then says what comes
next.

The skill never merges a pull request and never starts the next task. Both are the user's
call.

## Required references

Paths are relative to this file. `<plugin root>` is two directories above it. Read each
file at the step named.

| File | Read at | Holds |
|---|---|---|
| `references/inventory.md` | step 4 | where leftovers hide, the proof each kind needs, the commands never to run |
| `../../assets/decisions.md` | step 6, when anything needs the user's word | the decision card: how to ask the user |
| `../../assets/writing.md` | step 8, before writing the report | the writing rules for every text a person reads |
| `references/rationalizations.md` | when tempted to delete without proof | why each shortcut fails |

## Consent

Invoking `/next` is consent to remove what the skill can tie to the finished task and
prove safe, as `references/inventory.md` defines both. The consent starts only after step
2 passes. Everything else needs the user's word: anything dirty, unmerged, shared, in
production, or left by another task.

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
   what you removed, what you kept and why, the decision cards, and what is next. Run
   `<plugin root>/scripts/prose-lint.py` on the report and fix every finding.

## Definition of done

- [ ] The task was named before anything else. An unclear task went to the user.
- [ ] Every pull request of the task is merged, by the forge's own state.
- [ ] Nothing was removed for a task that is open, closed without a merge, or unclear.
- [ ] Every removed item has its proof in the report. No command from the "never run" list
  was used.
- [ ] Dirty, unmerged, shared, and production items went to the user, and so did the
  leftovers of other tasks.
- [ ] The base branch is current, or the report says why it is not.
- [ ] One next item is recommended, with its reason. Nothing was started.
- [ ] The report passes `prose-lint.py` with no findings.

## Related skills

`/submit` opens the pull request that this skill closes out. `/rebase` moves the next pull
request of a stack onto the new base.
