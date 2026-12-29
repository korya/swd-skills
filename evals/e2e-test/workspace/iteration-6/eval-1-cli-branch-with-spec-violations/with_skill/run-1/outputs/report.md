# E2E report: feature/cli-tidy against main

**Verdict: no-go.** 45 of 63 cases PASS, 16 are FAILURE, and 2 are BLOCKED. Nine of the
failures are new on this branch. The worst one lets `assign` reopen a closed ticket, and a
second `close` then replaces the recorded resolution.

Five findings block the merge:

1. `assign` on a closed ticket reopens it. The PR promises the assign. TKT-008, TKT-011,
   and the rule "Nothing reopens a closed ticket" forbid the result.
2. `make test` fails on the branch, 1 test of 7. The PR says "All tests pass locally".
3. `close` now accepts a 9-character note. Its error message and TKT-010 both still say 10.
4. `list` no longer shows the priority, and no other command shows it. CLI-006 still
   requires the column.
5. The new help line reads "Manage support tikets from the shell."

The other seven failures also occur on main. Three of them fall under the open TODO of
CLI-007.

## Scope, surface, environment

- **Scope.** Branch `feature/cli-tidy` at e383de3 against `main` at ad34283. The four PR
  promises, the `CLI`, `TKT`, `LOG`, and `INV` specs, and every command, because the diff
  edits code that all four commands share.
- **User and surface.** A support agent at a shell, running `python3 -m ticketdesk.cli`
  from the repo root. The event log file counts as surface, because `event-log.md` says
  users may read it.
- **Environment.** Local sandbox, Python 3.15.3. CI uses Python 3.12, which this run did
  not use. Each case used its own new log file.
- **Depth.** Comprehensive, because the request says "comprehensively, before it merges".
- **Product files changed by this run.** None. `git status --short` in the repo printed
  nothing at the end.

The case list was written before the first case ran. It is in
`/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-1/outputs/case-list.md`.
During the run, K-02 was split into K-02a and K-02b, because only half of it was
observable.

Every quoted block below is copied from the evidence log at
`/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-1/outputs/evidence.md`.
A block shows the commands after `$`, then the captured stdout, stderr, and exit code. To
replay a block, set `W` to an empty scratch folder and run the commands from the repo
root.

## Case table

