# The illustrated explainer

Loaded from `SKILL.md` step 10, only when the invocation carries `--artifact` or the user
asks for an illustrated explainer of the plan.

The plan is written for the person who builds it. The explainer is written for the person
who decides. It shows the same plan as pictures. It carries no fact that the plan lacks.

## What it holds

The sections come in this order:

1. **The problem.** What is broken or missing today, in the user's words, with one picture
   of the current flow.
2. **The change.** Where the new parts sit in the system, as one diagram of before and
   after.
3. **Modules and boundaries.** Each module the plan adds or touches. Say what it owns and
   what it must not know.
4. **Interfaces.** Each function, route, command, or schema that crosses a boundary, with
   a short sketch. Mark every sketch as an illustration. The plan settles the real names.
5. **Use in the code.** One or two call sites as short code sketches.
6. **Decisions.** One card per open decision of the plan, in the format of
   `../../../assets/decisions.md`. Add a picture of the options where a picture helps. The
   cards that stop the work come first.
7. **Evidence.** What you validated and how, and what you did not check.

## How to build it

- **Pictures carry it.** Sections 1 to 4 each have at least one diagram. Text explains a
  picture and never replaces it.
- **Read-only.** The page takes no input and keeps no state.
- **One file.** The page is self-contained and loads nothing from the network.
- **Private.** Use the host's tool for a private page when it has one. Without one, write
  an HTML file beside the plan and open it in the browser. Never make the page public. The
  user decides who sees it.
- **Look at it once.** Open the rendered page before you announce it, and fix what
  overlaps or overflows. Say which theme and width you checked.

## Order of work

1. Present the plan, as step 10 says.
2. Start the cold read in the background.
3. Build the explainer in the foreground and open it.
4. Tell the user where it is and what it holds, in a short list. Say that the cold read is
   still pending.

A host that cannot run the read in the background builds the explainer first and runs the
read after it. The user gets the explainer as soon as the plan exists.

## When the cold read returns

Fix the plan first, as step 11 says. Then update the explainer in place, at the same link
or path, when a finding changed any of these:

- a decision card
- an interface or a boundary
- the approach

A finding that changed only the plan's wording leaves the explainer alone.

Mark what changed. Put a block "Changed after the cold read" at the top of the page, with
each change as "was" and "now". Raise the visible revision number. Say in the update
message whether the explainer changed.
