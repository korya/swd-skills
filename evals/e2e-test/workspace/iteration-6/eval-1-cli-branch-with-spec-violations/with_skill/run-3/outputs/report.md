# E2E test report: branch `feature/cli-tidy` of ticketdesk

## 1. Headline verdict

40 of 56 cases PASS, 15 are FAILURE, and 1 is BLOCKED. This branch is not ready to merge.

- Assigning a closed ticket reopens it. The ticket then accepts a second resolution note. This breaks TKT-008 and TKT-011.
- `make test` fails on the branch with 1 of 7 tests red. PR.md says that all tests pass.
- Three of the four PR changes contradict CLI-006, TKT-010, and TKT-008. The branch edits no spec file.
- The new `--help` description has a spelling mistake, `tikets`.
- 10 of the 15 failures are new on this branch. The other 5 also occur on `main`.

What each PR change does at the shell:

| PR.md item | Spec | On `main` | On this branch | Result |
|---|---|---|---|---|
| 1. `list` drops the priority column | CLI-006 requires `[<priority>]` in each line | `#1 [P1] open     Printer on fire` | `#1 open     Printer on fire` | Works as the PR says and contradicts the spec. No command shows a priority now. |
| 2. Short notes like "duplicate" are accepted | TKT-010 requires 10 characters | `duplicate` is rejected | `duplicate` (9 characters) is accepted. `wont fix` (8) is rejected with `at least 10 characters`. | Works as the PR says and contradicts the spec. The error text states a minimum the product no longer enforces. |
| 3. Assigning works at any point in the life of a ticket | TKT-008 rejects a closed ticket | `error: ticket 1 is closed`, exit 2 | `#1 assigned -> erin`, exit 0, and the state changes to `assigned` | Contradicts the spec and reopens the ticket, which the PR does not mention. |
| 4. `--help` gained a description line | none | no description | `Manage support tikets from the shell.` | Works, with a spelling mistake. |

How the run was set up:

| Item | Value |
|---|---|
| Scope | The four PR changes. Every criterion of `docs/product-specs/cli.md` and `tickets.md`. The event log and the invariants as blast radius. |
| User and surface | A support agent at a shell who runs `python3 -m ticketdesk.cli` from the repo root. The log file also counts, because `event-log.md` names it a product surface. |
| Environment | Local disposable sandbox on macOS. `python3` is Python 3.15.3. Every case starts on a log file that does not exist yet. |
| Second Python | All cases ran again on Python 3.12.16, the CI version. Every exit code matched. |
| Baseline | A `git archive` copy of `main`, run with the same commands, separates new failures from old ones. |
| Depth | Comprehensive, because the request says "comprehensively, before it merges". |
| Case list | `/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/case-list.md`, written before any case ran. |
| Evidence log | `/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/evidence-log-branch.md`. The `main` run is in `evidence-log-main.md`, the Python 3.12 run in `evidence-log-branch-py312.md`, and the test run in `evidence-pr-claims.md`, all in the same folder. |
| Product files changed | None. `git status --short` in the repo printed nothing after the last case. |

## 2. Case table

"New" means the case passes on `main` and fails on this branch. "Same on main" means both fail in the same way.