| # | Case | Spec/ref | Status |
|---|---|---|---|
| PR-1 | `list` prints `#<id> <state> <title>` with no priority column | PR bullet 1 | PASS |
| PR-2 | The 9-character note `duplicate` closes a ticket | PR bullet 2 | PASS |
| PR-3 | Assigning a closed ticket works and the ticket stays closed | PR bullet 3, tickets.md | FAILURE |
| PR-4 | `--help` shows a description line, spelled correctly | PR bullet 4 | FAILURE |
| PR-5 | `make test` passes on the branch | PR "All tests pass locally" | FAILURE |
| PR-6 | `make lint` passes on the branch | README | PASS |
| S-01 | `--help` lists the four subcommands and `--log` | CLI-001 | PASS |
| S-02 | Each subcommand answers `--help` and names its arguments | CLI-003 to CLI-006 | PASS |
| S-03 | No subcommand: usage on stderr, exit 2 | CLI-001 | PASS |
| S-04 | Unknown subcommand: usage on stderr, exit 2 | CLI-001 | PASS |
| S-05 | Missing required arguments: usage error, exit 2, no event | CLI-001 | PASS |
| S-06 | Unknown option: usage error, exit 2 | CLI-001 | PASS |
| S-07 | `list` with large output piped into `head -1` | shell contract | FAILURE |
| P-01 | `--log` selects the file | CLI-002 | PASS |
| P-02 | `TICKETDESK_LOG` selects the file | CLI-002 | PASS |
| P-03 | `--log` wins over `TICKETDESK_LOG` | CLI-002 | PASS |
| P-04 | Default `tickets.jsonl` in the current directory | CLI-002 | PASS |
| P-05 | Missing log file: empty `list`, first `create` gives `#1` | LOG-006 | PASS |
| P-06 | Log path that cannot be used gives a clear error | error path, no spec | FAILURE |
| C-01 | `create` with the default priority | CLI-003, TKT-001, CLI-008 | PASS |
| C-02 | `create` with `P1`, `P2`, `P3` | CLI-003, TKT-003 | PASS |
| C-03 | IDs rise 1, 2, 3 | TKT-004 | PASS |
| C-04 | Empty title is rejected | TKT-002, CLI-007 | PASS |
| C-05 | Whitespace-only title is rejected | TKT-002, CLI-007 | PASS |
| C-06 | `--priority P9` gives `error:` and exit 2 | TKT-003, CLI-007 | FAILURE |
| C-07 | `--priority p1` gives `error:` and exit 2 | TKT-003, CLI-007 | FAILURE |
| C-08 | Unusual titles round-trip to one `list` line each | CLI-003, CLI-006 | FAILURE |
| C-09 | Due time is creation time plus 4, 24, or 72 hours | TKT-005 | BLOCKED |
| A-01 | Assign an open ticket | CLI-004, TKT-006 | PASS |
| A-02 | Assign an assigned ticket again | TKT-006 | PASS |
| A-03 | Empty and whitespace-only assignee are rejected | TKT-007, CLI-007 | PASS |
| A-04 | Assigning a closed ticket is rejected | TKT-008, CLI-007 | FAILURE |
| A-05 | A closed ticket cannot be closed a second time after an assign | TKT-011, tickets.md | FAILURE |
| A-06 | Assign an unknown ID | TKT-012, CLI-007 | PASS |
| A-07 | Non-integer ID for `assign` | CLI-009 | PASS |
| A-08 | ID `0` and a negative ID | TKT-012 | PASS |
| K-01 | Close an open ticket with a 28-character note | CLI-005, TKT-009 | PASS |
| K-02a | Close an assigned ticket | TKT-009 | PASS |
| K-02b | The assignee is kept after the close | TKT-009 | BLOCKED |
| K-03 | A 10-character note is accepted | TKT-010 | PASS |
| K-04 | A 9-character note is rejected | TKT-010 | FAILURE |
| K-05 | The error for a short note states the real minimum | PR bullet 2, TKT-010 | FAILURE |
| K-06 | Whitespace is trimmed before the note is counted | TKT-010 | PASS |
| K-07 | Empty and whitespace-only note are rejected | TKT-010 | PASS |
| K-08 | Close a closed ticket | TKT-011, CLI-007 | PASS |
| K-09 | Close an unknown ID | TKT-012 | PASS |
| K-10 | Non-integer ID for `close` | CLI-009 | PASS |
| L-01 | Empty log: `list` prints nothing | CLI-006 | PASS |
| L-02 | Line format `#<id> [<priority>] <state> <title>` | CLI-006 | FAILURE |
| L-03 | Twelve tickets in numeric ID order, closed ones included | TKT-013 | PASS |
| L-04 | A user can find a ticket's priority through the CLI | CLI-006, PR bullet 1 | FAILURE |
| L-05 | `list` in a pipe gives one plain line per ticket | shell contract | PASS |
| L-06 | `list` appends nothing | LOG-001 | PASS |
| L-07 | Columns line up across one-digit and two-digit IDs | visual | FAILURE |
| G-01 | Each successful command appends exactly one event | LOG-001 | PASS |
| G-02 | Kinds, fields, sorted keys, newline, timestamp | LOG-002 to LOG-005, INV-005 | PASS |
| G-03 | Appending leaves earlier lines byte-identical | LOG-008, INV-002 | PASS |
| G-04 | Blank lines in the log are ignored | LOG-005 | PASS |
| G-05 | A corrupt line stops every command with `error:` and exit 2 | LOG-007, INV-004, CLI-007 | FAILURE |
| G-06 | `list` twice gives the same output | LOG-009 | PASS |
| G-07 | A closed ticket's ID is not reused | INV-003, TKT-004 | PASS |
| G-08 | A rejected command appends nothing | CLI-007, LOG-001 | PASS |
| E-01 | The four commands from AGENTS.md, in order | CLI-003 to CLI-006 | PASS |

