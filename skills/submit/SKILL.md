---
name: submit
description: Use for every PR submission and each PR in a stack. Never create a PR by hand. Triggers include "/submit", "submit this", "open a PR", "create a pull request", "push this up", "just push" and "get this reviewed". Prepare Conventional Commits, checks, a draft PR with screenshots for visible changes and CI follow-up. Run the matching steps even for a narrow request. Only perform authorized actions.
---

# Submit: from working tree to reviewable PR

This skill packages finished work so a reviewer can trust it. The commits read as
history. The checks already pass. The description explains what the diff cannot. The PR
opens as a draft and is gated on CI.

The commands below name `gh`. When `origin` is not GitHub, use the forge's equivalent,
such as `glab` for GitLab. The phases stay the same.

## Required references

Paths are relative to this file. `<plugin root>` is the directory two levels above it.

| File | Read at | Holds |
|---|---|---|
| `../../assets/authorization.md` | first | scope and safe mode for automatic matches |
| `../../assets/writing.md` | before writing any commit body or PR text | the writing rules for every text a person reads |
| `references/commits.md` | phase 2 | staging, subject and body rules, trailers |
| `references/sweep.md` | phase 3 | the sweep for statements the branch made false, and for new IDs already taken |
| `references/pr-description.md` | phase 5 | the glance block, the structure, visualization, justification |
| `references/screenshots.md` | phase 5, when the branch changes anything rendered | mandatory screenshots, hosting images from the CLI |
| `references/rationalizations.md` | when tempted to skip a phase | why each shortcut fails |

## Consent

A direct `/submit` authorizes commits, push, a draft PR or edits to it, and CI fixes
through green checks. Pushing to the default branch, force-pushing and marking ready
always need fresh, explicit consent. A rebase uses its own push rules.

In safe mode, check the work and draft locally. Act only within the requested scope.
Narrow requests limit direct invocations too.

- “Just commit” ends after phase 2.
- “Just push” runs phase 3 without edits, then pushes existing commits only. Read
  the PR and CI results if available. Report stale text or failures. Skip commits, uploads,
  PR writes, fixes and further pushes.
- “Open a PR” authorizes creating that PR. Keep extra publication and CI repairs
  within the user's request.

## Workflow

Start at phase 0. Apply only the authorized steps and completion checks. On a full
resubmission always run 5b and 6, even if no new commits went up.

0. **Orient.** Check `git status`, the branch, `git log @{u}..HEAD` if tracked, and
   `gh pr view --json number,title,body,state,isDraft,baseRefName`. State the result.
   After a merged or closed PR, start new work from the updated default branch.
   Only for authorized PR creation, check whether the shared marker already exists.
   Run `touch "$(git rev-parse --git-common-dir)/swd-submit"` from the checkout where
   you will run `gh pr create`. This supplies the marker where the host runs the guard.
1. **Branch.** Never commit to the default branch. Follow the repo's branch naming when
   one is documented or visible. Otherwise use `<author>-<slug>`: the git user's first
   name in lowercase, and a slug from the change.
2. **Commit.** Check the index and working tree for intended changes on every entry.
   Read `references/commits.md` and `../../assets/writing.md`. Stage only the intended
   changes and separate unrelated fixes. Lint each message with
   `<plugin root>/scripts/prose-lint.py --commit` before committing.
3. **Pre-push checks.** Record `git rev-parse HEAD`. Format, lint and test the affected
   areas with the repo's commands. Use check-only formatting when edits are outside
   scope. Isolate the commit in a clean worktree if unrelated edits could affect results.
   Fix failures at the root if authorized. Otherwise stop and report failed checks.
   Read `references/sweep.md` and run the sweep.
   Return to phase 2 for edits from formatting, fixes or the sweep. Check the new
   commit again. Stop and report a recurring failure if the fix makes no progress.
4. **Push.** Confirm that `HEAD` still equals the tested commit. Inspect the index and
   working tree for any intended edits left out. Return to phase 2 for missing edits.
   If the head changed, review the change and repeat the checks. Leave unrelated work
   alone. Use `git push -u origin <branch>` the first time, then `git push`. Verify the
   remote branch points to the exact commit that passed phase 3.
5. **PR.** Read `references/pr-description.md` and `../../assets/writing.md` now.
   - **5a, no PR exists.** Draft the title and body. When the branch changes anything
     rendered, read `references/screenshots.md`: screenshots are mandatory, or the body
     declares the gap. Lint the body with `prose-lint.py` and fix every finding. When authorized,
     create the PR with `gh pr create --draft`.
   - **5b, a PR exists.** Compare its live title and body with `git log <base>..HEAD`.
     Check scope, numbers, dependencies, side effects and screenshots. If stale,
     use `gh pr edit` when authorized and report the changes. Otherwise report the gaps
     or confirm the title and body still match.
6. **CI.** Run `gh pr checks` and wait out pending checks. Never declare success with
   checks in flight. Inspect failing logs. For authorized fixes, address the root
   cause and return to phase 2 to commit and retest. Never disable a check or skip
   a test. Report flaky or infrastructure failures without retrying. Give the final
   status and any fix commits.

On every exit, remove the `swd-submit` marker only if this run created it.

## Definition of done

- [ ] Phase 0 findings stated. No phase skipped silently.
- [ ] Work sits on a feature branch. Nothing pushed to the default branch.
- [ ] Every new commit has a Conventional subject and the applicable trailers. No
  unrelated or sensitive files staged.
- [ ] Every commit body and the PR body pass `prose-lint.py` with no findings.
- [ ] The remote tip matches the tested commit, including all sweep and CI fixes.
- [ ] The sweep ran. Stale statements are fixed or flagged, and every new ID is free.
- [ ] A draft PR exists. Each section of its description opens with its glance block.
  Rendered changes carry screenshots or a declared capture gap.
- [ ] On re-invocation, the title and body were revalidated and the outcome stated.
- [ ] All required CI checks green, or the flaky or infra failure flagged.
- [ ] Nothing marked ready, force-pushed, or merged without fresh consent.
- [ ] This run left no marker of its own.

## Related skills

`/blueprint` plans the change. `/examine` reviews the PR once it exists. `/rebase` moves
it when the base branch moved underneath it.
