# The sweep: stale statements and taken IDs

Loaded from `SKILL.md` phase 3. The author knows exactly what the branch changed. A
reviewer must find it again by reading every doc. Each check below takes minutes here and
saves a review round later.

For a push without edits, report proposed corrections locally. Skip all changes to
files, commits and PR text.

## 1. Statements the branch made false

A change to behavior makes sentences false in other files. Look in the docs, the specs,
the ADRs, the README, the release notes, the code comments, and the help and error texts.

1. **List what changed.** Read `git diff <base>...HEAD`. Write one line per behavior,
   name, value, limit, default, route, command, or field that is now different, as "was"
   and "now". Removed and renamed things count.
2. **Search outside the diff** for statements of the old state, with `git grep -n -i`.
   Search for the old name, the old value, and the plain words a doc would use. A doc says
   "commands are not recorded". It does not say `recordCommand`.
3. **Give each hit one outcome.**

   | Outcome | When | Action |
   |---|---|---|
   | **Fix** | The statement describes the product today, and it is now false. | Correct it on this branch. |
   | **Leave** | The statement is a dated record: an old changelog entry, an ADR's history, a finished plan. | Nothing. A record says what was true then. |
   | **Flag** | The fix is outside this PR's scope, or it needs a decision. | Name it in the PR body, with the file and line. |

4. **Report it.** Tell the user what you searched for, and how many statements you fixed,
   left, and flagged. An empty sweep is a valid result.

## 2. New IDs that are already taken

A branch can add a numbered ID. Examples are an ADR number, a spec or invariant ID, a
migration number, and an error code. Another branch may have taken the same number since
this one started.

1. **List new definitions** in the diff. With none, say "no new IDs" and skip this check.
2. **Check the base.** Fetch the base and run `git grep -n -F "<ID>" origin/<base>`.
   Inspect each hit. Only another definition of the exact ID in the same namespace
   counts. A citation of `CLI-012` or a definition of `CLI-012A` leaves `CLI-012` free.
3. **Check open PRs.** For other PRs touching the same namespace, inspect the added
   lines of `gh pr diff <n>` for competing definitions. Apply the same rule.
4. **Resolve collisions.** The base or earlier PR keeps its ID. Change only a new,
   unpublished definition on this branch when the project's rules permit it. Take the
   next free number and update only the citations that refer to that definition.
   Preserve stable and published IDs. Flag conflicts you cannot resolve and say why.
   Return any edits to phase 2 before pushing.

## On a later push

Check only changes since the last sweep, including corrections. On a first sweep,
check the whole branch. A commit that only fixes CI still needs tests but no sweep.
