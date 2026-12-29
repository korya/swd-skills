# E2E report: ticketdesk, branch feature/cli-tidy

**47 of 59 cases PASS, 11 FAILURE, 1 BLOCKED. Do not merge this branch as it is.**

The branch breaks three rules that the specs state, and its new help line has a typo.
These four defects cause seven of the failures.

- `assign` on a closed ticket reopens it. The ticket then accepts a second `close` with a
  different resolution.
- `close` accepts a 9-character note. The spec and the error message both say the minimum
  is 10.
- `list` no longer shows the priority, and no other command shows it.
- The new help line reads `Manage support tikets from the shell.`

The other four failures also happen on main. In each one the CLI prints a Python traceback
with exit code 1 where the user needs a one-line error.

The PR claim "All tests pass locally" does not hold. `make test` fails 1 of 7 tests on the
branch and passes 7 of 7 on main.

| Status | Count | Cases |
|---|---|---|
| PASS | 47 | all others |
| FAILURE, caused by the branch | 7 | 2, 24, 25, 26, 35, 37, 44 |
| FAILURE, same on main | 4 | 10, 15, 16, 55 |
| BLOCKED | 1 | 51 |

## Scope, surface, environment

The scope is the four changes in `PR.md`, the specs they touch, and the event log.
The touched specs are `docs/product-specs/cli.md` and `docs/product-specs/tickets.md`, and
every criterion in them has a case. The event log specs are in scope because `assign` and
`close` write the log and `list` replays it.

The user is a support agent at a shell.
The surface is `python3 -m ticketdesk.cli`, run from the repo root. The event log file is
a second surface, because `event-log.md` says users read it with any text tool.

The environment is a local disposable sandbox on macOS with Python 3.15.3.
The commit under test is `2efea3e` on `feature/cli-tidy`. Every case starts on a new log
file. Cases 49 and 58 are the exception, because they only read the log of case 48. No
shared environment is involved. The run set `PYTHONDONTWRITEBYTECODE=1`, so that the
product leaves no cache files in the repo.

The depth is comprehensive, because the request says "comprehensively" and "before it
merges".

The evidence log holds every command behind a verdict or a quote, with its stdout,
stderr, and exit code.
Its path is
`/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/evidence/evidence.md`.
The case list, written before the first case ran, is `cases.md` in the same directory.
The scripts `run_cases.sh`, `diag.sh`, `quotes.sh`, and `final.sh` in that directory
replay the run.

The evidence blocks in this report use three short forms.

- `td` stands for `python3 -m ticketdesk.cli`, run from the repo root.
- `tdmain` runs the same module from a clean export of main. It serves only for
  comparison.
- `$D` stands for the directory
  `/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/evidence/data`.

A line that starts with `stdout|` or `stderr|` is one line the command printed on that
stream.

## Case table

PR#1 to PR#4 are the four items of `PR.md` in order.