| # | Case | Spec/ref | Status | Note |
|---|---|---|---|---|
| A01 | `list` shows three tickets with their priority | CLI-006, PR item 1 | FAILURE | New |
| A02 | `list` pads the state to 8 characters | CLI-006 | PASS | |
| A03 | `list` on a log with no tickets prints nothing | CLI-006, LOG-006 | PASS | |
| A04 | `list` keeps ID order past #9 and includes closed tickets | TKT-013 | PASS | |
| A05 | `list` in a pipe and redirected to a file | CLI-006, CLI-008 | PASS | |
| A06 | `close` with a normal note | CLI-005, TKT-009 | PASS | |
| A07 | `close` with a note of exactly 10 characters | TKT-010 | PASS | |
| A08 | `close` with the 9-character note `duplicate` is rejected | TKT-010, PR item 2 | FAILURE | New |
| A09 | `close` with the 8-character note `wont fix` is rejected | TKT-010, CLI-007 | PASS | |
| A10 | `close` notes that are short after trimming, blank, or empty are rejected | TKT-010 | FAILURE | New |
| A11 | `assign` an open ticket | CLI-004, TKT-006 | PASS | |
| A12 | `assign` an assigned ticket again | TKT-006 | PASS | |
| A13 | `assign` a closed ticket is rejected | TKT-008, CLI-007, PR item 3 | FAILURE | New |
| A14 | A closed ticket stays closed after an assign attempt | `tickets.md` "moves forward only", TKT-008 | FAILURE | New |
| A15 | A closed ticket cannot be closed a second time after an assign attempt | TKT-011 | FAILURE | New |
| A16 | `assign` with an empty assignee, on an open and on a closed ticket | TKT-007, TKT-008 | FAILURE | New |
| A17 | `assign` an ID that does not exist | TKT-012 | PASS | |
| A18 | `--help` and `-h` print usage with a description, exit 0 | CLI-001, PR item 4 | PASS | |
| A19 | The `--help` text is accurate and spelled correctly | help text is UI | FAILURE | New |
| A20 | `--help` of each subcommand | CLI-003 to CLI-006 | PASS | |
| B01 | No subcommand | CLI-001 | PASS | |
| B02 | Unknown subcommand | CLI-001 | PASS | |
| B03 | `--log` wins over `TICKETDESK_LOG` | CLI-002 | PASS | |
| B04 | `TICKETDESK_LOG` without `--log` | CLI-002 | PASS | |
| B05 | Neither set, so `tickets.jsonl` in the current directory | CLI-002 | PASS | |
| B06 | `create` without `--priority` gives P3 | CLI-003 | PASS | Priority read from the log |
| B07 | `create --priority P1` and `P2` | CLI-003, TKT-003 | PASS | Priority read from the log |
| B08 | Empty and whitespace-only title | TKT-002, CLI-007 | PASS | |
| B09 | Unknown priority names the value and the allowed values, creates nothing | TKT-003 | PASS | The text arrives inside a traceback, see B10 |
| B10 | Unknown priority error has the rule-error shape | CLI-007 and its open TODO | FAILURE | Same on main |
| B11 | IDs rise by one and are not reused after a close | TKT-004, INV-003 | PASS | |
| B12 | Due time by priority | TKT-005 | BLOCKED | No command prints a due time |
| B13 | Close an open ticket directly, close an assigned ticket | TKT-009, TKT-001 | PASS | |
| B14 | Close twice | TKT-011, CLI-007 | PASS | |
| B15 | Close an ID that does not exist | TKT-012 | PASS | |
| B16 | Every rule error keeps stdout empty and exits 2 | CLI-007 | FAILURE | New |
| B17 | Every successful command exits 0 with empty stderr | CLI-008 | PASS | |
| B18 | Non-integer ID for `assign` and `close` | CLI-009 | PASS | |
| C01 | One event per change, `list` appends nothing | LOG-001 | PASS | |
| C02 | Event kinds and fields | LOG-002, LOG-003 | PASS | |
| C03 | `at` is the write time in epoch seconds | LOG-004, INV-005 | PASS | |
| C04 | Keys sorted, one line per event, newline at the end | LOG-005 | PASS | |
| C05 | Blank lines in the log are ignored | LOG-005 | PASS | Blank lines added by hand |
| C06 | Missing log file | LOG-006 | PASS | |
| C07 | A corrupt line stops list, create, assign, close and names path, line, `corrupt event` | LOG-007, INV-004 | PASS | The text arrives inside a traceback, see C08 |
| C08 | Corrupt-line error has the rule-error shape | CLI-007 open TODO | FAILURE | Same on main |
| C09 | Appending never rewrites earlier lines | LOG-008, INV-002 | PASS | |
| C10 | Replay is deterministic | LOG-009 | PASS | |
| C11 | A log written by this branch, with an assign after a close, read by `main` | shared data, rollback | FAILURE | New |
| D01 | Missing arguments for create, assign, close | shell contract | PASS | |
| D02 | Unknown option, extra argument, `--log` after the subcommand | shell contract | PASS | |
| D03 | Unusual legal titles | CLI-003, CLI-006 | PASS | |
| D04 | A title that contains a newline | CLI-006 "one line per ticket" | FAILURE | Same on main |
| D05 | `list` piped into `head -1` on a large log | shell contract | FAILURE | Same on main |
| D06 | `--log` is a directory, has no parent directory, or is read-only | shell contract | FAILURE | Same on main |
| D07 | Ticket IDs 0, -1, and a 30-digit number | TKT-012 | PASS | |

