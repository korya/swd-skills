# E2E report: ticketdesk, branch `feature/cli-tidy` against `main`

## 1. Headline verdict

**Not ready to merge.** 59 of 76 cases are PASS, 15 are FAILURE, and 2 are BLOCKED.
Assigning a closed ticket reopens it, and `make test` fails on the branch.

Nine of the 15 failures are new on this branch. The other six also occur on `main`.

The reasons for the verdict, most severe first:

- Assigning a closed ticket puts it back in state `assigned`. A second close then succeeds
  and replaces the resolution. This contradicts TKT-008, TKT-011, and the forward-only rule.
- `make test` exits 2 on the branch and 0 on `main`. PR.md says "All tests pass locally".
- A 9-character resolution note is accepted. The spec TKT-010 and the product's own error
  message both say the minimum is 10.
- No command shows a ticket's priority any more. CLI-006 still requires it in each list
  line.
- The new help line says "tikets".

Three of the four changes in PR.md contradict a spec. The branch changes no file under
`docs/`, so the specs still describe the behaviour of `main`.

### What was tested

| Item | Value |
|---|---|
| Scope | The four changes in PR.md, every criterion of `cli.md` and `tickets.md`, and the event log specs as blast radius |
| User and surface | A support agent at a shell, running `python3 -m ticketdesk.cli` from the repo root. The log file is a second surface, per `event-log.md` |
| Environment | Local sandbox, Python 3.15.3, branch `feature/cli-tidy` at `e6a5c95`, base `main` at `3b6bdc2` |
| Depth | Comprehensive. The request says "comprehensively" and the run gates a merge |
| Product files modified | None. `git status` shows one untracked file, `tickets.jsonl`, written by case P4 |

The files of this run:

- Case list, written before any case ran:
  `/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/case-list.md`
- Evidence log, every command with its exit status and output:
  `/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/evidence-log.md`
- Scripts that ran the cases:
  `/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/scripts/`

### PR.md claims against what the run observed

| PR.md claim | Observed |
|---|---|
| `list` output is shorter, the priority column moved out | Delivered (L2). It contradicts CLI-006 (L1), and nothing else shows the priority (L3) |
| The flag for priority "comes back in a later PR" | Unchecked. It is a plan, not a behaviour of this branch |
| Short notes like "duplicate" are accepted | Delivered for notes of exactly 9 characters (R6). It contradicts TKT-010 (R5). Notes of 8 characters and fewer are still rejected (R7), and the message still says 10 (R8) |
| Assigning works at any point in a ticket's life | Delivered (A10). It contradicts TKT-008 (A8), and it reopens the closed ticket (A9, A11) |
| `--help` gained a description line | Delivered (H1), with a misspelling (H2) |
| "All tests pass locally" | Not observed. `make test` fails on the branch, see section 5, issue 2 |

## 2. Case table

Cases are in list order. C13 is the only case added during the run. It came out of C11.