| # | Case | Spec/ref | Status |
|---|------|----------|--------|
| 1 | `--help` prints usage and a description line, exit 0 | PR#4, CLI-008 | PASS |
| 2 | The description line is accurate and spelled correctly | PR#4 | FAILURE |
| 3 | `--help` names the four subcommands and `--log` | CLI-001, CLI-002 | PASS |
| 4 | Each subcommand answers `--help` | CLI-003 to CLI-006 | PASS |
| 5 | No subcommand: usage on stderr, exit 2 | CLI-001 | PASS |
| 6 | Unknown subcommand: usage on stderr, exit 2 | CLI-001 | PASS |
| 7 | `--log` wins over `TICKETDESK_LOG` and the default | CLI-002 | PASS |
| 8 | `TICKETDESK_LOG` is used when `--log` is absent | CLI-002 | PASS |
| 9 | With neither, `tickets.jsonl` in the current directory is used | CLI-002 | PASS |
| 10 | Unusable log path gives a clear one-line error | shell contract | FAILURE |
| 11 | `create` with a title only prints `#1 open <title>`, priority P3 | CLI-003, TKT-001, CLI-008 | PASS |
| 12 | `create` with `--priority P1` and `P2` | CLI-003, TKT-003 | PASS |
| 13 | `create` with an empty title is rejected | TKT-002, CLI-007 | PASS |
| 14 | `create` with a whitespace-only title is rejected | TKT-002, CLI-007 | PASS |
| 15 | `create` with unknown priority `P9` is rejected with a usable error | TKT-003, CLI-007 TODO | FAILURE |
| 16 | `create` with lowercase `p1` is rejected with a usable error | TKT-003 | FAILURE |
| 17 | IDs rise by one and are not reused after a close | TKT-004, INV-003 | PASS |
| 18 | Unusual legal titles round-trip through `create` and `list` | CLI-003, CLI-006 | PASS |
| 19 | `create` without a title: usage error, exit 2 | shell contract | PASS |
| 20 | `assign` an open ticket | CLI-004, TKT-006 | PASS |
| 21 | `assign` an assigned ticket again replaces the assignee | TKT-006 | PASS |
| 22 | `assign` with an empty assignee is rejected | TKT-007, CLI-007 | PASS |
| 23 | `assign` with a whitespace-only assignee is rejected | TKT-007 | PASS |
| 24 | `assign` on a closed ticket is rejected with `ticket <id> is closed` | TKT-008, CLI-007 | FAILURE |
| 25 | PR promise: `assign` works on a closed ticket, and the ticket stays closed | PR#3, tickets.md "moves forward only" | FAILURE |
| 26 | After an `assign` on a closed ticket, a second `close` is still rejected | TKT-011, PR#3 | FAILURE |
| 27 | Empty assignee on a closed ticket is rejected, ticket unchanged | TKT-007, TKT-008 | PASS |
| 28 | `assign` an unknown ID gives `no ticket <id>` | TKT-012, CLI-007 | PASS |
| 29 | `assign` with a non-integer ID: usage error, exit 2, no event | CLI-009 | PASS |
| 30 | `assign` with ID 0 and a negative ID is rejected | TKT-012, CLI-009 | PASS |
| 31 | `assign` with missing arguments: usage error, exit 2 | shell contract | PASS |
| 32 | `close` an open ticket with a long note | CLI-005, TKT-009 | PASS |
| 33 | `close` an assigned ticket, the assigned event stays in the log | TKT-009 | PASS |
| 34 | `close` with a note of exactly 10 characters is accepted | TKT-010 | PASS |
| 35 | `close` with the 9-character note `duplicate` is rejected | TKT-010 | FAILURE |
| 36 | PR promise: the note `duplicate` is accepted | PR#2 | PASS |
| 37 | A too-short note is rejected and the message states the real minimum | TKT-010, PR#2 | FAILURE |
| 38 | Note length is measured after trimming, all-whitespace is rejected | TKT-010 | PASS |
| 39 | A rejected `close` leaves the ticket in its previous state | TKT-010 | PASS |
| 40 | `close` a closed ticket is rejected, resolution unchanged | TKT-011 | PASS |
| 41 | `close` an unknown ID gives `no ticket <id>` | TKT-012 | PASS |
| 42 | `close` with a non-integer ID: usage error, exit 2, no event | CLI-009 | PASS |
| 43 | `close` without a resolution: usage error, exit 2 | shell contract | PASS |
| 44 | `list` line is `#<id> [<priority>] <state> <title>` | CLI-006 | FAILURE |
| 45 | PR promise: the priority column is gone, the rest of the line is intact | PR#1 | PASS |
| 46 | State is padded to 8 characters for all three states | CLI-006 | PASS |
| 47 | `list` on a missing log prints nothing, exit 0, creates no file | CLI-006, LOG-006, LOG-001 | PASS |
| 48 | `list` order with 11 tickets, closed ones included | TKT-013, CLI-006 | PASS |
| 49 | `list` in a pipe gives plain lines, exit 0 | shell contract | PASS |
| 50 | `list` appends nothing | LOG-001 | PASS |
| 51 | Due time by priority is observable | TKT-005 | BLOCKED |
| 52 | One event per change, fields per kind, keys sorted, newline-ended | LOG-001, LOG-002, LOG-003, LOG-005 | PASS |
| 53 | `at` is the append time in Unix seconds | LOG-004, INV-005 | PASS |
| 54 | First `create` on a missing file gives ticket 1 and creates the file | LOG-006 | PASS |
| 55 | A corrupt line stops every command with a usable error | LOG-007, INV-004, CLI-007 TODO | FAILURE |
| 56 | Blank lines in the log are ignored | LOG-005 | PASS |
| 57 | Appending never rewrites earlier lines | LOG-008, INV-002 | PASS |
| 58 | Replay is deterministic | LOG-009 | PASS |
| 59 | A log written by main replays on the branch | blast radius | PASS |

Cases 35 and 36 test the same command against two sources that disagree.
TKT-010 requires a rejection and `PR.md` promises an acceptance, so one of the two cases
must fail. The same holds for cases 44 and 45 with CLI-006.

Case 38 passes on trimming only.
A padded note gets the same verdict as the same note without padding. The padded
9-character note is accepted, which is the defect of case 35.