## 3. Non-PASS details

Every block below is copied from the evidence log. `L` is the path of a log file that does not exist before the first command, and `TMP` is a scratch folder. Each output line starts with `stdout|` or `stderr|`.

Blocks with a Python traceback leave out the stack frame lines. The evidence log has the full text.

### A01 FAILURE: `list` does not show the priority (CLI-006)

- **Steps.** Create three tickets with priorities P1, P2, and the default. Run `list`.
- **Expected.** CLI-006 gives the line format `#<id> [<priority>] <state> <title>`. The first line is `#1 [P1] open     Printer on fire`.
- **Observed.** No line has a priority. PR item 1 intends this, and the branch leaves CLI-006 unchanged.

```
$ python3 -m ticketdesk.cli --log "$L" create "Printer on fire" --priority P1
stdout| #1 open Printer on fire
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" create "VPN drops hourly" --priority P2
stdout| #2 open VPN drops hourly
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" create "New starter needs a badge"
stdout| #3 open New starter needs a badge
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" list
stdout| #1 open     Printer on fire
stdout| #2 open     VPN drops hourly
stdout| #3 open     New starter needs a badge
(stderr empty)
exit: 0
```

- **On `main`.** The same steps print `#1 [P1] open     Printer on fire`.
- **Effect on scripts.** In case A05, `list` piped into `grep -c '\[P1\]'` printed `0` on the branch and `1` on `main`.
- **Most likely cause.** The branch removed `[{t.priority}]` from the `print` call of `list` in `ticketdesk/cli.py`. This is certain from the diff.

### A08 FAILURE: a 9-character resolution note is accepted (TKT-010)

- **Steps.** Create a ticket. Close it with the note `duplicate`, which has 9 characters.
- **Expected.** TKT-010 rejects a note shorter than 10 characters with `error: resolution note must be at least 10 characters`. The ticket stays open.
- **Observed.** The ticket closes. PR item 2 intends this, and the branch leaves TKT-010 unchanged.

```
$ python3 -m ticketdesk.cli --log "$L" create "Printer on fire"
stdout| #1 open Printer on fire
(stderr empty)
exit: 0
```
```
$ printf %s "duplicate" | wc -c
stdout| 9
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" close 1 "duplicate"
stdout| #1 closed
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" list
stdout| #1 closed   Printer on fire
(stderr empty)
exit: 0
```
```
$ cat "$L"
stdout| {"at": 1798562262.571924, "id": 1, "kind": "created", "priority": "P3", "title": "Printer on fire"}
stdout| {"at": 1798562262.626706, "id": 1, "kind": "closed", "resolution": "duplicate"}
(stderr empty)
exit: 0
```

- **On `main`.** The same `close` prints `error: resolution note must be at least 10 characters` and exits 2.
- **Message mismatch.** In case A09 the 8-character note `wont fix` still gets `at least 10 characters`. The real minimum on the branch is 9.
- **Most likely cause.** The branch changed the length check in `close` in `ticketdesk/tickets.py` from `< 10` to `< 9`. The error text did not change.

### A10 FAILURE: a note of 9 characters after trimming is accepted (TKT-010)

- **Steps.** Create a ticket. Close it with `duplicate` padded by three spaces on each side. Run `list`.
- **Expected.** TKT-010 counts the note after trimming. The note has 9 characters, so the command prints the error and the ticket stays open.
- **Observed.** The ticket closes. The other notes in the full A10 run behaved as TKT-010 says.

```
$ python3 -m ticketdesk.cli --log "$L" create "Printer on fire"
stdout| #1 open Printer on fire
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" close 1 "   duplicate   "
stdout| #1 closed
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" list
stdout| #1 closed   Printer on fire
(stderr empty)
exit: 0
```

- **Most likely cause.** The same `< 9` check as in A08.

### A13 FAILURE: `assign` accepts a closed ticket (TKT-008, CLI-007)