| # | Case | Spec/ref | Status |
|---|---|---|---|
| H1 | `--help` prints usage with a description line | PR item 4, CLI-008 | PASS |
| H2 | The description line reads correctly | PR item 4 | FAILURE |
| H3 | `-h` behaves as `--help` | PR item 4 | PASS |
| H4 | Help names the four subcommands and `--log` | CLI-001, CLI-002 | PASS |
| H5 | Each subcommand answers `--help` | CLI-003 to CLI-006 | PASS |
| H6 | No subcommand gives usage on stderr, exit 2 | CLI-001 | PASS |
| H7 | Unknown subcommand gives usage on stderr, exit 2 | CLI-001 | PASS |
| H8 | `--help` in a pipe | shell contract | PASS |
| L1 | List line is `#<id> [<priority>] <state> <title>` | CLI-006 | FAILURE |
| L2 | List line has no priority column | PR item 1 | PASS |
| L3 | A user can still read a ticket's priority from the CLI | PR item 1 blast radius, TKT-003 | FAILURE |
| L4 | State padded to 8 characters | CLI-006 | PASS |
| L5 | List on a missing log prints nothing, exit 0 | CLI-006, LOG-006 | PASS |
| L6 | List order is ID ascending, closed tickets included | TKT-013 | PASS |
| L7 | List appends nothing | LOG-001 | PASS |
| L8 | List twice gives identical output | LOG-009 | PASS |
| L9 | List in a pipe | CLI-008 | PASS |
| L10 | List into a pipe that closes early | shell contract | FAILURE |
| L11 | List with a stray argument or a priority flag is a usage error | CLI-001, PR item 1 | PASS |
| C1 | Create prints `#1 open <title>` | CLI-003, CLI-008, TKT-001 | PASS |
| C2 | Default priority is `P3` | CLI-003 | PASS |
| C3 | `--priority P1` and `P2` accepted and recorded | TKT-003 | PASS |
| C4 | Priority `P9` is rejected, error names the value and the allowed values | TKT-003 | PASS |
| C5 | Priority error is `error: <message>`, exit 2, no traceback | CLI-007 and its TODO | FAILURE |
| C6 | Lowercase `p1` rejected, no ticket created | TKT-003 | PASS |
| C7 | Empty title rejected | TKT-002, CLI-007 | PASS |
| C8 | Whitespace-only title rejected | TKT-002, CLI-007 | PASS |
| C9 | Missing title argument is a usage error | CLI-001 | PASS |
| C10 | IDs rise by one and are not reused after a close | TKT-004, INV-003 | PASS |
| C11 | Unicode, quotes, brackets, and a long title print back unchanged | CLI-003, CLI-006 | PASS |
| C12 | Title that starts with a dash needs `--` | CLI-003 | PASS |
| C13 | A title that contains a newline still lists as one line | CLI-006 | FAILURE |
| A1 | Assign an open ticket | TKT-006, CLI-004, CLI-008 | PASS |
| A2 | Reassign an assigned ticket | TKT-006 | PASS |
| A3 | Empty assignee rejected | TKT-007, CLI-007 | PASS |
| A4 | Whitespace-only assignee rejected | TKT-007, CLI-007 | PASS |
| A5 | Unknown ticket ID rejected | TKT-012, CLI-007 | PASS |
| A6 | Non-integer ID is a usage error, no event | CLI-009 | PASS |
| A7 | Missing arguments are a usage error | CLI-001 | PASS |
| A8 | Assign a closed ticket is rejected | TKT-008, CLI-007 | FAILURE |
| A9 | A closed ticket is unchanged by an assign attempt | TKT-008, forward-only rule in `tickets.md`, LOG-001 | FAILURE |
| A10 | Assign a closed ticket succeeds | PR item 3 | PASS |
| A11 | Close after an assign attempt on a closed ticket is rejected | TKT-011 | FAILURE |
| A12 | Empty assignee on a closed ticket rejected, ticket unchanged | TKT-007, TKT-008 | PASS |
| R1 | Close an open ticket | TKT-009, CLI-005, CLI-008 | PASS |
| R2 | Close an assigned ticket | TKT-009 | PASS |
| R3 | The assignee is kept after closing | TKT-009 | BLOCKED |
| R4 | Note of exactly 10 characters accepted | TKT-010 | PASS |
| R5 | Note of 9 characters, `duplicate`, is rejected | TKT-010, CLI-007 | FAILURE |
| R6 | `close <id> duplicate` is accepted | PR item 2 | PASS |
| R7 | Notes of 8 characters and fewer rejected | TKT-010, CLI-007 | PASS |
| R8 | The rejection message states the minimum that is enforced | PR item 2, TKT-010 | FAILURE |
| R9 | Whitespace is trimmed before counting | TKT-010 | FAILURE |
| R10 | Empty note rejected | TKT-010 | PASS |
| R11 | Close twice rejected, no second closed event | TKT-011, CLI-007 | PASS |
| R12 | Close an unknown ID rejected | TKT-012, CLI-007 | PASS |
| R13 | Close with a non-integer ID is a usage error, no event | CLI-009 | PASS |
| R14 | Close without a note argument is a usage error | CLI-001 | PASS |
| P1 | `--log` selects the file | CLI-002 | PASS |
| P2 | `TICKETDESK_LOG` selects the file | CLI-002 | PASS |
| P3 | `--log` beats `TICKETDESK_LOG` | CLI-002 | PASS |
| P4 | Default path is `tickets.jsonl` in the current directory | CLI-002 | PASS |
| P5 | `--log` inside a missing directory gives a clear error | error path | FAILURE |
| P6 | `--log` pointing at a directory gives a clear error | error path | FAILURE |
| P7 | `--log` after the subcommand is accepted or a usage error | CLI-002 | PASS |
| G1 | One event per change | LOG-001 | PASS |
| G2 | Event kinds and fields | LOG-002, LOG-003 | PASS |
| G3 | `at` is epoch seconds at the time of the append | LOG-004, INV-005 | PASS |
| G4 | One JSON object per line, keys sorted, newline at the end | LOG-005 | PASS |
| G5 | Blank lines are ignored on replay | LOG-005 | PASS |
| G6 | First create on a missing log prints `#1` and creates the file | LOG-006, TKT-004 | PASS |
| G7 | A corrupt line stops every command and names path, line, `corrupt event` | LOG-007, INV-004 | PASS |
| G8 | Corrupt-line error is `error: <message>`, exit 2, no traceback | CLI-007 and its TODO | FAILURE |
| G9 | Appending never rewrites earlier lines | LOG-008, INV-002 | PASS |
| G10 | Due time is creation time plus 4, 24, or 72 hours | TKT-005 | BLOCKED |
| X1 | The quick-start sequence from AGENTS.md | AGENTS.md "Running the project" | PASS |