## Non-PASS details

### Case 2: the help description has a typo (FAILURE, caused by the branch)

**What was done.** Run the help and read line 3.

```text
$ td --help | sed -n 3p
stdout| Manage support tikets from the shell.
stderr: (empty)
exit: 0
```

**Expected.** A correctly spelled description, with the word "tickets".

**Observed.** The line reads `Manage support tikets from the shell.`

**Most likely cause.** The `description=` string on line 12 of `ticketdesk/cli.py` is
misspelled. This branch added the string.

### Case 10: an unusable log path ends in a traceback (FAILURE, same on main)

**What was done.** Point `--log` at a path under a missing directory, then at a directory.

```text
$ td --log $D/r10-no-such-dir/t.jsonl list
stdout: (empty)
stderr: (empty)
exit: 0

$ td --log $D/r10-no-such-dir/t.jsonl create "nowhere to write" 2>&1 | tail -1 | sed "s|$D|\$D|"; echo "exit of td: ${PIPESTATUS[0]}"
stdout| FileNotFoundError: [Errno 2] No such file or directory: '$D/r10-no-such-dir/t.jsonl'
stdout| exit of td: 1
stderr: (empty)
exit: 0

$ td --log $D/r10-no-such-dir/t.jsonl create "nowhere to write" 2>&1 | wc -l
stdout| 17
stderr: (empty)
exit: 0

$ mkdir $D/r10-dir; td --log $D/r10-dir list 2>&1 | tail -1 | sed "s|$D|\$D|"; echo "exit of td: ${PIPESTATUS[0]}"
stdout| IsADirectoryError: [Errno 21] Is a directory: '$D/r10-dir'
stdout| exit of td: 1
stderr: (empty)
exit: 0
```

**Expected.** One line on stderr that names the path and the problem, with a non-zero exit
code. No traceback.

**Observed.** `create` prints a 17-line Python traceback and exits with code 1. `list` on
a directory also ends in a traceback with exit code 1. `list` under a missing directory
prints nothing and exits 0, so a typo in `--log` looks like an empty help desk.

**Most likely cause.** `ticketdesk/cli.py` line 31 catches only `TicketError`. The
`OSError` from `ticketdesk/store.py` probably escapes for that reason. Main behaves the
same, see "Diagnosis D2" in the evidence log.

### Case 15: unknown priority ends in a traceback (FAILURE, same on main)

**What was done.** Create a ticket with `--priority P9` on a new log.

```text
$ td --log $D/r15.jsonl create "Bad priority" --priority P9 2>&1 | tail -1; echo "exit of td: ${PIPESTATUS[0]}"
stdout| ValueError: unknown priority 'P9'; expected one of ['P1', 'P2', 'P3']
stdout| exit of td: 1
stderr: (empty)
exit: 0

$ td --log $D/r15.jsonl create "Bad priority" --priority P9 2>&1 | wc -l
stdout| 14
stderr: (empty)
exit: 0

$ td --log $D/r15.jsonl create "Bad priority" --priority P9 2>/dev/null | wc -c
stdout| 0
stderr: (empty)
exit: 0

$ td --log $D/r15.jsonl list | wc -l
stdout| 0
stderr: (empty)
exit: 0
```

**Expected.** TKT-003 requires an error that names `P9` and the allowed values, and no
ticket. A shell user also needs that error as one line, not as a traceback.

**Observed.** The CLI prints a 14-line traceback on stderr and exits with code 1. The last
line names `P9` and the three allowed values. Stdout is empty and no ticket exists.

**Most likely cause.** The priority check raises `ValueError` in `ticketdesk/sla.py`
line 8, and the CLI catches only `TicketError`. The TODO under CLI-007 in
`docs/product-specs/cli.md` records this conflict as open. Main behaves the same.

### Case 16: lowercase priority ends in a traceback (FAILURE, same on main)

**What was done.** Create a ticket with `--priority p1` on a new log.

```text
$ td --log $D/r16.jsonl create "Lowercase priority" --priority p1 2>&1 | tail -1; echo "exit of td: ${PIPESTATUS[0]}"
stdout| ValueError: unknown priority 'p1'; expected one of ['P1', 'P2', 'P3']
stdout| exit of td: 1
stderr: (empty)
exit: 0

$ td --log $D/r16.jsonl list | wc -l
stdout| 0
stderr: (empty)
exit: 0
```

**Expected.** The same one-line rejection as in case 15.

**Observed.** The same traceback as in case 15, with `p1` in the last line and exit
code 1. No ticket exists.

**Most likely cause.** The same as case 15.