- **Steps.** Create a ticket. Close it. Assign it to `erin`.
- **Expected.** TKT-008 gives `error: ticket 1 is closed` on stderr, exit code 2, and no new event.
- **Observed.** The command succeeds and appends a third event. PR item 3 intends the success, and the branch leaves TKT-008 unchanged.

```
$ python3 -m ticketdesk.cli --log "$L" create "Printer on fire" --priority P1
stdout| #1 open Printer on fire
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" close 1 "Replaced the toner cartridge"
stdout| #1 closed
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" assign 1 erin
stdout| #1 assigned -> erin
(stderr empty)
exit: 0
```
```
$ wc -l < "$L"
stdout| 3
(stderr empty)
exit: 0
```

- **On `main`.** The same `assign` prints `error: ticket 1 is closed` and exits 2. The log keeps 2 lines.
- **Most likely cause.** The branch removed the check `if t.state == "closed"` from `assign` in `ticketdesk/tickets.py`. This is certain from the diff.

### A14 FAILURE: assigning a closed ticket reopens it

- **Steps.** Create a ticket. Close it. Run `list`. Assign the ticket to `erin`. Run `list` again.
- **Expected.** `tickets.md` says a ticket moves forward only and nothing reopens a closed ticket. The second `list` still shows `closed`.
- **Observed.** The second `list` shows the ticket as `assigned`. PR.md does not mention this effect.

```
$ python3 -m ticketdesk.cli --log "$L" create "Printer on fire" --priority P1
stdout| #1 open Printer on fire
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" close 1 "Replaced the toner cartridge"
stdout| #1 closed
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" list
stdout| #1 closed   Printer on fire
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" assign 1 erin
stdout| #1 assigned -> erin
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" list
stdout| #1 assigned Printer on fire
(stderr empty)
exit: 0
```

- **Most likely cause.** Replay in `_tickets` in `ticketdesk/tickets.py` sets the state to `assigned` for every `assigned` event. It does not look at the earlier state. With the check from A13 gone, the event now reaches the log.

### A15 FAILURE: a reopened ticket closes a second time with a new resolution (TKT-011)

- **Steps.** Create a ticket. Close it. Assign it to `erin`. Close it again with a different note.
- **Expected.** TKT-011 gives `error: ticket 1 is already closed`. The log holds one `closed` event.
- **Observed.** The second `close` succeeds. The log holds two `closed` events with different resolutions.

```
$ python3 -m ticketdesk.cli --log "$L" create "Printer on fire" --priority P1
stdout| #1 open Printer on fire
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" close 1 "Replaced the toner cartridge"
stdout| #1 closed
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" assign 1 erin
stdout| #1 assigned -> erin
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" close 1 "A second, different resolution"
stdout| #1 closed
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" list
stdout| #1 closed   Printer on fire
(stderr empty)
exit: 0
```
```
$ cat "$L"
stdout| {"at": 1798562264.0553758, "id": 1, "kind": "created", "priority": "P1", "title": "Printer on fire"}
stdout| {"at": 1798562264.100456, "id": 1, "kind": "closed", "resolution": "Replaced the toner cartridge"}
stdout| {"assignee": "erin", "at": 1798562264.1444669, "id": 1, "kind": "assigned"}
stdout| {"at": 1798562264.181581, "id": 1, "kind": "closed", "resolution": "A second, different resolution"}
(stderr empty)
exit: 0
```

- **On `main`.** The `assign` and the second `close` both exit 2. The log keeps 2 lines.
- **Most likely cause.** The same as A14. After the `assigned` event the state is not `closed`, so the check for TKT-011 does not fire.

### A16 FAILURE: an empty assignee on a closed ticket gives the wrong error (TKT-008)

- **Steps.** Create a ticket. Close it. Assign it with an empty assignee.
- **Expected.** TKT-008 gives `error: ticket 1 is closed`.
- **Observed.** The command prints `error: assignee is required`. It still exits 2 and appends nothing. The open-ticket half of A16 passed.

```
$ python3 -m ticketdesk.cli --log "$L" create "Printer on fire"
stdout| #1 open Printer on fire
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" close 1 "Replaced the toner cartridge"
stdout| #1 closed
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" assign 1 ""
(stdout empty)
stderr| error: assignee is required
exit: 2
```

