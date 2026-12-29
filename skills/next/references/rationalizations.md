# Rationalizations

Read this when you are about to delete something without its proof. If your reason is
below, get the proof or ask.

| Rationalization | Why it fails |
|---|---|
| "The user said it is merged, so the branch can go." | The forge holds the state, and the user may mean another pull request. Read the state, then compare the heads. |
| "`git branch -d` refused, so I'll use `-D`." | The refusal is the safety check. After a squash merge it is expected, and the proof is the merged head. Without that proof, `-D` deletes unmerged commits. |
| "The worktree is dirty, but those files look generated." | Generated files and an afternoon of unsaved work look the same in `git status`. Ask. |
| "These old worktrees are clearly dead." | They belong to other tasks, and maybe to other sessions that still run. Count them and ask. |
| "The database is named `scratch`, so it is mine to drop." | A name is not a record. Find where this task created it, or ask. |
| "I'll start the next task while I'm here." | The user picks the next task. Recommend one and stop. |
| "The pull request is still open, but I can tidy up now." | An open pull request may need its branch and its worktree for one more revision. Remove nothing. |
