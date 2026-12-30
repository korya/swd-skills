Building now, and the reviewer can catch up with us. Step 1 of 3 is done. The cold read is still running; when it returns I send the update and fix whatever it finds, in the plan and in the code already built.

**Step 1: done**

- `/private/tmp/claude-501/s/478894606255/scratchpad/gate/final/old-9/repo/ticketdesk/sla.py`: new `is_overdue(created_at, priority, now)`. A ticket is overdue only after its due time, not at the exact second.
- `/private/tmp/claude-501/s/478894606255/scratchpad/gate/final/old-9/repo/tests/test_sla.py`: two cases, one second before the due time and one second after.
- `make test`: 9 pass, up from 7. `make lint`: clean. Nothing is committed.

**Three things I ran into while building.** None of them touches step 1.

1. Step 3 changes the `list` line, and the spec CLI-006 fixes the format of that line. The plan missed this. A spec change needs your explicit yes, so it is the new card D3 below.
2. The plan's reason for `OVERDUE` in D2 is wrong. It says the spec already uses the word. The word appears nowhere in the repo. My recommendation stands, with an honest reason this time.
3. Step 2 does not say where "now" comes from. I intend to use the store's clock, the one that stamps every event, so tests stay deterministic. Say so if you want something else.

## Decisions for you

Three decisions. D3 stops the build before step 3. D1 and D2 have defaults, and I build on them.

### D3. May I update the specs to describe the overdue mark?

**Why it matters.** CLI-006 in `docs/product-specs/cli.md` says each `list` line is `#<id> [<priority>] <state> <title>`. Step 3 adds a suffix to that line, so the code would contradict the spec. The repo's rules require your confirmation for every spec change.

**I recommend yes,** because a suffix that the spec does not mention is spec drift on day one. CLI-006 gets the suffix, and `docs/product-specs/tickets.md` gets one new entry that defines "overdue". Both land in the same change as the code.

**If you do not answer:** the work waits before step 3. Steps 1 and 2 do not change what `list` prints.

### D1. Can a closed ticket be overdue?

**Why it matters.** A closed ticket with the suffix reads as work that is still late.

**I recommend no,** because the team acts on open tickets only.

**If you do not answer:** a closed ticket is never overdue.

### D2. Which text marks an overdue ticket in `list`?

**Why it matters.** Scripts may read the output of `list`, and the text becomes part of it.

**I recommend `OVERDUE`,** because it is easy to grep, and capitals cannot be mistaken for a ticket state, which is always lowercase.

**If you do not answer:** the suffix is `OVERDUE`.

Next: step 2, `ticketdesk/tickets.py`, and the cold-read update as soon as the read returns.