## 3. Non-PASS details

Every block below is copied from the evidence log. A line that starts with `$` is the
command, run from the repo root. `../work/` is the `outputs/work/` folder of this run. A
line in square brackets is my note on the exit status and the stream.

### H2: The description line reads correctly. FAILURE, new on this branch

```
$ python3 -m ticketdesk.cli --help | sed -n 3p
Manage support tikets from the shell.
[exit 0]
```

- **Expected.** A description without a misspelling.
- **Observed.** "tikets" in place of "tickets".
- **Most likely cause.** The description string on line 12 of `ticketdesk/cli.py` carries
  the misspelling.

### L1: List line format. FAILURE, new on this branch

```
$ python3 -m ticketdesk.cli --log ../work/Q-L1.jsonl create 'Printer on fire' --priority P1
#1 open Printer on fire
[exit 0]
$ python3 -m ticketdesk.cli --log ../work/Q-L1.jsonl list
#1 open     Printer on fire
[exit 0]
```

- **Expected.** CLI-006 gives the line as `#<id> [<priority>] <state> <title>`, so
  `#1 [P1] open     Printer on fire`.
- **Observed.** The line has no priority. On `main`, `list` prints
  `#1 [P1] open     Printer on fire` for the log `L1.jsonl`.
- **Most likely cause.** The branch removed `[{t.priority}]` from the format string on
  line 30 of `ticketdesk/cli.py`. PR item 1 intends this. `docs/product-specs/cli.md` was
  not changed, so the product and CLI-006 now disagree.

### L3: A user can still read a ticket's priority from the CLI. FAILURE, new on this branch

The steps continue on the log of L1.

```
$ python3 -m ticketdesk.cli --log ../work/Q-L1.jsonl list --priority
usage: ticketdesk [-h] [--log LOG] {create,assign,close,list} ...
ticketdesk: error: unrecognized arguments: --priority
[exit 2, output on stderr]
$ python3 -m ticketdesk.cli list --help
usage: ticketdesk list [-h]

options:
  -h, --help  show this help message and exit
[exit 0]
```

- **Expected.** Some command or flag shows the priority of a ticket.
- **Observed.** No command prints it. I also tried `list -p`, `list --long`, `list --all`,
  `list -v`, and `show 1`. Each one exits 2. The priority is readable only in the raw log
  file.
