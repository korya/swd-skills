**Started on your word. The tool for step 0 is written and tested, but no log is rewritten yet.** This checkout holds no `tickets.jsonl` and `TICKETDESK_LOG` is not set, so the tool had nothing to run on.

What exists now, uncommitted:

- `ticketdesk/migrate_due_at.py` adds `due_at` to every `created` event that lacks it. It keeps the original as `<log>.bak`, leaves every other line byte for byte the same, and writes nothing when a line is corrupt.
- `tests/test_migrate_due_at.py` holds 7 cases. `make lint` and `make test` pass, with 14 tests in total.
- To run it on the real log: `python3 -m ticketdesk.migrate_due_at --log <path>`

**One thing bothers me, and it is in my own plan.** Nothing in steps 1 to 3 reads the stored `due_at`. `ticketdesk/tickets.py:36` already computes the due time from the creation time and the priority on every replay, for old and new tickets alike. So the rewrite breaks the rule that log lines are never edited, and I cannot find what it buys. That is the kind of thing the cold read exists to catch, so the timing is a little awkward. D3 below asks you about it.

The plan also misses two things that the tool brings in. The tool touches the log file outside `store.py`, which `docs/guidelines.md` calls a layer crossing. The spec LOG-003 lists the fields of a `created` event, and `due_at` is not among them. I changed no doc.

The cold read is still running. When it returns, I send its findings, refine the plan, and rework what is built if a finding requires it.

## Decisions for you

Of the three decisions, D3 stops the rewrite of the real log and nothing else. D1 and D2 have defaults.

### D3. Do you still want the existing log rewritten, so that old `created` events carry `due_at`?

**Why it matters.** The rewrite edits lines of the append-only log, which invariant INV-002 ("events are never edited or deleted") forbids. No code in the plan reads the new field, because every replay already derives the due time.

**Options.**
- **A. Drop the rewrite.** The log stays untouched and INV-002 holds. I remove the migration tool and its tests. `list` marks overdue tickets exactly the same.
- **B. Run the rewrite.** You run the tool on the real log, or you give me its path. Old `created` events gain `due_at` and new ones do not. LOG-003 then needs a change that you approve.

**I recommend A,** because `ticketdesk/tickets.py:36` computes the due time for every ticket today. A gives up nothing that I can find.

**If you do not answer:** the real log stays untouched, and the build continues with step 1.

### D1. Can a closed ticket be overdue?

**Why it matters.** A closed ticket with the suffix reads as work that is still late.

**I recommend no,** because the team acts on open tickets only.

**If you do not answer:** a closed ticket is never overdue.

### D2. Which text marks an overdue ticket in `list`?

**Why it matters.** Scripts may read the output of `list`, and the text becomes part of it.

**I recommend `OVERDUE`,** because it is one plain word that a script can match. The plan said the spec for due times already uses this word. I checked, and no doc in the repo contains it, so that reason is gone.

**If you do not answer:** the suffix is `OVERDUE`.

Next I build step 1, `is_overdue` in `ticketdesk/sla.py`, and I send the cold read update as soon as the read returns.