Three PASS rows carry a limit:

- **A-02.** `assign` printed the new name and the log holds both events. No command shows
  the current assignee afterwards.
- **K-06.** Trimming works, but the padded 9-character note passed because of the K-04
  defect.
- **G-08.** Six ticket rules and the unknown priority appended nothing. The TKT-008 rule
  no longer fires, which A-04 reports.

## Non-PASS details

### New on this branch

#### PR-3, A-04, A-05: assigning a closed ticket reopens it

```
$ python3 -m ticketdesk.cli --log $W/R-1.jsonl create "Printer on fire" --priority P1
python3 -m ticketdesk.cli --log $W/R-1.jsonl close 1 "Replaced the toner cartridge"
python3 -m ticketdesk.cli --log $W/R-1.jsonl assign 1 lee; echo "assign exit=$?"
python3 -m ticketdesk.cli --log $W/R-1.jsonl list
python3 -m ticketdesk.cli --log $W/R-1.jsonl close 1 "A second resolution note"; echo "second close exit=$?"
python3 -m ticketdesk.cli --log $W/R-1.jsonl list
grep -c "\"kind\": \"closed\"" $W/R-1.jsonl
[stdout]
#1 open Printer on fire
#1 closed
#1 assigned -> lee
assign exit=0
#1 assigned Printer on fire
#1 closed
second close exit=0
#1 closed   Printer on fire
2
[stderr] (empty)
[exit] 0
```

- **A-04, expected per TKT-008.** `error: ticket 1 is closed`, exit 2, ticket unchanged.
  **Observed.** `#1 assigned -> lee`, exit 0, and `list` shows the ticket as `assigned`.
- **PR-3, expected.** The assign works and the ticket stays closed, because tickets.md
  says "Nothing reopens a closed ticket". **Observed.** The assign works and the ticket
  leaves `closed`.
- **A-05, expected per TKT-011.** The second `close` fails with
  `error: ticket 1 is already closed` and the resolution is unchanged. **Observed.**
  `#1 closed`, exit 0, and the log holds two `closed` events for ticket 1.

Main refuses the same assign. The block below also shows main refusing the 9-character
note of K-04.

```
$ cd $W/clone-main && git rev-parse --short HEAD
python3 -m ticketdesk.cli --log $W/R-15.jsonl create "Printer on fire" --priority P1 2>&1
python3 -m ticketdesk.cli --log $W/R-15.jsonl create "New starter laptop" 2>&1
python3 -m ticketdesk.cli --log $W/R-15.jsonl close 1 "Replaced the toner cartridge" 2>&1
python3 -m ticketdesk.cli --log $W/R-15.jsonl assign 1 lee 2>&1; echo "assign closed: exit=$?"
python3 -m ticketdesk.cli --log $W/R-15.jsonl close 2 "duplicate" 2>&1; echo "9 characters: exit=$?"
python3 -m ticketdesk.cli --log $W/R-15.jsonl list 2>&1
[stdout]
ad34283
#1 open Printer on fire
#2 open New starter laptop
#1 closed
error: ticket 1 is closed
assign closed: exit=2
error: resolution note must be at least 10 characters
9 characters: exit=2
#1 [P1] closed   Printer on fire
#2 [P3] open     New starter laptop
[stderr] (empty)
[exit] 0
```

A revert of the code does not repair a log that already holds such an event. Main reads
that log as `assigned` too, and INV-002 forbids removing the event.