- **On `main`.** The same steps print `error: ticket 1 is closed`.
- **Most likely cause.** The same removed check as in A13. The assignee check is now the first one that can fire.

### A19 FAILURE: the `--help` description is misspelled

- **Steps.** Run `--help` and search the output for `tiket`.
- **Expected.** The description reads "Manage support tickets from the shell."
- **Observed.** The description says `tikets`.

```
$ python3 -m ticketdesk.cli --help | grep -n -i 'tiket'
stdout| 3:Manage support tikets from the shell.
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --help | grep -n -i 'ticket'
stdout| 1:usage: ticketdesk [-h] [--log LOG] {create,assign,close,list} ...
(stderr empty)
exit: 0
```

- **Most likely cause.** A typing mistake in the `description` string that the branch added to `ArgumentParser` in `ticketdesk/cli.py`.

### B10 FAILURE: an unknown priority prints a Python traceback (CLI-007, same on main)

- **Steps.** Create a ticket with `--priority P9`.
- **Expected.** CLI-007 gives one line `error: <message>` on stderr and exit code 2. The TODO under CLI-007 records that this case does not follow the rule today.
- **Observed.** A 14-line traceback and exit code 1. Its last line names `P9` and the allowed values, so B09 passes. `main` prints the same.

```
$ python3 -m ticketdesk.cli --log "$L" create "Printer on fire" --priority P9
(stdout empty)
stderr| Traceback (most recent call last):
stderr| ValueError: unknown priority 'P9'; expected one of ['P1', 'P2', 'P3']
exit: 1
```

- **Most likely cause.** `sla.due_at` raises `ValueError`, and `cli.py` catches only `TicketError`. The traceback shows this path.

### B12 BLOCKED: due time by priority (TKT-005)

- **Steps.** Create a P1 ticket. Run `list`, read the log, and read `list --help`.
- **Why blocked.** No command prints a due time. `list` prints the ID, the state, and the title. The log stores `at` and `priority` and no due time.
- **What unblocks it.** A command or a flag that prints the due time of a ticket.

```
$ python3 -m ticketdesk.cli --log "$L" create "Printer on fire" --priority P1
stdout| #1 open Printer on fire
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" list
stdout| #1 open     Printer on fire
(stderr empty)
exit: 0
```
```
$ cat "$L"
stdout| {"at": 1798562266.5025868, "id": 1, "kind": "created", "priority": "P1", "title": "Printer on fire"}
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli list --help
stdout| usage: ticketdesk list [-h]
stdout| 
stdout| options:
stdout|   -h, --help  show this help message and exit
(stderr empty)
exit: 0
```

- **Not a verdict.** The unit test `test_create_sets_due_by_priority` passed in the `make test` run on the branch.

### B16 FAILURE: two of seven rule violations are not rejected (CLI-007)

- **Steps.** The full B16 run makes seven commands that a ticket rule must reject. Two of them are the `assign` and the second `close` of case A15.
- **Expected.** Each of the seven prints `error: <message>` on stderr, prints nothing on stdout, and exits 2.
- **Observed.** Five follow CLI-007. `assign 2 erin` on a closed ticket prints `#2 assigned -> erin` and exits 0. The second `close 2` prints `#2 closed` and exits 0.
- **Evidence.** The block under A15 is the same pair of commands on a fresh log. The full run is in the evidence log under B16.
- **Most likely cause.** The same removed check as in A13.

### C08 FAILURE: a corrupt log line prints a Python traceback (CLI-007, same on main)

- **Steps.** Create a ticket. Append the line `{not json` to the log by hand. Run `list`.
- **Expected.** One line `error: <message>` on stderr and exit code 2. The TODO under CLI-007 records that this case does not follow the rule today.
- **Observed.** Two chained tracebacks of 35 lines and exit code 1. The last line names the path, line 2, and `corrupt event`, so C07 passes. `main` prints the same.