- **Most likely cause.** The branch removed the column and added no flag. PR.md defers the
  flag to a later PR. Until then an agent cannot tell a `P1` ticket from a `P3` ticket.

### L10: List into a pipe that closes early. FAILURE, also on `main`

```
$ for i in $(seq 1 400); do python3 -m ticketdesk.cli --log ../work/L10.jsonl create "$(printf 'x%.0s' $(seq 1 300)) $i" >/dev/null || echo "create $i failed"; done; wc -l < ../work/L10.jsonl
400
[exit 0]
$ python3 -m ticketdesk.cli --log ../work/L10.jsonl list | wc -lc
    400  127384
[exit 0]
$ python3 -m ticketdesk.cli --log ../work/L10.jsonl list | head -1 | cut -c1-40; echo "rc=${PIPESTATUS[0]}"
#1 open     xxxxxxxxxxxxxxxxxxxxxxxxxxxx
rc=120
Exception ignored while flushing sys.stdout:
BrokenPipeError: [Errno 32] Broken pipe
[exit 0, the last two lines on stderr]
```

- **Expected.** `list | head -1` ends without an error message.
- **Observed.** Python prints a `BrokenPipeError` message on stderr, and `list` exits
  with 120. The three-ticket list in L9 did not show it.
- **Most likely cause.** The CLI does not handle a closed stdout. It probably needs
  output larger than the pipe buffer to show. `main` behaves the same way.

### C5: Priority error is reported the CLI way. FAILURE, also on `main`, known

```
$ python3 -m ticketdesk.cli --log ../work/Q-C5.jsonl create 'Bad priority ticket' --priority P9 2>&1 | tail -n 1; echo "rc=${PIPESTATUS[0]}"
ValueError: unknown priority 'P9'; expected one of ['P1', 'P2', 'P3']
rc=1
[exit 0]
$ python3 -m ticketdesk.cli --log ../work/Q-C5.jsonl create 'Bad priority ticket' --priority P9 2>&1 | wc -l
14
[exit 0]
```

- **Expected.** `error: <message>` on stderr and exit 2, as CLI-007 gives for a rule
  error.
- **Observed.** A 14-line Python traceback and exit 1. The last line names `P9` and the
  allowed values, and no ticket is created, so C4 is PASS.
- **Most likely cause.** `ticketdesk/sla.py` raises `ValueError`, and `ticketdesk/cli.py`
  line 31 catches only `TicketError`. The TODO under CLI-007 records this conflict as
  open.

### C13: A title that contains a newline. FAILURE, also on `main`

```
$ python3 -m ticketdesk.cli --log ../work/Q-C13.jsonl create $'line one\nline two'
#1 open line one
line two
[exit 0]
$ python3 -m ticketdesk.cli --log ../work/Q-C13.jsonl list; python3 -m ticketdesk.cli --log ../work/Q-C13.jsonl list | wc -l
#1 open     line one
line two
2
[exit 0]
```

- **Expected.** CLI-006 says `list` prints one line per ticket.
- **Observed.** One ticket prints as two lines. A script that counts lines or reads the
  first field gets a wrong answer.
- **Most likely cause.** `create` rejects only a blank title, and `list` prints the title
  as stored. No spec says whether a newline in a title is legal.

### A8: Assign a closed ticket is rejected. FAILURE, new on this branch

```
$ python3 -m ticketdesk.cli --log ../work/A8.jsonl create 'Refund not received'
#1 open Refund not received
[exit 0]
$ python3 -m ticketdesk.cli --log ../work/A8.jsonl assign 1 dana
#1 assigned -> dana
[exit 0]
$ python3 -m ticketdesk.cli --log ../work/A8.jsonl close 1 'Refund issued on 2026-12-29'
#1 closed
[exit 0]
$ python3 -m ticketdesk.cli --log ../work/A8.jsonl list; wc -l < ../work/A8.jsonl
#1 closed   Refund not received
3
[exit 0]
$ python3 -m ticketdesk.cli --log ../work/A8.jsonl assign 1 eve
#1 assigned -> eve
[exit 0]
```