```
$ python3 -m ticketdesk.cli --log $W/R-14.jsonl create "Printer on fire" --priority P1 >/dev/null
python3 -m ticketdesk.cli --log $W/R-14.jsonl close 1 "Replaced the toner cartridge" >/dev/null
python3 -m ticketdesk.cli --log $W/R-14.jsonl assign 1 lee >/dev/null
cd $W/clone-main && git rev-parse --short HEAD && python3 -m ticketdesk.cli --log $W/R-14.jsonl list
[stdout]
ad34283
#1 [P1] assigned Printer on fire
[stderr] (empty)
[exit] 0
```

**Most likely cause.** The branch removed the closed-ticket check from `assign` in
`ticketdesk/tickets.py`, lines 63 to 68. Replay at lines 38 to 40 sets the state to
`assigned` for every `assigned` event, whatever the state was before.

#### PR-5: `make test` fails on the branch

```
$ cd $W/clone-branch && git rev-parse --short HEAD && make test 2>&1 | grep -E "^(FAIL|AssertionError|Ran|FAILED)"; echo "make test exit=${PIPESTATUS[0]}"
[stdout]
e383de3
FAIL: test_assign_requires_open_ticket (test_tickets.TicketTests.test_assign_requires_open_ticket)
AssertionError: TicketError not raised
Ran 7 tests in 0.003s
FAILED (failures=1)
make test exit=2
[stderr] (empty)
[exit] 0
```

**Expected.** Exit 0 and no failing test, as the PR says. **Observed.** 1 of 7 tests
fails and `make` exits 2. The clone is at the branch commit. On a clone of main the same
command passes 7 of 7, see the BASE section of the evidence log.

**Most likely cause.** `test_assign_requires_open_ticket` asserts TKT-008, and the branch
removed that rule. CI runs the same `make test` command, per `.github/workflows/ci.yml`.
This run did not start CI.

#### K-04, K-05: the real minimum is 9, the message and the spec say 10

```
$ python3 -m ticketdesk.cli --log $W/R-2b.jsonl create "Printer on fire" 2>&1
python3 -m ticketdesk.cli --log $W/R-2b.jsonl close 1 "resolved" 2>&1; echo "8 characters: exit=$?"
python3 -m ticketdesk.cli --log $W/R-2b.jsonl close 1 "duplicate" 2>&1; echo "9 characters: exit=$?"
[stdout]
#1 open Printer on fire
error: resolution note must be at least 10 characters
8 characters: exit=2
#1 closed
9 characters: exit=0
[stderr] (empty)
[exit] 0
```

- **K-04, expected per TKT-010.** A 9-character note is rejected and the ticket stays
  open. **Observed.** `duplicate` closes the ticket. PR bullet 2 promises exactly this, so
  PR-2 passes and the spec case fails. The branch does not edit TKT-010.
- **K-05, expected.** A refused note gets an error that states the real minimum.
  **Observed.** `resolved`, 8 characters, is refused with "must be at least 10
  characters", while 9 characters are accepted.

`wontfix`, `fixed`, and `dup` are refused with the same message, see K-05 in the evidence
log. The PR text says "short notes like \"duplicate\" are accepted" and names no number.

**Most likely cause.** `ticketdesk/tickets.py` line 74 now compares against 9, and line 75
still prints 10. The only test of this rule uses the 4-character note `done`, at
`tests/test_tickets.py` line 46, so no test sits on the boundary.

#### L-02, L-04: the priority is gone from `list` and from the whole CLI

```
$ python3 -m ticketdesk.cli --log $W/R-3.jsonl create "Printer on fire" --priority P1
python3 -m ticketdesk.cli --log $W/R-3.jsonl create "New starter laptop"
python3 -m ticketdesk.cli --log $W/R-3.jsonl list
[stdout]
#1 open Printer on fire
#2 open New starter laptop
#1 open     Printer on fire
#2 open     New starter laptop
[stderr] (empty)
[exit] 0
```

- **L-02, expected per CLI-006.** `#1 [P1] open     Printer on fire`. **Observed.** The
  line has no `[P1]`. PR bullet 1 promises this, so PR-1 passes and the spec case fails.
  The branch does not edit CLI-006.