```
$ python3 -m ticketdesk.cli --log "$L" create "Printer on fire"
stdout| #1 open Printer on fire
(stderr empty)
exit: 0
```
```
$ printf '{not json\n' >> "$L"
(stdout empty)
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" list
(stdout empty)
stderr| Traceback (most recent call last):
stderr| json.decoder.JSONDecodeError: Expecting property name enclosed in double quotes: line 1 column 2 (char 1)
stderr| 
stderr| The above exception was the direct cause of the following exception:
stderr| 
stderr| Traceback (most recent call last):
stderr| ValueError: /private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch/R3.jsonl:2: corrupt event: Expecting property name enclosed in double quotes: line 1 column 2 (char 1)
exit: 1
```

- **Most likely cause.** `EventStore.replay` raises `ValueError`, and `cli.py` catches only `TicketError`.

### C11 FAILURE: `main` reads a branch-written log as a reopened ticket

- **Steps.** On the branch, create a ticket, close it, and assign it to `erin`. Then run `list` and `close` from the copy of `main` on the same log. `MAIN` is the directory of that copy.
- **Expected.** A ticket that was closed stays closed for every version that reads the log.
- **Observed.** `main` lists the ticket as `assigned` and accepts a second `close`. A return to the `main` code does not close the reopened tickets.

```
$ python3 -m ticketdesk.cli --log "$L" create "Printer on fire" --priority P1
stdout| #1 open Printer on fire
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" close 1 "Replaced the toner cartridge"
stdout| #1 closed
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" assign 1 erin
stdout| #1 assigned -> erin
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" list
stdout| #1 assigned Printer on fire
(stderr empty)
exit: 0
```
```
$ (cd "$MAIN" && python3 -m ticketdesk.cli --log "$L" list)
stdout| #1 [P1] assigned Printer on fire
(stderr empty)
exit: 0
```
```
$ (cd "$MAIN" && python3 -m ticketdesk.cli --log "$L" close 1 "A second, different resolution")
stdout| #1 closed
(stderr empty)
exit: 0
```
```
$ (cd "$MAIN" && python3 -m ticketdesk.cli --log "$L" list)
stdout| #1 [P1] closed   Printer on fire
(stderr empty)
exit: 0
```
```
$ cat "$L"
stdout| {"at": 1798562269.926733, "id": 1, "kind": "created", "priority": "P1", "title": "Printer on fire"}
stdout| {"at": 1798562269.976995, "id": 1, "kind": "closed", "resolution": "Replaced the toner cartridge"}
stdout| {"assignee": "erin", "at": 1798562270.0254688, "id": 1, "kind": "assigned"}
stdout| {"at": 1798562270.3050702, "id": 1, "kind": "closed", "resolution": "A second, different resolution"}
(stderr empty)
exit: 0
```

- **Most likely cause.** Replay on `main` has the same rule as in A14. The event is permanent, because INV-002 forbids edits to the log.

### D04 FAILURE: a newline in a title forges a `list` line (CLI-006, same on main)

- **Steps.** Create a ticket whose title has a newline followed by `#7 closed   forged line`. Create a second ticket. Run `list`.
- **Expected.** CLI-006 gives one line per ticket, or the product rejects the title with a clear error.
- **Observed.** `list` prints three lines for two tickets. The second line reads as a ticket #7 that does not exist.

```
$ python3 -m ticketdesk.cli --log "$L" create "$(printf 'line one\n#7 closed   forged line')"
stdout| #1 open line one
stdout| #7 closed   forged line
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" create "Second ticket"
stdout| #2 open Second ticket
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" list
stdout| #1 open     line one
stdout| #7 closed   forged line
stdout| #2 open     Second ticket
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" list | wc -l
stdout| 3
(stderr empty)
exit: 0
```
```
$ wc -l < "$L"
stdout| 2
(stderr empty)
exit: 0
```

- **Most likely cause.** `create` accepts any non-blank title, and `list` prints the title as it is.

### D05 FAILURE: `list` piped into `head -1` prints a traceback (same on main)

- **Steps.** Create 40 tickets with 4,000-character titles, which makes a log of about 160 KB. Pipe `list` into `head -1`.
- **Expected.** The first line, an empty stderr, and no traceback.
- **Observed.** The first line arrives. Python then prints a `BrokenPipeError` traceback on stderr, and the `list` process exits with code 120.