- **Expected.** TKT-008 and CLI-007 give `error: ticket 1 is closed` on stderr, nothing
  on stdout, and exit 2.
- **Observed.** The command succeeds and prints `#1 assigned -> eve`. On `main`, an
  assign on a closed ticket prints `error: ticket 1 is closed` and exits 2.
- **Most likely cause.** The branch removed the closed-state check from `assign` in
  `ticketdesk/tickets.py`. PR item 3 intends the assign to succeed.
  `docs/product-specs/tickets.md` was not changed, so TKT-008 still forbids it.

### A9: A closed ticket is unchanged by an assign attempt. FAILURE, new on this branch

The steps continue on the log of A8.

```
$ python3 -m ticketdesk.cli --log ../work/A8.jsonl list; wc -l < ../work/A8.jsonl
#1 assigned Refund not received
4
[exit 0]
$ cat ../work/A8.jsonl
{"at": 1798562233.177152, "id": 1, "kind": "created", "priority": "P3", "title": "Refund not received"}
{"assignee": "dana", "at": 1798562233.25316, "id": 1, "kind": "assigned"}
{"at": 1798562233.338086, "id": 1, "kind": "closed", "resolution": "Refund issued on 2026-12-29"}
{"assignee": "eve", "at": 1798562233.54861, "id": 1, "kind": "assigned"}
[exit 0]
```

- **Expected.** The list still shows `closed`, and the log still has 3 lines. `tickets.md`
  says "Nothing reopens a closed ticket."
- **Observed.** The ticket is back in state `assigned`, and the log has a fourth event. A
  ticket closed straight from `open` reopens the same way (log `A8b.jsonl`).
- **Most likely cause.** Replay sets the state to `assigned` for every `assigned` event
  (`ticketdesk/tickets.py` lines 38 to 40). Before the branch, `assign` never wrote that
  event for a closed ticket.

The reopened state probably survives a revert of the code. `main` lists the log
`A8b.jsonl` as `#1 [P3] assigned Closed without an assignee`. INV-002 forbids removing
the event from the log.

### A11: Close after an assign attempt on a closed ticket. FAILURE, new on this branch

The steps continue on the log of A9.

```
$ python3 -m ticketdesk.cli --log ../work/A8.jsonl close 1 'Closed a second time with a new note'
#1 closed
[exit 0]
$ python3 -m ticketdesk.cli --log ../work/A8.jsonl list; grep -c '"kind": "closed"' ../work/A8.jsonl
#1 closed   Refund not received
2
[exit 0]
```

- **Expected.** TKT-011 gives `error: ticket 1 is already closed`, exit 2, and one
  closed event in the log.
- **Observed.** The second close succeeds. The log now holds two `closed` events with two
  different resolutions for ticket 1.
- **Most likely cause.** This follows from A9. The ticket is `assigned` again, so the
  already-closed check in `close` passes. Replay then keeps the resolution of the last
  `closed` event.

### R3: The assignee is kept after closing. BLOCKED

- **What was done.** Create, assign to dana, close, then `list` and `cat` on
  `../work/R2.jsonl`.
- **Why it is blocked.** No command prints the assignee of a ticket. `list` shows the ID,
  the state, and the title. The log holds the `assigned` event, but TKT-009 is about the
  ticket state after replay.
- **What unblocks it.** A command or a list column that shows the assignee.

### R5: Note of 9 characters is rejected. FAILURE, new on this branch

```
$ python3 -m ticketdesk.cli --log ../work/R5.jsonl create 'Same as ticket 12'
#1 open Same as ticket 12
[exit 0]
$ python3 -m ticketdesk.cli --log ../work/R5.jsonl close 1 duplicate
#1 closed
[exit 0]
$ python3 -m ticketdesk.cli --log ../work/R5.jsonl list; cat ../work/R5.jsonl
#1 closed   Same as ticket 12
{"at": 1798562253.460831, "id": 1, "kind": "created", "priority": "P3", "title": "Same as ticket 12"}
{"at": 1798562253.559187, "id": 1, "kind": "closed", "resolution": "duplicate"}
[exit 0]
```

