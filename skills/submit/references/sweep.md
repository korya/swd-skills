# The sweep: stale statements and taken IDs

Loaded from `SKILL.md` phase 3. The author knows exactly what the branch changed. A
reviewer must find it again by reading every doc. Each check below takes minutes here and
saves a review round later.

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

1. **List each new ID** the diff adds. With none, say "no new IDs" and skip this check.
2. **Check the base.** Run `git fetch origin`, then `git grep -n "<ID>" origin/<base>`. A
   hit is a collision.
3. **Check the open PRs.** List them with `gh pr list --state open`. For each other PR
   that touches the same directories, search the added lines of `gh pr diff <n>` for the
   ID.
4. **Resolve it.** After a collision with the base, take the next free number and update
   every citation. After a collision with an open PR, the PR opened later takes the new
   number. If that PR is this one, renumber now. If not, name the collision in this PR's
   body.

## On a later push

Sweep only what the new commits changed. A commit that only fixes CI needs no sweep.