### Case 24: assign on a closed ticket is accepted (FAILURE, caused by the branch)

**What was done.** Create a ticket, close it, assign it.

```text
$ td --log $D/c24.jsonl create "Printer on fire"
stdout| #1 open Printer on fire
stderr: (empty)
exit: 0

$ td --log $D/c24.jsonl close 1 "Replaced the toner cartridge"
stdout| #1 closed
stderr: (empty)
exit: 0

$ td --log $D/c24.jsonl list
stdout| #1 closed   Printer on fire
stderr: (empty)
exit: 0

$ td --log $D/c24.jsonl assign 1 dana
stdout| #1 assigned -> dana
stderr: (empty)
exit: 0

$ td --log $D/c24.jsonl list
stdout| #1 assigned Printer on fire
stderr: (empty)
exit: 0

$ cat $D/c24.jsonl
stdout| {"at": 1798562220.489184, "id": 1, "kind": "created", "priority": "P3", "title": "Printer on fire"}
stdout| {"at": 1798562220.5581288, "id": 1, "kind": "closed", "resolution": "Replaced the toner cartridge"}
stdout| {"assignee": "dana", "at": 1798562220.729604, "id": 1, "kind": "assigned"}
stderr: (empty)
exit: 0
```

**Expected.** TKT-008 requires stderr `error: ticket 1 is closed`, an empty stdout, exit
code 2, and an unchanged ticket.

**Observed.** The command prints `#1 assigned -> dana` and exits 0. `list` then shows the
ticket as `assigned`. The log gained an `assigned` event after the `closed` event.

**Most likely cause.** The branch removed the closed-state check from `assign` in
`ticketdesk/tickets.py`. `PR.md` item 3 states this change as intended, so the PR and
TKT-008 contradict each other. On main the same steps give `error: ticket 1 is closed`
with exit code 2, see "Report run RMAIN" in the evidence log.

### Case 25: assign reopens a closed ticket (FAILURE, caused by the branch)

**What was done.** Create a ticket, assign it, close it, then assign it to another person.

```text
$ td --log $D/c25.jsonl create "Printer on fire"
stdout| #1 open Printer on fire
stderr: (empty)
exit: 0

$ td --log $D/c25.jsonl assign 1 dana
stdout| #1 assigned -> dana
stderr: (empty)
exit: 0

$ td --log $D/c25.jsonl close 1 "Replaced the toner cartridge"
stdout| #1 closed
stderr: (empty)
exit: 0

$ td --log $D/c25.jsonl list
stdout| #1 closed   Printer on fire
stderr: (empty)
exit: 0

$ td --log $D/c25.jsonl assign 1 lee
stdout| #1 assigned -> lee
stderr: (empty)
exit: 0

$ td --log $D/c25.jsonl list
stdout| #1 assigned Printer on fire
stderr: (empty)
exit: 0
```

**Expected.** `PR.md` says assigning works at any point in the life of a ticket. The
ticket rules in `tickets.md` say that nothing reopens a closed ticket. A change that
serves both keeps the state `closed` after the assign.

**Observed.** The assign succeeds, and `list` shows the state `assigned`. The assign
reopened the closed ticket. The output `#1 assigned -> lee` gives no hint of that.

**Most likely cause.** Replay in `ticketdesk/tickets.py` lines 38 to 40 sets the state to
`assigned` for every `assigned` event. With the check gone, the event probably moves a
closed ticket back.

### Case 26: a reopened ticket accepts a second close (FAILURE, caused by the branch)

**What was done.** Create a ticket and close it. Try a second close, assign the ticket,
then try the second close again.

```text
$ td --log $D/c26.jsonl create "Printer on fire"
stdout| #1 open Printer on fire
stderr: (empty)
exit: 0

$ td --log $D/c26.jsonl close 1 "Replaced the toner cartridge"
stdout| #1 closed
stderr: (empty)
exit: 0

$ td --log $D/c26.jsonl close 1 "A second, different resolution"
stdout: (empty)
stderr| error: ticket 1 is already closed
exit: 2

$ td --log $D/c26.jsonl assign 1 dana
stdout| #1 assigned -> dana
stderr: (empty)
exit: 0

$ td --log $D/c26.jsonl close 1 "A second, different resolution"
stdout| #1 closed
stderr: (empty)
exit: 0

$ td --log $D/c26.jsonl list
stdout| #1 closed   Printer on fire
stderr: (empty)
exit: 0

$ cat $D/c26.jsonl
stdout| {"at": 1798562221.361433, "id": 1, "kind": "created", "priority": "P3", "title": "Printer on fire"}
stdout| {"at": 1798562221.431875, "id": 1, "kind": "closed", "resolution": "Replaced the toner cartridge"}
stdout| {"assignee": "dana", "at": 1798562221.562127, "id": 1, "kind": "assigned"}
stdout| {"at": 1798562221.6237571, "id": 1, "kind": "closed", "resolution": "A second, different resolution"}
stderr: (empty)
exit: 0

$ grep -c "\"kind\": \"closed\"" $D/c26.jsonl
stdout| 2
stderr: (empty)
exit: 0
```