- **Expected.** TKT-010 rejects a note shorter than 10 characters with
  `error: resolution note must be at least 10 characters`. The ticket stays `open`.
- **Observed.** The 9-character note `duplicate` closes the ticket. On `main` the same
  command prints the TKT-010 error and exits 2.
- **Most likely cause.** The length check on line 74 of `ticketdesk/tickets.py` changed
  from `< 10` to `< 9`. PR item 2 intends it. `tickets.md` was not changed, so TKT-010
  still says 10.

### R8: The rejection message states the minimum that is enforced. FAILURE, new on this branch

```
$ python3 -m ticketdesk.cli --log ../work/Q-R8.jsonl create 'Short note ticket'
#1 open Short note ticket
[exit 0]
$ python3 -m ticketdesk.cli --log ../work/Q-R8.jsonl close 1 resolved
error: resolution note must be at least 10 characters
[exit 2, output on stderr]
$ python3 -m ticketdesk.cli --log ../work/Q-R8.jsonl close 1 123456789
#1 closed
[exit 0]
```

- **Expected.** The number in the message equals the shortest accepted length.
- **Observed.** The message says 10, and a 9-character note is accepted.
- **Most likely cause.** The branch changed the check to 9 and left the message on line 75
  of `ticketdesk/tickets.py` at 10.

PR item 2 promises "short notes like duplicate". Only notes of exactly 9 characters
gained anything. `resolved`, `wontfix`, and `fixed` are still rejected, see R7.

### R9: Whitespace is trimmed before counting. FAILURE, new on this branch

```
$ python3 -m ticketdesk.cli --log ../work/Q-R9.jsonl create 'Whitespace padding ticket'
#1 open Whitespace padding ticket
[exit 0]
$ python3 -m ticketdesk.cli --log ../work/Q-R9.jsonl close 1 ' 123456789 '
#1 closed
[exit 0]
```

- **Expected.** TKT-010 counts after trimming. The note has 9 characters after trimming,
  so it is rejected.
- **Observed.** The note is accepted. The other two inputs of this case behaved as
  specified. `'  12345678  '` and ten spaces were both rejected.
- **Most likely cause.** The same changed check as R5. The trimming itself works.

### P5: `--log` inside a directory that does not exist. FAILURE, also on `main`

```
$ python3 -m ticketdesk.cli --log ../work/no-such-dir/sub/t.jsonl create 'Log in a missing directory' 2>&1 | tail -n 1; echo "rc=${PIPESTATUS[0]}"
FileNotFoundError: [Errno 2] No such file or directory: '../work/no-such-dir/sub/t.jsonl'
rc=1
[exit 0]
```

- **Expected.** A one-line error that names the path, and no traceback.
- **Observed.** A Python traceback and exit 1. `list` on the same path prints nothing and
  exits 0, so a mistyped path looks like an empty help desk. `--log ''` also ends in a
  traceback.
- **Most likely cause.** The store raises `OSError` when it opens the file, and
  `ticketdesk/cli.py` line 31 catches only `TicketError`. The CLI-007 TODO does not list
  this failure.

### P6: `--log` pointing at a directory. FAILURE, also on `main`

```
$ python3 -m ticketdesk.cli --log ../work list 2>&1 | tail -n 1; echo "rc=${PIPESTATUS[0]}"
IsADirectoryError: [Errno 21] Is a directory: '../work'
rc=1
[exit 0]
```

- **Expected.** A one-line error that names the path, and no traceback.
- **Observed.** A Python traceback and exit 1. `create` on a directory and `list` on an
  unreadable file end the same way.
- **Most likely cause.** The same uncaught `OSError` as P5.

### G8: Corrupt-line error is reported the CLI way. FAILURE, also on `main`, known