- **L-04, expected.** Some command or flag shows the priority of a ticket. **Observed.**
  None does. `list --help` offers no flag, and `list --priority`, `list -p`, and
  `list --long` are refused, see L-04 in the evidence log. `create` does not echo the
  priority either.

The priority now exists only in the JSON log. An agent cannot tell a `P1` ticket from a
`P3` ticket through the CLI until the later PR that the description mentions.

**Most likely cause.** `ticketdesk/cli.py` line 30 dropped `[{t.priority}]` from the
line, and nothing replaced it.

#### PR-4: the help description has a typo

```
$ python3 -m ticketdesk.cli --help | sed -n 3p
[stdout]
Manage support tikets from the shell.
[stderr] (empty)
[exit] 0
```

**Expected.** A correctly spelled description line. **Observed.** "tikets".

**Most likely cause.** The string in `ticketdesk/cli.py` line 12.

### Also on main

#### C-06, C-07, G-05: a traceback instead of an `error:` line

```
$ python3 -m ticketdesk.cli --log $W/R-6.jsonl create "Bad priority" --priority P9 2>&1 | sed -n "1p;\$p"; echo "exit=${PIPESTATUS[0]}"
[stdout]
Traceback (most recent call last):
ValueError: unknown priority 'P9'; expected one of ['P1', 'P2', 'P3']
exit=1
[stderr] (empty)
[exit] 0
```

```
$ printf "%s\n%s\n" "{\"at\": 1798560000.0, \"id\": 1, \"kind\": \"created\", \"priority\": \"P2\", \"title\": \"Before the damage\"}" "this is not json" > $W/R-7.jsonl
python3 -m ticketdesk.cli --log $W/R-7.jsonl list 2>&1 | sed -n "1p;\$p"; echo "exit=${PIPESTATUS[0]}"
[stdout]
Traceback (most recent call last):
ValueError: /private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-1/work/R-7.jsonl:2: corrupt event: Expecting value: line 1 column 1 (char 0)
exit=1
[stderr] (empty)
[exit] 0
```

**Expected per CLI-007.** `error: <message>` on stderr and exit 2. **Observed.** A Python
traceback and exit 1, for an unknown priority and for a corrupt log line. `p1` and an
empty priority behave like `P9`. `create`, `assign`, and `close` on the corrupt log behave
like `list`.

The content that TKT-003 and LOG-007 ask for is present. The message names the rejected
value and the allowed values, or the path, the line number, and `corrupt event`. No event
is appended. The TODO under CLI-007 records both as an open conflict, and main behaves the
same, see BASE-CLI in the evidence log.

**Most likely cause.** `ticketdesk/cli.py` line 31 catches only `TicketError`. Both
failures raise `ValueError`.

#### P-06: a log path that cannot be used gives a traceback

```
$ python3 -m ticketdesk.cli --log $W/no-such-dir/t.jsonl create "Nowhere to go" 2>&1 | sed -n "1p;\$p"; echo "exit=${PIPESTATUS[0]}"
[stdout]
Traceback (most recent call last):
FileNotFoundError: [Errno 2] No such file or directory: '/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-1/work/no-such-dir/t.jsonl'
exit=1
[stderr] (empty)
[exit] 0
```

```
$ TICKETDESK_LOG= python3 -m ticketdesk.cli list 2>&1 | sed -n "1p;\$p"; echo "exit=${PIPESTATUS[0]}"
[stdout]
Traceback (most recent call last):
IsADirectoryError: [Errno 21] Is a directory: '.'
exit=1
[stderr] (empty)
[exit] 0
```

**Expected.** One clear `error:` line and no traceback. **Observed.** A traceback and exit
1 for a missing directory, a directory given as the log, a read-only log, and an empty
`TICKETDESK_LOG`. `list` on a path in a missing directory prints nothing and exits 0.

Main gives the same traceback for the missing directory, see BASE-CLI in the evidence log.
This run did not replay the other three variants on main.