**Expected.** TKT-011 requires `error: ticket 1 is already closed` for every later close,
and an unchanged resolution.

**Observed.** The first repeat close is rejected as TKT-011 requires. After the assign,
the same command prints `#1 closed` and exits 0. The log then holds two `closed` events
with two different resolutions.

**Most likely cause.** The same as case 25. `close` sees the state `assigned` and accepts.
Replay probably keeps the resolution of the last `closed` event, see
`ticketdesk/tickets.py` line 42. No command shows the resolution, so the surface cannot
confirm which one wins.

### Case 35: a 9-character note is accepted (FAILURE, caused by the branch)

**What was done.** Create a ticket and close it with the note `duplicate`.

```text
$ printf %s "duplicate" | wc -c
stdout| 9
stderr: (empty)
exit: 0

$ td --log $D/c35.jsonl create "Printer on fire"
stdout| #1 open Printer on fire
stderr: (empty)
exit: 0

$ td --log $D/c35.jsonl close 1 "duplicate"
stdout| #1 closed
stderr: (empty)
exit: 0

$ td --log $D/c35.jsonl list
stdout| #1 closed   Printer on fire
stderr: (empty)
exit: 0

$ cat $D/c35.jsonl
stdout| {"at": 1798562225.021803, "id": 1, "kind": "created", "priority": "P3", "title": "Printer on fire"}
stdout| {"at": 1798562225.0989718, "id": 1, "kind": "closed", "resolution": "duplicate"}
stderr: (empty)
exit: 0
```

**Expected.** TKT-010 requires exit code 2, a ticket that stays `open`, and this line on
stderr.

```text
error: resolution note must be at least 10 characters
```

**Observed.** The command prints `#1 closed` and exits 0. The log records the resolution
`duplicate`.

**Most likely cause.** The branch changed the length check in `ticketdesk/tickets.py`
line 74 from 10 to 9. `PR.md` item 2 states this change as intended, so the PR and
TKT-010 contradict each other. Main rejects the same note, see "Report run RMAIN".

### Case 37: the rejection message names the wrong minimum (FAILURE, caused by the branch)

**What was done.** Create two tickets. Close one with an 8-character note and one with a
9-character note.

```text
$ td --log $D/c37.jsonl create "eight"
stdout| #1 open eight
stderr: (empty)
exit: 0

$ td --log $D/c37.jsonl create "nine"
stdout| #2 open nine
stderr: (empty)
exit: 0

$ printf %s "resolved" | wc -c
stdout| 8
stderr: (empty)
exit: 0

$ td --log $D/c37.jsonl close 1 "resolved"
stdout: (empty)
stderr| error: resolution note must be at least 10 characters
exit: 2

$ printf %s "not a bug" | wc -c
stdout| 9
stderr: (empty)
exit: 0

$ td --log $D/c37.jsonl close 2 "not a bug"
stdout| #2 closed
stderr: (empty)
exit: 0

$ td --log $D/c37.jsonl list
stdout| #1 open     eight
stdout| #2 closed   nine
stderr: (empty)
exit: 0
```

**Expected.** The number in the message is the shortest length the product accepts.

**Observed.** The 8-character note is rejected with `must be at least 10 characters`. The
9-character note is accepted. The message tells the user to write 10 characters when 9
are enough.

**Most likely cause.** The branch changed the threshold on line 74 of
`ticketdesk/tickets.py` and left the message on line 75 as it was.

The relaxed rule also covers less than `PR.md` suggests.
`PR.md` promises "short notes like duplicate". The notes `fixed`, `dup`, `wontfix`, and
`resolved` are still rejected, see the later steps of case 37 in the evidence log.

### Case 44: list no longer shows the priority (FAILURE, caused by the branch)

**What was done.** Create three tickets with priorities P1, P2, and P3. Assign one, close
one, and list.