```
$ python3 -m ticketdesk.cli --log ../work/Q-G8.jsonl create 'Before the corrupt line'; python3 -m ticketdesk.cli --log ../work/Q-G8.jsonl create 'Second ticket'
#1 open Before the corrupt line
#2 open Second ticket
[exit 0]
$ sed -i.bak '2s/.*/this line is not json/' ../work/Q-G8.jsonl; rm ../work/Q-G8.jsonl.bak
[exit 0]
$ python3 -m ticketdesk.cli --log ../work/Q-G8.jsonl list 2>&1 | tail -n 1; echo "rc=${PIPESTATUS[0]}"
ValueError: ../work/Q-G8.jsonl:2: corrupt event: Expecting value: line 1 column 1 (char 0)
rc=1
[exit 0]
$ python3 -m ticketdesk.cli --log ../work/Q-G8.jsonl list 2>&1 | wc -l
34
[exit 0]
```

- **Expected.** `error: <message>` on stderr and exit 2.
- **Observed.** A 34-line Python traceback and exit 1. The last line names the path, the
  line number, and `corrupt event`, so G7 is PASS.
- **Most likely cause.** The store raises `ValueError`, which the CLI does not catch. The
  TODO under CLI-007 records this conflict as open.

### G10: Due time by priority. BLOCKED

- **What was done.** I looked for the due time in the output of every command and in the
  log files of this run.
- **Why it is blocked.** No command prints the due time, and no event stores it.
- **What unblocks it.** A command or a list column that shows the due time.

## 4. Missing or untested cases

- **The installed `ticketdesk` entry point.** `pyproject.toml` defines it. The request
  names `python3 -m ticketdesk.cli` as the surface, so I did not install the package.
- **Two writers at once.** `docs/architecture.md` states a single-writer assumption, so
  this is out of scope.
- **Ctrl-C in the middle of a command.** Each command ends in milliseconds, and I had no
  reliable way to interrupt one. G7 covers a log line cut short by hand.
- **Python 3.11 and 3.12.** The machine has Python 3.15.3 only. CI uses 3.12.
- **R3 and G10.** Both are BLOCKED, see section 3.
- **The quick-start path `/tmp/t.jsonl`.** X1 ran the AGENTS.md commands with
  `../work/X1.jsonl`, because this run may write only inside its own folder.

## 5. Issues found

Severity is my reading of the harm to a support agent. Issues 1 to 5 are new on this
branch. Issues 6 to 9 also occur on `main`.

1. **High. Assigning a closed ticket reopens it.** Cases A8, A9, A11. The assign
   succeeds, the state returns to `assigned`, and a second close writes a second
   resolution. It contradicts TKT-008, TKT-011, and the forward-only rule in `tickets.md`.
   The reopened state stays in the append-only log, and `main` replays it the same way.
   PR.md promises the assign and does not mention the reopen.
2. **High. `make test` fails on the branch.** On an unpacked copy of the branch it exits 2
   with 1 of 7 tests failed. On an unpacked copy of `main` it exits 0. The failed test is
   `test_assign_requires_open_ticket` in `tests/test_tickets.py`, which asserts TKT-008.
   `.github/workflows/ci.yml` runs `make test`, so CI probably fails too. PR.md says "All
   tests pass locally". I ran on Python 3.15.3, not on the 3.12 of CI.
3. **Medium. The resolution note minimum is 9 in the product and 10 everywhere else.**
   Cases R5, R8, R9. TKT-010 says 10, and the error message says 10. The test in
   `tests/test_tickets.py` uses the 4-character note `done`, so it does not see the
   boundary.
4. **Medium. The priority of a ticket is not visible in the CLI.** Cases L1, L3. CLI-006
   still requires the `[<priority>]` column. `P1` tickets are due in 4 hours per TKT-005,
   and an agent can no longer pick them out of the list.