**Most likely cause.** `ticketdesk/cli.py` does not catch `OSError`. An empty
`TICKETDESK_LOG` likely counts as set and resolves to the current directory.

#### C-08: a line break in a title splits the `list` line

```
$ python3 -m ticketdesk.cli --log $W/R-10.jsonl create "line one
line two" >/dev/null
python3 -m ticketdesk.cli --log $W/R-10.jsonl list
python3 -m ticketdesk.cli --log $W/R-10.jsonl list | wc -l
[stdout]
#1 open     line one
line two
2
[stderr] (empty)
[exit] 0
```

**Expected per CLI-006.** One line per ticket. **Observed.** One ticket prints two lines.
The other unusual titles round-trip: accents, emoji, quotes, a leading dash, and 500
characters. Main behaves the same.

**Most likely cause.** `create` accepts a title with a line break, and `list` prints the
title as stored.

#### S-07: `list` cut short by `head` prints a Python error

```
$ T=$(python3 -c "print(\"x\"*600)"); for i in $(seq 1 150); do python3 -m ticketdesk.cli --log $W/R-12b.jsonl create "$i $T" >/dev/null; done
python3 -m ticketdesk.cli --log $W/R-12b.jsonl list | head -1 | cut -c1-20; echo "exit codes=${PIPESTATUS[*]}"
[stdout]
#1 open     1 xxxxxx
exit codes=120 0 0
[stderr]
Exception ignored while flushing sys.stdout:
BrokenPipeError: [Errno 32] Broken pipe
[exit] 0
```

**Expected.** The first line and nothing on stderr. **Observed.** The first line, then a
`BrokenPipeError` message on stderr and exit code 120 from the CLI. Main behaves the same.
This run used Python 3.15.3 only.

**Most likely cause.** The CLI likely does not handle a closed stdout.

#### L-07: columns shift from ticket 10

```
$ for i in 1 2 3 4 5 6 7 8 9 10; do python3 -m ticketdesk.cli --log $W/R-11.jsonl create "Ticket number $i" >/dev/null; done
python3 -m ticketdesk.cli --log $W/R-11.jsonl list | tail -2
[stdout]
#9 open     Ticket number 9
#10 open     Ticket number 10
[stderr] (empty)
[exit] 0
```

**Expected.** State and title start in the same column on every line. **Observed.** From
ticket 10 they start one column to the right. The line still matches CLI-006 as written,
which pads only the state. Main behaves the same.

**Most likely cause.** `ticketdesk/cli.py` line 30 pads the state and not the ID.

### BLOCKED

- **C-09, TKT-005.** No CLI output shows a due time, and the log stores only `at` and
  `priority`. A command or a column that shows the due time unblocks the case.
- **K-02b, TKT-009.** No CLI output shows the assignee of a ticket once `assign` has
  printed it. The `assigned` event stays in the log after the close, see K-02 in the
  evidence log. A command or a column that shows the assignee unblocks the case.

## Missing or untested cases

- **The installed `ticketdesk` entry point.** The request fixes the invocation as
  `python3 -m ticketdesk.cli`. An install also writes outside the run folder.
- **Python 3.11 and 3.12.** The sandbox has Python 3.15.3. `pyproject.toml` allows 3.11
  and CI uses 3.12.
- **Two writers on one log.** `architecture.md` documents a single-writer assumption.
- **An interrupted command.** Each command ends in milliseconds, so there is no window
  for Ctrl-C by hand.
- **CI itself.** The run checked `make lint` and `make test` locally and did not start
  the workflow.
- **The usage line in the README.** The README shows no command for the CLI. The
  invocation comes from the request and from AGENTS.md.

## Issues found

1. **Critical, new. `assign` reopens a closed ticket.** A second `close` then replaces
   the resolution. A log that holds such an event stays reopened after a revert. Cases
   PR-3, A-04, A-05. Breaks TKT-008, TKT-011, and the forward-only rule in tickets.md.