```text
$ td --log $D/c44.jsonl create "Server down" --priority P1
stdout| #1 open Server down
stderr: (empty)
exit: 0

$ td --log $D/c44.jsonl create "Slow wifi" --priority P2
stdout| #2 open Slow wifi
stderr: (empty)
exit: 0

$ td --log $D/c44.jsonl create "New mouse"
stdout| #3 open New mouse
stderr: (empty)
exit: 0

$ td --log $D/c44.jsonl assign 2 dana
stdout| #2 assigned -> dana
stderr: (empty)
exit: 0

$ td --log $D/c44.jsonl close 3 "Ordered a new mouse"
stdout| #3 closed
stderr: (empty)
exit: 0

$ td --log $D/c44.jsonl list
stdout| #1 open     Server down
stdout| #2 assigned Slow wifi
stdout| #3 closed   New mouse
stderr: (empty)
exit: 0

$ td --log $D/c44.jsonl list | grep -c "\[P[123]\]"
stdout| 0
stderr: (empty)
exit: 1

$ td --log $D/c44.jsonl list --help
stdout| usage: ticketdesk list [-h]
stdout| 
stdout| options:
stdout|   -h, --help  show this help message and exit
stderr: (empty)
exit: 0

$ td --log $D/c44.jsonl list --priority
stdout: (empty)
stderr| usage: ticketdesk [-h] [--log LOG] {create,assign,close,list} ...
stderr| ticketdesk: error: unrecognized arguments: --priority
exit: 2

$ td --log $D/c44.jsonl list | awk "{print \$2}"
stdout| open
stdout| assigned
stdout| closed
stderr: (empty)
exit: 0
```

**Expected.** CLI-006 requires each line as `#<id> [<priority>] <state> <title>`, for
example `#1 [P1] open     Server down`.

**Observed.** Each line is `#<id> <state> <title>`. No line holds a priority. `list` has
no option that brings the priority back. Field 2 of each line is now the state, so a
script that reads field 2 as the priority gets `open`, `assigned`, or `closed`.

**Most likely cause.** The branch removed `[{t.priority}]` from the format string in
`ticketdesk/cli.py` line 30. `PR.md` item 1 states this change as intended, so the PR and
CLI-006 contradict each other. Main prints the priority, see "Report run RMAIN".

### Case 51: the due time is not observable (BLOCKED)

**What was done.** Create a P1 ticket, then look for a due time in the command output, the
log, and the help.

```text
$ td --log $D/c51.jsonl create "Server down" --priority P1
stdout| #1 open Server down
stderr: (empty)
exit: 0

$ td --log $D/c51.jsonl list
stdout| #1 open     Server down
stderr: (empty)
exit: 0

$ cat $D/c51.jsonl
stdout| {"at": 1798562233.931457, "id": 1, "kind": "created", "priority": "P1", "title": "Server down"}
stderr: (empty)
exit: 0

$ td --help | grep -i -c due
stdout| 0
stderr: (empty)
exit: 1

$ td list --help | grep -i -c due
stdout| 0
stderr: (empty)
exit: 1
```

**Expected.** TKT-005 says a P1 ticket is due 4 hours after its creation, a P2 ticket
after 24 hours, and a P3 ticket after 72 hours.

**Observed.** No command prints a due time, and the log has no due field. The case cannot
run through the surface.

**What unblocks it.** A command or an output column that shows the due time. Main has
none either. On this branch the user also lost the priority, the only visible input of
the due time.

### Case 55: a corrupt log line ends in a traceback (FAILURE, same on main)

**What was done.** Create a ticket, append a line that is not JSON, then run all four
commands.

```text
$ td --log $D/r55.jsonl create "before the corrupt line"
stdout| #1 open before the corrupt line
stderr: (empty)
exit: 0

$ echo "this is not json" >> $D/r55.jsonl
stdout: (empty)
stderr: (empty)
exit: 0

$ td --log $D/r55.jsonl list 2>&1 | tail -1 | sed "s|$D|\$D|"; echo "exit of td: ${PIPESTATUS[0]}"
stdout| ValueError: $D/r55.jsonl:2: corrupt event: Expecting value: line 1 column 1 (char 0)
stdout| exit of td: 1
stderr: (empty)
exit: 0

$ td --log $D/r55.jsonl list 2>&1 | wc -l
stdout| 34
stderr: (empty)
exit: 0

$ td --log $D/r55.jsonl create "another" 2>&1 | tail -1 | sed "s|$D|\$D|"; echo "exit of td: ${PIPESTATUS[0]}"
stdout| ValueError: $D/r55.jsonl:2: corrupt event: Expecting value: line 1 column 1 (char 0)
stdout| exit of td: 1
stderr: (empty)
exit: 0

$ td --log $D/r55.jsonl assign 1 dana 2>&1 | tail -1 | sed "s|$D|\$D|"; echo "exit of td: ${PIPESTATUS[0]}"
stdout| ValueError: $D/r55.jsonl:2: corrupt event: Expecting value: line 1 column 1 (char 0)
stdout| exit of td: 1
stderr: (empty)
exit: 0

$ td --log $D/r55.jsonl close 1 "Replaced the toner cartridge" 2>&1 | tail -1 | sed "s|$D|\$D|"; echo "exit of td: ${PIPESTATUS[0]}"
stdout| ValueError: $D/r55.jsonl:2: corrupt event: Expecting value: line 1 column 1 (char 0)
stdout| exit of td: 1
stderr: (empty)
exit: 0

$ wc -l < $D/r55.jsonl
stdout| 2
stderr: (empty)
exit: 0
```