5. **Low. The help description says "tikets".** Case H2.
6. **Medium. Two known failures still end in a traceback.** Cases C5, G8. An unknown
   priority and a corrupt log line exit 1 with 14 and 34 lines of traceback. The TODO
   under CLI-007 records both.
7. **Medium. A log path that cannot be opened ends in a traceback.** Cases P5, P6. A
   missing directory, a directory, an empty path, and an unreadable file all do it. No
   spec or TODO mentions these.
8. **Low. `list | head -1` prints a `BrokenPipeError` message and exits 120.** Case L10.
9. **Low. A newline in a title breaks the one-line-per-ticket format.** Case C13.

## 6. UX gaps

- **A ticket's details are not readable from the CLI.** No command shows the assignee,
  the resolution, the due time, or now the priority. An agent who asks "who has ticket 2"
  must read the JSON log.
- **The help text does not explain the arguments.** The subcommands have no description.
  `--priority` does not name `P1`, `P2`, `P3` or the default. `--log` does not mention
  `TICKETDESK_LOG` or the default path.
- **`--log` after the subcommand gives a misleading error.** `list --log x` prints
  `unrecognized arguments: --log x`, while the usage line above it lists `--log`. The
  option works only before the subcommand.
- **Two usage errors name the wrong thing.** With no subcommand the error says
  `the following arguments are required: cmd`. `create -urgent` says the title is
  missing. The real fix is `create -- -urgent`.
- **An unquoted note fails without a hint.** `close 1 two words` prints
  `unrecognized arguments: words`. It does not say to quote the note.
- **List columns shift at ticket 10 and ticket 100.** The ID is not padded, so the state
  and title columns move one character right.
- **Titles and notes keep their surrounding spaces.** `'  padded title  '` lists with the
  spaces, and `' 123456789 '` is stored with them.
- **The README does not show how to run the product.** The command
  `python3 -m ticketdesk.cli` appears only in AGENTS.md. The usage line calls the program
  `ticketdesk`, which exists only after an install.

## 7. Improvements worth doing

- **Settle each spec conflict on purpose.** `AGENTS.md` asks a change that contradicts a
  spec to stop and surface it. For CLI-006, TKT-008, and TKT-010, either update the spec
  with sign-off or drop the change. PR.md cites no spec ID.
- **Define what assigning a closed ticket means.** If support needs it, the spec can say
  whether the state stays `closed`. Today the assign doubles as a reopen, which
  `docs/architecture.md` lists as intentionally absent.
- **Choose the note minimum and state it once.** The value 9 fits the word "duplicate"
  and little else. The spec, the message, and the check need the same number.
- **Keep the priority column until its flag exists.** Shipping the removal and the flag
  together avoids a release where the priority is invisible.
- **Add CLI tests.** `AGENTS.md` says the CLI has none. A subprocess test of the list
  line and of `--help` would catch issues 4 and 5.
- **Close the CLI-007 TODO.** Deciding it would also cover the log path errors of
  issue 7.

## 8. Leftover artifacts

All artifacts are inside the run folder
`/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/`.
I kept them so each finding can be replayed.

- **`repo/tickets.jsonl`.** One ticket, `#1 Default log path ticket`. Case P4 wrote it
  through the default log path. It is the only change in the repo, and it is untracked.
- **`work/`.** 40 log files, one or more per case, named after the case. Examples are
  `A8.jsonl` for A8, A9, and A11, and `R5.jsonl` for R5. `L10.jsonl` holds 400 tickets.
  The files that start with `Q-` are the short reruns quoted in section 3. The files that
  start with `BASE-` were used with `main` during diagnosis.
- **`work/G5.jsonl`, `work/G7.jsonl`, `work/G7b.jsonl`, `work/Q-G8.jsonl`.** I edited
  these four by hand, to add blank lines or a corrupt line.
- **`base-main/` and `branch-copy/`.** Unpacked `git archive` copies of `main` and of the
  branch, used for diagnosis and for `make test`. They hold `__pycache__` folders. The
  repo itself has none.
- **`case-list.md`, `evidence-log.md`, `scripts/`.** The files of the run itself.