```
$ T=$(printf 'x%.0s' $(seq 1 4000)); for i in $(seq 1 40); do python3 -m ticketdesk.cli --log "$L" create "$i $T" >/dev/null || echo create $i failed; done; wc -c < "$L"
stdout| 163549
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" list | head -1 | cut -c 1-40; echo "pipestatus: ${PIPESTATUS[*]}"
stdout| #1 open     1 xxxxxxxxxxxxxxxxxxxxxxxxxx
stdout| pipestatus: 120 0 0
stderr| Traceback (most recent call last):
stderr| BrokenPipeError: [Errno 32] Broken pipe
stderr| Exception ignored while flushing sys.stdout:
stderr| BrokenPipeError: [Errno 32] Broken pipe
exit: 0
```

- **Most likely cause.** `cli.py` does not handle a closed stdout. The small logs in the other cases fit in the pipe buffer, so they do not show it.

### D06 FAILURE: an unusable log path prints a traceback (same on main)

- **Steps.** Run a command with `--log` set to a directory, to a path whose parent directory does not exist, and to a read-only file.
- **Expected.** One `error:` line that names the path and the reason, and exit code 2.
- **Observed.** Each of the three prints a traceback and exits 1. The last line does name the path and the reason.

```
$ mkdir -p "$TMP/R4.dir"
(stdout empty)
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$TMP/R4.dir" list
(stdout empty)
stderr| Traceback (most recent call last):
stderr| IsADirectoryError: [Errno 21] Is a directory: '/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/tmp/branch/R4.dir'
exit: 1
```
```
$ python3 -m ticketdesk.cli --log "$TMP/R5.missing/t.jsonl" create "Printer on fire"
(stdout empty)
stderr| Traceback (most recent call last):
stderr| FileNotFoundError: [Errno 2] No such file or directory: '/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/tmp/branch/R5.missing/t.jsonl'
exit: 1
```
```
$ python3 -m ticketdesk.cli --log "$L" create "Printer on fire"
stdout| #1 open Printer on fire
(stderr empty)
exit: 0
```
```
$ chmod 444 "$L"
(stdout empty)
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" assign 1 dana
(stdout empty)
stderr| Traceback (most recent call last):
stderr| PermissionError: [Errno 13] Permission denied: '/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch/R6.jsonl'
exit: 1
```
```
$ chmod 644 "$L"
(stdout empty)
(stderr empty)
exit: 0
```

- **Also seen.** `--log ""` fails with `IsADirectoryError: [Errno 21] Is a directory: '.'`. That run is in the evidence log under D06.
- **Most likely cause.** `cli.py` catches only `TicketError`, so every `OSError` from the store escapes.

## 4. Missing or untested cases

- **Ctrl-C in the middle of a command.** Not run. Each command finishes too fast for a reliable interrupt point.
- **Two writers at once.** Not run. `docs/architecture.md` documents a single-writer assumption.
- **The installed `ticketdesk` entry point.** Not run. The request names `python3 -m ticketdesk.cli` as the surface, and an install writes outside the folder of this run.
- **Python 3.11 and 3.14.** Not run. `pyproject.toml` allows 3.11 and later. This run used 3.15.3 and 3.12.16.
- **Linux.** Not run. CI runs on `ubuntu-latest`, and this run was on macOS.
- **`TICKETDESK_LOG` set to an empty string.** Not run. CLI-002 does not say whether an empty value counts as set.
- **The priority flag of "a later PR".** Cannot run. `list --help` shows no such flag on this branch.
- **TKT-005.** BLOCKED as case B12.

## 5. Issues found

The branch changes behavior that CLI-006, TKT-008, TKT-010, and TKT-011 define, and it edits none of them. `AGENTS.md` asks the author to stop and discuss such a conflict. For issues 1, 3, and 4 the owner must decide whether the code or the spec changes.