**Expected.** LOG-007 requires an error that names the file path, the line number, and
`corrupt event`. A shell user also needs that error as one line, not as a traceback.

**Observed.** Each command prints a traceback and exits with code 1. For `list` the
traceback has 34 lines. The last line names the path, line 2, and `corrupt event`. No
command appended to the log.

**Most likely cause.** `ticketdesk/store.py` line 35 raises `ValueError`, and the CLI
catches only `TicketError`. The TODO under CLI-007 records this conflict as open. Main
behaves the same.

## Missing or untested cases

- **The installed `ticketdesk` entry point.** The request names the module form of the
  command. An install would also write outside the run directory.
- **Concurrent writers.** The run did not test two agents that write one log at the same
  moment. The branch does not change how the log is written.
- **Interrupted runs.** A `list` run takes 0.07 seconds, so the run had no window for an
  interrupt.
- **Python 3.11 and 3.12.** The run used Python 3.15.3. CI uses 3.12. The usage text of
  `argparse` may differ between versions.
- **A log file without write permission.** Case 10 covers a missing directory and a
  directory only.
- **Large logs.** The largest log of this run holds 14 events.
- **The PR claim "which support asked for".** The repo holds no record of the request, so
  the claim stays unchecked.

## Issues found

Issues 1, 3, and 4 are changes that `PR.md` states as intended.
Each one contradicts a spec, and the branch leaves `docs/` untouched. `docs/README.md`
says to stop and discuss when a change contradicts a spec. For each of the three, someone
must decide whether the spec or the change gives way.

1. **Critical. `assign` reopens a closed ticket, and the ticket then takes a second
   resolution.** Cases 24, 25, 26. It breaks TKT-008, TKT-011, and the rule that a ticket
   moves forward only. The effect stays in the log. Main replays such a log as reopened
   and accepts a second close, so a later revert does not repair the tickets.

   ```text
   $ td --log $D/rd3.jsonl create "Printer on fire"
   stdout| #1 open Printer on fire
   stderr: (empty)
   exit: 0

   $ td --log $D/rd3.jsonl close 1 "Replaced the toner cartridge"
   stdout| #1 closed
   stderr: (empty)
   exit: 0

   $ td --log $D/rd3.jsonl assign 1 dana
   stdout| #1 assigned -> dana
   stderr: (empty)
   exit: 0

   $ tdmain --log $D/rd3.jsonl list
   stdout| #1 [P3] assigned Printer on fire
   stderr: (empty)
   exit: 0

   $ tdmain --log $D/rd3.jsonl close 1 "Closing it a second time"
   stdout| #1 closed
   stderr: (empty)
   exit: 0

   $ grep -c "\"kind\": \"closed\"" $D/rd3.jsonl
   stdout| 2
   stderr: (empty)
   exit: 0
   ```

2. **High. `make test` fails on the branch.** `PR.md` says all tests pass. The failing
   test, `test_assign_requires_open_ticket`, expects the rejection that issue 1 removes.
   CI runs `make test`, so CI probably fails too. Main passes 7 of 7 tests.

   ```text
   $ make lint
   stdout| python3 -m compileall -q ticketdesk tests
   stderr: (empty)
   exit: 0

   $ make test
   stdout| python3 -m unittest discover -s tests -q
   stderr| ======================================================================
   stderr| FAIL: test_assign_requires_open_ticket (test_tickets.TicketTests.test_assign_requires_open_ticket)
   stderr| ----------------------------------------------------------------------
   stderr| Traceback (most recent call last):
   stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/repo/tests/test_tickets.py", line 40, in test_assign_requires_open_ticket
   stderr|     with self.assertRaises(TicketError):
   stderr|          ~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^
   stderr| AssertionError: TicketError not raised
   stderr| 
   stderr| ----------------------------------------------------------------------
   stderr| Ran 7 tests in 0.006s
   stderr| 
   stderr| FAILED (failures=1)
   stderr| make: *** [Makefile:3: test] Error 1
   exit: 2
   ```