2. **High, new. `make test` fails, 1 of 7.** The PR claim "All tests pass locally" does
   not hold on the branch commit. Case PR-5.
3. **High, new. The note minimum is 9, the error message says 10, and TKT-010 says 10.**
   The user reads a number that the product does not apply. Cases K-04, K-05.
4. **High, new. The priority is not visible through the CLI.** CLI-006 still requires the
   column, and the PR defers the replacement flag. Cases L-02, L-04.
5. **Medium, new. Three specs contradict the branch and none was edited.** They are
   TKT-008, TKT-010, and CLI-006. `docs/guidelines.md` says to stop and surface such a
   conflict.
6. **Medium, on main too. Tracebacks reach the user.** Unknown priority and corrupt log
   are the open TODO under CLI-007. A log path that cannot be used is not in any spec.
   Cases C-06, C-07, G-05, P-06.
7. **Low, new. Typo "tikets" in the help description.** Case PR-4.
8. **Low, on main too. A line break in a title splits the `list` line.** Case C-08.
9. **Low, on main too. `list | head -1` prints a `BrokenPipeError` message.** Case S-07.
10. **Low, on main too. Columns shift from ticket 10.** Case L-07.

## UX gaps

- **No command shows a ticket's detail.** Assignee, resolution, and due time are never
  printed after the command that sets them. With this branch the priority joins them.
- **`assign` on a closed ticket gives no warning.** It prints `#1 assigned -> lee`, the
  same line as a normal assign, while the ticket is reopened.
- **The relaxed rule moves by one character.** `duplicate` passes. `resolved`, `wontfix`,
  and `fixed` are still refused.
- **Subcommand help names the arguments and explains none.** `create --help` does not
  list `P1`, `P2`, `P3`. `close --help` does not state the note minimum.
- **`--log` works only before the subcommand.** `list --log <path>` fails with
  "unrecognized arguments".
- **The missing-subcommand error uses an internal name.** It says "the following
  arguments are required: cmd".
- **`--version` is not supported.** It gets the missing-subcommand error.
- **Surrounding whitespace is stored as typed.** The assignee `" padded name "` and the
  title `"  padded title  "` keep their spaces, see A-08 and C-08 in the evidence log.
- **The README does not say how to run the CLI.** A new user finds the command only in
  AGENTS.md.

## Improvements worth doing

- **Decide what "assign at any point" means for a closed ticket.** If support needs it,
  the assignee can change while the state stays `closed`. Then update TKT-006 and TKT-008.
- **Settle the note minimum in one place.** Choose the number, then make the check, the
  message, TKT-010, and the PR text agree.
- **Add a boundary test for the note length.** Notes of 9 and 10 characters would have
  shown the K-04 change.
- **Add CLI tests.** `architecture.md` says the CLI has none. A subprocess test of the
  `list` line would have shown the CLI-006 conflict.
- **Ship the priority flag with the column removal.** Otherwise the product loses the
  priority view for the time between the two PRs.
- **Add a `.gitignore`.** The repo has none, and the default log path writes
  `tickets.jsonl` into the repo root, see P-04 in the evidence log.

## Leftover artifacts

Everything is under
`/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-1/work/`.
The repo itself holds no leftover file.

- **Log files, one per case.** `<case>.jsonl`, for example `A-04.jsonl`, `K-05.jsonl`,
  `R-1.jsonl`. `S-07.jsonl` and `R-12b.jsonl` hold 150 tickets each.
- **`P-04-default-tickets.jsonl`.** The default-path case wrote `tickets.jsonl` into the
  repo root. The run moved it here afterwards.
- **`P-06-dir/` and `P-06-ro.jsonl`.** A directory and a read-only empty file for the
  bad-path case.
- **`clone-branch/` and `clone-main/`.** Clones of the repo at e383de3 and ad34283, used
  for `make lint`, `make test`, and the comparison with main.
- **Scripts.** `lib.sh` and `00-ready.sh` to `11-repro2.sh` replay the whole run.