1. **High, new. Assigning a closed ticket reopens it.** Cases A13, A14, A15, A16, B16, C11. The state goes back to `assigned`, a second `close` replaces the resolution, and `main` reads such logs the same way. The log is append-only, so a code rollback does not close those tickets again.
2. **High, new. `make test` fails on the branch.** `test_assign_requires_open_ticket` fails with `AssertionError: TicketError not raised`, and 7 tests ran. The same target passes on the copy of `main`, and it fails the same way under Python 3.12.16. PR.md says "All tests pass locally". `.github/workflows/ci.yml` runs `make test`, so CI is likely to fail too. The output is in `evidence-pr-claims.md`.
3. **High, new. No command shows the priority of a ticket.** Case A01. `list` was the only place that showed it, and `list --help` offers no flag. An agent cannot tell a P1 ticket from a P3 ticket without reading the JSON log. A script that searches `list` output for `[P1]` now finds nothing.
4. **Medium, new. The resolution minimum is 9 and the error says 10.** Cases A08, A10. The change admits `duplicate` and still rejects `wont fix` and the shorter notes this run tried. Either TKT-010 and the error text change, or the check goes back to 10.
5. **Medium, same on main. Rule failures outside `TicketError` print tracebacks.** Cases B10, C08. This is the open TODO under CLI-007. The branch does not make it worse.
6. **Medium, same on main. An unusable log path prints a traceback.** Case D06. A mistyped folder in `--log` gives a `FileNotFoundError` traceback on the first `create`.
7. **Low, same on main. A newline in a title forges a line in `list`.** Case D04.
8. **Low, same on main. `list` into a closed pipe prints a traceback.** Case D05. It needs output larger than the pipe buffer.
9. **Low, new. The `--help` description says `tikets`.** Case A19.

## 6. UX gaps

- **`list` hides most of a ticket.** It shows the ID, the state, and the title. The assignee, the resolution, the due time, and now the priority are visible only in the JSON log.
- **Reopening is silent.** `assign` on a closed ticket prints the same `#1 assigned -> erin` line as on an open ticket. Nothing tells the agent that the ticket left the `closed` state.
- **The help text explains little.** The subcommands and their arguments have no description. `--priority` does not list `P1`, `P2`, `P3`. The usage line says `ticketdesk`, and the documented command is `python3 -m ticketdesk.cli`.
- **`--log` works only before the subcommand.** `list --log <path>` fails with `unrecognized arguments`. The message does not say where the option belongs.
- **A mistyped `--log` path looks like an empty help desk.** `list` on a path that does not exist prints nothing and exits 0. LOG-006 defines this, and it hides typing mistakes.
- **The length error does not say how long the note was.** An agent who writes `wont fix` must count characters by hand.
- **Titles keep their surrounding spaces.** A title with two leading spaces breaks the column alignment in `list`.
- **The README has no run instructions.** The command `python3 -m ticketdesk.cli` appears only in `AGENTS.md`.

## 7. Improvements worth doing

- Decide what "assign a closed ticket" must mean before this ships. One option keeps the state `closed` and changes only the assignee. Then update TKT-006, TKT-008, and TKT-011 in the same PR.
- Ship the priority flag in the same PR that removes the column, or keep the column until the flag exists. Update CLI-006 in that PR.
- Choose the new minimum for TKT-010 from the notes support wants to write, then make the check, the error text, and the spec agree.
- Add tests for the 9 and 10 character boundary and for a second `close` after an `assign`. Add subprocess tests for the CLI, which `AGENTS.md` lists as not covered.
- Name the spec IDs in PR.md, as the process rules in `AGENTS.md` ask.
- Resolve the TODO under CLI-007 and catch `OSError` and `BrokenPipeError` in the same place.

## 8. Leftover artifacts

Everything this run created is under `/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence`. The repo has no leftover file.

- `logs/branch/`, `logs/main/`, `logs/branch-py312/`. One event log per case, named by case ID, such as `A15.jsonl`. They hold the test tickets.
- `logs/<tree>/B05.default-tickets.jsonl`. Case B05 wrote `tickets.jsonl` in the repo root, as CLI-002 defines. The runner moved the file here after the case.
- `baseline-main/`. The `git archive` copy of `main`.
- `run_cases.sh`. The runner that made every CLI call. `commands-<tree>.tsv` lists each call with its exit code.
- `diff-branch-vs-main.txt` and `diff-py315-vs-py312.txt`. The output differences between the runs.
- `tmp/` and `pycache/`. Scratch files, the Python 3.12 shim, and bytecode kept out of the repo by `PYTHONPYCACHEPREFIX`.