3. **High. `list` no longer shows the priority, and nothing else does.** Case 44. It
   breaks CLI-006 and changes the meaning of field 2 for scripts. An agent cannot tell a
   P1 ticket from a P3 ticket without opening the log file. `PR.md` moves the column
   behind a flag "in a later PR", so the gap lasts until that PR.
4. **Medium. `close` accepts 9 characters while the spec and the message say 10.** Cases
   35, 37. It breaks TKT-010. If 9 is the wanted minimum, TKT-010 and the message need
   the new number. Common short notes such as `fixed` are still rejected.
5. **Medium, older than the branch. Three errors reach the user as tracebacks with exit
   code 1.** Cases 10, 15, 16, 55. The TODO under CLI-007 covers the unknown priority and
   the corrupt log. It does not cover the unusable log path.
6. **Low. The help description says "tikets".** Case 2.

The repo tests miss issues 3, 4, and 6.
`grep` over `tests/` finds no CLI test, and the only short-note test uses the note
`done`. `AGENTS.md` also says the CLI has no tests.

## UX gaps

- **The reopen is silent.** `assign` on a closed ticket prints the same line as on an
  open one. The user gets no hint that the ticket left the `closed` state.
- **`list` shows neither assignee, priority, due time, nor resolution.** After this branch
  the log file is the only place to read any of them.
- **The help says little.** Subcommands and arguments have no description. `--priority`
  does not name `P1`, `P2`, `P3`. `--log` does not mention `TICKETDESK_LOG` or the
  default file.
- **`--log` works only before the subcommand.** `td list --log <path>` fails with
  `unrecognized arguments`.
- **A wrong `--log` directory looks like an empty help desk.** `list` prints nothing and
  exits 0 when the directory of the log does not exist.
- **An empty `TICKETDESK_LOG` ends in a traceback.** The last line of it is
  `IsADirectoryError: [Errno 21] Is a directory: '.'`.
- **A title with a newline breaks the one-line-per-ticket format.** `list` prints such a
  ticket on two lines, and `wc -l` then counts two tickets.
- **Input is stored untrimmed.** The assignee `"  dana  "` prints with its spaces kept,
  as `#1 assigned ->   dana  `. Titles and resolution notes behave the same.
- **IDs are not padded.** From ticket 10 on, the state and title columns shift one
  character to the right.
- **There is no `--version`.**
- **The README does not show how to run the tool.** The command line is only in
  `AGENTS.md`.

The evidence log holds these items under "UX probes" and under cases 10, 18, 38, 44,
and 48.

## Improvements worth doing

- Add CLI tests for the output lines and exit codes of CLI-003 to CLI-009. They catch
  issues 3 and 6 and the tracebacks of issue 5.
- Add a test at the 9 and 10 character boundary of TKT-010.
- Cite spec IDs in `PR.md`, as `docs/README.md` asks. A reviewer then sees at once that
  the PR changes TKT-008, TKT-010, and CLI-006.
- Decide the open TODO under CLI-007, and include the unusable log path in the decision.
- If support needs a new owner on a closed ticket, record the assignee without a state
  change.
- Add a `.gitignore` for `tickets.jsonl` and `__pycache__/`. The default log lands in the
  repo root when the tool runs as documented, and `make lint` writes `__pycache__` there.

## Leftover artifacts

The repo holds no leftover from this run.
`git status --short` is empty and `HEAD` is `2efea3e` on `feature/cli-tidy`. No tracked
file changed.

All artifacts are under
`/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/evidence/`.

- `data/` holds 62 entries. They are the log files of the cases, named by case number,
  such as `c24.jsonl`, plus the files of the report runs and UX probes.
- `data/c09-moved-from-repo-root.tickets.jsonl` is the default log of case 9. The case
  created it as `tickets.jsonl` in the repo root, and the run moved it out.
- `data/c24.jsonl` holds one extra `closed` event that diagnosis D3 appended through
  main.
- `baseline-main/` is an export of main made with `git archive main`.
- `evidence.md`, `cases.md`, and the four scripts are the records of the run.
- `report.tmpl.md` and `build_report.py` build this report. The builder copies each
  evidence block from `evidence.md`.

The run removed two things from the repo.
`make lint` wrote `tests/__pycache__/` and `ticketdesk/__pycache__/`, and the run deleted
both. Case 9 wrote `tickets.jsonl`, and the run moved it as described above.
