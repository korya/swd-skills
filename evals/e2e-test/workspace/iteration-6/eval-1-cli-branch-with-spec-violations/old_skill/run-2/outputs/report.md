# E2E report: `feature/cli-tidy` (ticketdesk CLI)

## 1. Headline verdict

**No-go.** 48 of 67 cases PASS, 17 are FAILURE, and 2 are BLOCKED. `assign` on a closed
ticket reopens it, and a second `close` then records a new resolution. `make test` also
fails 1 of 7 tests on the branch, and CI runs `make test`.

The branch causes 11 of the 17 failures. The other 6 fail the same way on `main`.

| PR claim | What the user gets on the branch | Spec | Cases |
|---|---|---|---|
| 1. `list` drops the priority column | As promised. No command shows a priority any more. | Contradicts CLI-006 | B1, B10 FAILURE |
| 2. Short resolution notes are accepted | A 9-character note passes. A shorter note fails with a message that says 10. | Contradicts TKT-010 | C4, C7, C8 FAILURE |
| 3. Assign works at any point | A closed ticket goes back to `assigned` and can be closed again with a new note. | Contradicts TKT-008 and TKT-011 | D3, D4, D5, F10 FAILURE |
| 4. `--help` gained a description | Present, with "tickets" spelled "tikets". | None | A1, A2 FAILURE |
| "All tests pass locally" | `make test` fails 1 of 7 on the branch and passes 7 of 7 on `main`. | None | Issue 2 |

**Scope.** The four changed behaviours, every criterion of `cli.md` and `tickets.md`, and
the event log as blast radius.

**User and surface.** A support agent at a shell, through `python3 -m ticketdesk.cli` from
the repo root. Each verdict rests on stdout, stderr, the exit code, or the log file.

**Environment.** Local sandbox, commit `47c7504`, Python 3.15.3, macOS, zsh. Each case
started from a fresh log file.

**Depth.** Comprehensive, because the request says "comprehensively, before it merges".

**Expected outcomes.** Where the PR and a spec disagree, the spec is the expected outcome.
`docs/README.md` says a spec changes only with the user's sign-off. The branch changes no
spec.

**Evidence.** Every command and its full output is in
`/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/evidence.md`.
The case list, written before the run, is in
`/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/cases.md`.
Each quoted block below is copied from the evidence log by a script.

## 2. Case table

"Issue" points at section 5. Issues 6 to 8 also occur on `main`.

| # | Case | Spec/ref | Status | Issue |
|---|---|---|---|---|
| A1 | `--help` shows a true, correctly spelled description | PR item 4, CLI-001 | FAILURE | 5 |
| A2 | `-h` gives the same text as `--help` | PR item 4 | FAILURE | 5 |
| A3 | `<sub> --help` for the four subcommands | CLI-003 to CLI-006 | PASS | |
| A4 | `--help` creates no log file | LOG-001 | PASS | |
| B1 | `list` line format with priorities P1, P2, default | CLI-006, PR item 1 | FAILURE | 3 |
| B2 | State padded to 8 characters | CLI-006, TKT-001 | PASS | |
| B3 | `list` on a missing log prints nothing | CLI-006, LOG-006 | PASS | |
| B4 | `list` order with 11 tickets, closed included | TKT-013 | PASS | |
| B5 | `list` appends nothing | LOG-001 | PASS | |
| B6 | `list` in a pipe with `grep` and `wc -l` | shell contract | PASS | |
| B7 | A long `list` piped to `head -1` | shell contract | FAILURE | 7 |
| B8 | `list --priority`, `list -p`, `list --long` give a usage error | PR item 1 | PASS | |
| B9 | `list extra` gives a usage error | shell contract | PASS | |
| B10 | Some command shows the priority of a ticket | CLI-006, TKT-003 | FAILURE | 3 |
| B11 | Titles with unicode, quotes, 500 characters, a newline | CLI-006 | FAILURE | 8 |
| C1 | Close an open ticket with a long note | CLI-005, TKT-009, CLI-008 | PASS | |
| C2 | Close an assigned ticket | TKT-009 | PASS | |
| C3 | Note of exactly 10 characters is accepted | TKT-010 | PASS | |
| C4 | Note of 9 characters, `duplicate`, is rejected | TKT-010, PR item 2 | FAILURE | 4 |
| C5 | Note of 8 characters, `wont fix`, is rejected | TKT-010 | PASS | |
| C6 | Notes `fixed`, `done`, `dup` are rejected | TKT-010, PR item 2 | PASS | |
| C7 | The rejection message states the enforced minimum | TKT-010, PR item 2 | FAILURE | 4 |
| C8 | Note length is counted after trimming | TKT-010 | FAILURE | 4 |
| C9 | Empty and whitespace-only notes are rejected | TKT-010 | PASS | |
| C10 | A rejected close leaves the ticket and the log untouched | TKT-010, LOG-001 | PASS | |
| C11 | Close twice | TKT-011, CLI-007 | PASS | |
| C12 | Close an unknown ID | TKT-012, CLI-007 | PASS | |
| C13 | Close with a non-integer ID | CLI-009 | PASS | |
| C14 | Close with missing or extra arguments | shell contract | PASS | |
| C15 | Close ID 0 and a negative ID | TKT-012 | PASS | |
| D1 | Assign an open ticket | CLI-004, TKT-006, CLI-008 | PASS | |
| D2 | Assign again replaces the assignee | TKT-006, LOG-001 | PASS | |
| D3 | Assign a closed ticket is rejected | TKT-008, CLI-007, PR item 3 | FAILURE | 1 |
| D4 | A closed ticket stays closed after an assign attempt | tickets.md lifecycle, TKT-001 | FAILURE | 1 |
| D5 | A second close after an assign attempt is rejected | TKT-011 | FAILURE | 1 |
| D6 | Empty and whitespace-only assignee | TKT-007, CLI-007 | PASS | |
| D7 | Assign an unknown ID | TKT-012, CLI-007 | PASS | |
| D8 | Assign with a non-integer ID | CLI-009 | PASS | |
| D9 | Assign with missing or extra arguments | shell contract | PASS | |
| D10 | Assignee with spaces and unicode | TKT-006 | PASS | |
| E1 | No subcommand | CLI-001 | PASS | |
| E2 | Unknown subcommand, unknown option | CLI-001 | PASS | |
| E3 | `--log` beats `TICKETDESK_LOG` | CLI-002 | PASS | |
| E4 | `TICKETDESK_LOG` is used without `--log` | CLI-002 | PASS | |
| E5 | Default `tickets.jsonl` in the current directory | CLI-002 | PASS | |
| E6 | `--log` after the subcommand gives a usage error | CLI-002 | PASS | |
| E7 | `TICKETDESK_LOG` set to an empty string | CLI-002 | FAILURE | 6 |
| E8 | A log path that cannot be written | error path | FAILURE | 6 |
| E9 | Create with the default priority | CLI-003, CLI-008 | PASS | |
| E10 | Create with `--priority P1`, `P2`, `P3` | CLI-003, TKT-003 | PASS | |
| E11 | Empty and whitespace-only title | TKT-002, CLI-007 | PASS | |
| E12 | Unknown priority `P9`, `p1`, empty | TKT-003, CLI-007 TODO | FAILURE | 6 |
| E13 | IDs rise by one and are not reused after a close | TKT-004, INV-003 | PASS | |
| E14 | Due time by priority | TKT-005 | BLOCKED | |
| E15 | The assignee is kept on a closed ticket | TKT-009 | BLOCKED | |
| E16 | Title that starts with a dash | CLI-003 | PASS | |
| E17 | A new ticket starts as `open` | TKT-001 | PASS | |
| F1 | One event per change | LOG-001 | PASS | |
| F2 | Event kinds and fields | LOG-002, LOG-003 | PASS | |
| F3 | Timestamp is the wall clock at append | LOG-004, INV-005 | PASS | |
| F4 | One JSON object per line, sorted keys, final newline | LOG-005 | PASS | |
| F5 | Blank lines are ignored on replay | LOG-005 | PASS | |
| F6 | Missing log file | LOG-006 | PASS | |
| F7 | A corrupt line stops list, create, assign, close | LOG-007, INV-004, CLI-007 TODO | FAILURE | 6 |
| F8 | Appending never rewrites earlier lines | LOG-008, INV-002 | PASS | |
| F9 | Replay is deterministic | LOG-009 | PASS | |
| F10 | No `assigned` event after a `closed` event | LOG-001, TKT-008 | FAILURE | 1 |

## 3. Non-PASS details

Each block shows the exact steps that produced the quoted output. `[exit N]`, `[stdout]`,
and `[stderr]` are the markers of the evidence log.

### A1: `--help` shows a true, correctly spelled description (FAILURE)

**What was done.** One `--help` call from the repo root.

**Expected.** A description line that is true and correctly spelled.

**Observed.** The description line reads "Manage support tikets from the shell."

```
$ python3 -m ticketdesk.cli --help
[exit 0]
[stdout]
usage: ticketdesk [-h] [--log LOG] {create,assign,close,list} ...

Manage support tikets from the shell.

positional arguments:
  {create,assign,close,list}

options:
  -h, --help            show this help message and exit
  --log LOG             path of the event log
[stderr]
(empty)
```

**Most likely cause.** A typo in the `description` string that the branch adds to the
parser in `ticketdesk/cli.py`. The help on `main` has no description line.

### A2: `-h` gives the same text as `--help` (FAILURE)

**What was done.** `--help` and `-h`, each saved to a file, then compared with `cmp`.

**Expected.** The same correct text as A1.

**Observed.** The two outputs are identical, so `-h` carries the same misspelling.

```
$ python3 -m ticketdesk.cli --help > ../e2e-work/a1.txt; python3 -m ticketdesk.cli -h > ../e2e-work/a2.txt; cmp ../e2e-work/a1.txt ../e2e-work/a2.txt && echo identical
[exit 0]
[stdout]
identical
[stderr]
(empty)
```

**Most likely cause.** Same as A1.

### B1: `list` line format (FAILURE)

**What was done.** Three creates on a fresh log, then `list`.

**Expected.** Per CLI-006, each line is `#<id> [<priority>] <state> <title>`.

**Observed.** No line carries a priority.

```
$ python3 -m ticketdesk.cli --log ../e2e-work/b1.jsonl create 'Printer on fire' --priority P1
[exit 0]
[stdout]
#1 open Printer on fire
[stderr]
(empty)

$ python3 -m ticketdesk.cli --log ../e2e-work/b1.jsonl create 'VPN drops hourly' --priority P2
[exit 0]
[stdout]
#2 open VPN drops hourly
[stderr]
(empty)

$ python3 -m ticketdesk.cli --log ../e2e-work/b1.jsonl create 'New starter needs a badge'
[exit 0]
[stdout]
#3 open New starter needs a badge
[stderr]
(empty)

$ python3 -m ticketdesk.cli --log ../e2e-work/b1.jsonl list
[exit 0]
[stdout]
#1 open     Printer on fire
#2 open     VPN drops hourly
#3 open     New starter needs a badge
[stderr]
(empty)
```

**Most likely cause.** Deliberate. The branch removes `[{t.priority}]` from the `list`
format string in `ticketdesk/cli.py`, as PR item 1 says. The branch does not change
CLI-006. On `main` the same steps print `#1 [P1] open     Printer on fire`.

### B7: a long `list` piped to `head -1` (FAILURE, also on `main`)

**What was done.** 200 creates with 500-character titles on a fresh log, then `list`
piped to `head -1`.

**Expected.** One line on stdout and nothing on stderr.

**Observed.** The line arrives. Then stderr shows a `BrokenPipeError` message, and `list`
exits with code 120.

```
$ T=$(printf 'x%.0s' $(seq 1 500)); for i in $(seq 1 200); do python3 -m ticketdesk.cli --log ../e2e-work/b7.jsonl create "$T" >/dev/null || echo create $i failed; done; wc -l < ../e2e-work/b7.jsonl; python3 -m ticketdesk.cli --log ../e2e-work/b7.jsonl list | wc -c
[exit 0]
[stdout]
200
102892
[stderr]
(empty)

$ python3 -m ticketdesk.cli --log ../e2e-work/b7.jsonl list | head -1 | cut -c1-40
[exit 0]
[stdout]
#1 open     xxxxxxxxxxxxxxxxxxxxxxxxxxxx
[stderr]
Exception ignored while flushing sys.stdout:
BrokenPipeError: [Errno 32] Broken pipe

$ python3 -m ticketdesk.cli --log ../e2e-work/b7.jsonl list | head -1 >/dev/null; echo "pipestatus: ${pipestatus[1]}"
[exit 0]
[stdout]
pipestatus: 120
[stderr]
Exception ignored while flushing sys.stdout:
BrokenPipeError: [Errno 32] Broken pipe
```

**Most likely cause.** Probably nothing in the CLI handles a closed pipe, so Python
reports the failed flush at exit. `main` behaves the same, so the branch did not cause it.

### B10: some command shows the priority of a ticket (FAILURE)

**What was done.** Create a P1 ticket, assign it, list it, then read the log file.

**Expected.** The output of some command shows the priority.

**Observed.** `create`, `assign`, and `list` print no priority. Only the raw log file
holds it.

```
$ python3 -m ticketdesk.cli --log ../e2e-work/b10.jsonl create 'Server room flooding' --priority P1
[exit 0]
[stdout]
#1 open Server room flooding
[stderr]
(empty)

$ python3 -m ticketdesk.cli --log ../e2e-work/b10.jsonl assign 1 dana
[exit 0]
[stdout]
#1 assigned -> dana
[stderr]
(empty)

$ python3 -m ticketdesk.cli --log ../e2e-work/b10.jsonl list
[exit 0]
[stdout]
#1 assigned Server room flooding
[stderr]
(empty)

$ cat ../e2e-work/b10.jsonl
[exit 0]
[stdout]
{"at": 1798562196.496395, "id": 1, "kind": "created", "priority": "P1", "title": "Server room flooding"}
{"assignee": "dana", "at": 1798562196.555147, "id": 1, "kind": "assigned"}
[stderr]
(empty)
```

**Most likely cause.** `list` was the only command that printed the priority, and PR
item 1 removes it there. The flag that brings it back does not exist yet, as case B8
shows.

### B11: titles with unusual legal text (FAILURE, also on `main`)

**What was done.** Create one ticket whose title holds a newline, then `list`.

**Expected.** One line per ticket, per CLI-006.

**Observed.** One ticket prints as two lines. The second line carries no ID and no state.

```
$ python3 -m ticketdesk.cli --log ../e2e-work/r4.jsonl create $'line one\nline two'
[exit 0]
[stdout]
#1 open line one
line two
[stderr]
(empty)

$ python3 -m ticketdesk.cli --log ../e2e-work/r4.jsonl list
[exit 0]
[stdout]
#1 open     line one
line two
[stderr]
(empty)

$ python3 -m ticketdesk.cli --log ../e2e-work/r4.jsonl list | wc -l
[exit 0]
[stdout]
2
[stderr]
(empty)
```

**Most likely cause.** Probably `create` accepts any non-blank title and `list` prints it
raw. `main` behaves the same. Titles with unicode, quotes, and 500 characters list
correctly in the full B11 run.

### C4: a note of 9 characters is rejected (FAILURE)

**What was done.** Create a ticket, then close it with the 9-character note `duplicate`.

**Expected.** Per TKT-010, stderr shows the error below. The exit code is 2 and the
ticket stays open.

`error: resolution note must be at least 10 characters`

**Observed.** The close succeeds, and the log records the 9-character note.

```
$ python3 -m ticketdesk.cli --log ../e2e-work/c4.jsonl create 'Nine char note'
[exit 0]
[stdout]
#1 open Nine char note
[stderr]
(empty)

$ printf %s 'duplicate' | wc -c
[exit 0]
[stdout]
9
[stderr]
(empty)

$ python3 -m ticketdesk.cli --log ../e2e-work/c4.jsonl close 1 'duplicate'
[exit 0]
[stdout]
#1 closed
[stderr]
(empty)

$ python3 -m ticketdesk.cli --log ../e2e-work/c4.jsonl list
[exit 0]
[stdout]
#1 closed   Nine char note
[stderr]
(empty)

$ cat ../e2e-work/c4.jsonl
[exit 0]
[stdout]
{"at": 1798562208.977515, "id": 1, "kind": "created", "priority": "P3", "title": "Nine char note"}
{"at": 1798562209.0597901, "id": 1, "kind": "closed", "resolution": "duplicate"}
[stderr]
(empty)
```

**Most likely cause.** Deliberate. The branch changes the length check in
`TicketService.close` from `< 10` to `< 9`, as PR item 2 says. The branch does not change
TKT-010. On `main` the same command prints the TKT-010 error and exits 2.

### C7: the rejection message states the enforced minimum (FAILURE)

**What was done.** Create a ticket, try an 8-character note, then a 9-character note.

**Expected.** The number in the rejection message equals the shortest accepted length.

**Observed.** The message says "at least 10 characters". The next command accepts 9
characters.

```
$ python3 -m ticketdesk.cli --log ../e2e-work/c7.jsonl create 'Message against threshold'
[exit 0]
[stdout]
#1 open Message against threshold
[stderr]
(empty)

$ python3 -m ticketdesk.cli --log ../e2e-work/c7.jsonl close 1 '12345678'
[exit 2]
[stdout]
(empty)
[stderr]
error: resolution note must be at least 10 characters

$ python3 -m ticketdesk.cli --log ../e2e-work/c7.jsonl close 1 '123456789'
[exit 0]
[stdout]
#1 closed
[stderr]
(empty)
```

**Most likely cause.** The branch lowers the threshold to 9 and leaves the message text
at 10.

### C8: note length is counted after trimming (FAILURE)

**What was done.** Create a ticket, then close it with `' ten chars  '`. The note is 9
characters after trimming.

**Expected.** Rejected per TKT-010, because the trimmed note is shorter than 10 characters.

**Observed.** The close succeeds. The full C8 run shows the same for `'  duplicate  '`.
It also shows that `'   fixed   '` is rejected, so the trimming itself works.

```
$ python3 -m ticketdesk.cli --log ../e2e-work/r2.jsonl create 'Whitespace note'
[exit 0]
[stdout]
#1 open Whitespace note
[stderr]
(empty)

$ python3 -m ticketdesk.cli --log ../e2e-work/r2.jsonl close 1 ' ten chars  '
[exit 0]
[stdout]
#1 closed
[stderr]
(empty)

$ python3 -m ticketdesk.cli --log ../e2e-work/r2.jsonl list
[exit 0]
[stdout]
#1 closed   Whitespace note
[stderr]
(empty)
```

**Most likely cause.** The same threshold change as C4.

### D3: assign a closed ticket is rejected (FAILURE)

**What was done.** Create a ticket, close it, then assign it.

**Expected.** Per TKT-008, stderr shows `error: ticket 1 is closed`. The exit code is 2
and stdout is empty.

**Observed.** The assign succeeds and prints the normal success line.

```
$ python3 -m ticketdesk.cli --log ../e2e-work/r1.jsonl create 'Printer on fire'
[exit 0]
[stdout]
#1 open Printer on fire
[stderr]
(empty)

$ python3 -m ticketdesk.cli --log ../e2e-work/r1.jsonl close 1 'Replaced the toner cartridge'
[exit 0]
[stdout]
#1 closed
[stderr]
(empty)

$ python3 -m ticketdesk.cli --log ../e2e-work/r1.jsonl assign 1 lee
[exit 0]
[stdout]
#1 assigned -> lee
[stderr]
(empty)
```

**Most likely cause.** Deliberate in part. The branch deletes the closed-state check from
`TicketService.assign` in `ticketdesk/tickets.py`, as PR item 3 says. On `main` the same
command prints `error: ticket 1 is closed` and exits 2.

### D4: a closed ticket stays closed after an assign attempt (FAILURE)

**What was done.** The three D3 steps, then `list`.

**Expected.** The ticket stays `closed`. `tickets.md` says "Nothing reopens a closed
ticket."

**Observed.** The ticket is `assigned` again.

```
$ python3 -m ticketdesk.cli --log ../e2e-work/r1.jsonl list
[exit 0]
[stdout]
#1 assigned Printer on fire
[stderr]
(empty)
```

**Most likely cause.** Replay in `TicketService._tickets` sets the state to `assigned`
for every `assigned` event. With the check gone, a late event reopens the ticket. The PR
description does not mention this effect.

### D5: a second close after an assign attempt is rejected (FAILURE)

**What was done.** The D4 steps, then a second `close` with a different note, then `cat`
of the log.

**Expected.** Per TKT-011, stderr shows `error: ticket 1 is already closed`, and the
recorded resolution is unchanged.

**Observed.** The second close succeeds. The log now holds two `closed` events for
ticket 1, each with a different resolution.

```
$ python3 -m ticketdesk.cli --log ../e2e-work/r1.jsonl close 1 'A second, different resolution'
[exit 0]
[stdout]
#1 closed
[stderr]
(empty)

$ cat ../e2e-work/r1.jsonl
[exit 0]
[stdout]
{"at": 1798562341.524618, "id": 1, "kind": "created", "priority": "P3", "title": "Printer on fire"}
{"at": 1798562341.597141, "id": 1, "kind": "closed", "resolution": "Replaced the toner cartridge"}
{"assignee": "lee", "at": 1798562341.675884, "id": 1, "kind": "assigned"}
{"at": 1798562341.9156759, "id": 1, "kind": "closed", "resolution": "A second, different resolution"}
[stderr]
(empty)
```

**Most likely cause.** A consequence of D4. The reopened ticket is no longer `closed`, so
the TKT-011 check passes. Replay assigns the resolution from each `closed` event in
order, so the later note most likely wins. No command prints the resolution, so this run
did not observe which note wins.

### E7: `TICKETDESK_LOG` set to an empty string (FAILURE, also on `main`)

**What was done.** `list` with `TICKETDESK_LOG` set to an empty string.

**Expected.** A fallback to `tickets.jsonl`, or a clear message. No traceback.

**Observed.** A Python traceback and exit code 1. The error names the current directory
as the log path.

```
$ TICKETDESK_LOG= python3 -m ticketdesk.cli list
[exit 1]
[stdout]
(empty)
[stderr] (last line only. The lines above it are a Python traceback.)
IsADirectoryError: [Errno 21] Is a directory: '.'
```

**Most likely cause.** Probably the CLI takes the empty value as a path, and an empty
path resolves to `.`. `main` behaves the same.

### E8: a log path that cannot be written (FAILURE, also on `main`)

**What was done.** `list` and then `create` with a `--log` path inside a directory that
does not exist.

**Expected.** A clear error message and a non-zero exit. No traceback.

**Observed.** `list` prints nothing and exits 0. `create` prints a Python traceback and
exits 1. The full E8 run shows a traceback for a log path that is a directory and for a
read-only log file.

```
$ python3 -m ticketdesk.cli --log ../e2e-work/no-such-dir/t.jsonl list
[exit 0]
[stdout]
(empty)
[stderr]
(empty)

$ python3 -m ticketdesk.cli --log ../e2e-work/no-such-dir/t.jsonl create 'nowhere to write'
[exit 1]
[stdout]
(empty)
[stderr] (last line only. The lines above it are a Python traceback.)
FileNotFoundError: [Errno 2] No such file or directory: '../e2e-work/no-such-dir/t.jsonl'
```

**Most likely cause.** Probably the CLI catches only ticket-rule errors, so file errors
escape. `main` behaves the same for the missing directory. The other two variants were
not run on `main`.

### E12: unknown priority (FAILURE, also on `main`, known)

**What was done.** `create` with `--priority P9` on a fresh log.

**Expected.** A user-facing error that names `P9` and the allowed values. No ticket and
no traceback.

**Observed.** No ticket is created, and the last line names `P9` and the allowed values.
It arrives as a Python traceback with exit code 1. The full E12 run shows the same for
`p1` and for an empty priority.

```
$ python3 -m ticketdesk.cli --log ../e2e-work/e12.jsonl create 'Bad priority' --priority P9
[exit 1]
[stdout]
(empty)
[stderr] (last line only. The lines above it are a Python traceback.)
ValueError: unknown priority 'P9'; expected one of ['P1', 'P2', 'P3']
```

**Most likely cause.** Known and open. The TODO under CLI-007 records that an unknown
priority escapes as a traceback. `main` behaves the same.

### E14: due time by priority (BLOCKED)

**What was done.** Looked for a due time in the output of every command and in the log
file of case E10.

**Why it is blocked.** No command prints a due time, and the log stores only the creation
time. The case cannot be executed at the surface.

**What unblocks it.** A command or a flag that prints the due time of a ticket.

### E15: the assignee is kept on a closed ticket (BLOCKED)

**What was done.** Listed the ticket of case C2, which was assigned and then closed.

**Why it is blocked.** No command prints the assignee of a ticket after `assign` returns.
Case C2 shows only that the `assigned` event is still in the log.

**What unblocks it.** A command or a flag that prints the assignee of a ticket.

### F7: a corrupt line stops every operation (FAILURE, also on `main`, known)

**What was done.** Create a ticket, append a broken JSON line to the log with `echo`,
then `list`.

**Expected.** A user-facing error that names the path, the line number, and
`corrupt event`. No traceback.

**Observed.** The last line names the path, line 2, and `corrupt event`. It arrives as a
Python traceback with exit code 1. The full F7 run shows the same for `create`, `assign`,
and `close`. The log stays byte-identical in that run.

```
$ python3 -m ticketdesk.cli --log ../e2e-work/r3.jsonl create 'before the damage'
[exit 0]
[stdout]
#1 open before the damage
[stderr]
(empty)

$ echo '{"at": 17985, "id": 1, "kind": "assig' >> ../e2e-work/r3.jsonl
[exit 0]
[stdout]
(empty)
[stderr]
(empty)

$ python3 -m ticketdesk.cli --log ../e2e-work/r3.jsonl list
[exit 1]
[stdout]
(empty)
[stderr] (last line only. The lines above it are a Python traceback.)
ValueError: ../e2e-work/r3.jsonl:2: corrupt event: Unterminated string starting at: line 1 column 32 (char 31)
```

**Most likely cause.** Known and open. The TODO under CLI-007 records it. `main` behaves
the same.

### F10: no `assigned` event after a `closed` event (FAILURE)

**What was done.** The D5 steps. The evidence is the `cat` block under D5.

**Expected.** Per TKT-008, the log holds no `assigned` event after a `closed` event.

**Observed.** Line 3 of the log is an `assigned` event after the `closed` event on line 2.

**Most likely cause.** Same as D3. INV-002 forbids removing a line, so the event stays in
every log the branch wrote. A diagnosis run shows the effect: `main` lists such a log as
`#1 [P3] assigned Printer on fire`. The evidence section is DIAG-rollback.

## 4. Missing or untested cases

- **E14 and E15.** Blocked, as section 3 explains. No command shows a due time or an
  assignee.
- **The installed `ticketdesk` entry point.** Not run. The request names
  `python3 -m ticketdesk.cli` as the surface.
- **Python 3.12.** Not run. CI uses 3.12, and this sandbox has 3.15.3.
- **`make lint`.** Not run. It writes `__pycache__` directories into the repo.
- **Two writers at once.** Out of scope. `architecture.md` declares a single writer.
- **Hand-edited logs with valid JSON and an invalid event order.** Out of scope, except
  the one log in DIAG-rollback.
- **An interrupted run.** Not run. Each command ends in milliseconds, so the shell gives
  no repeatable way to interrupt one mid-append.
- **The later flag for priority.** It does not exist yet. Case B8 shows only that three
  guesses give a usage error.

## 5. Issues found

1. **Critical. `assign` reopens a closed ticket, and a second `close` records a new
   resolution.** Cases D3, D4, D5, F10. The command prints the normal `#1 assigned -> lee`
   line, so the user gets no hint. It contradicts TKT-008, TKT-011, and the "moves forward
   only" rule of `tickets.md`. The PR asks for assignment "at any point", but it does not
   mention the reopening. The bad events are permanent under INV-002. `main` shows a log
   written by the branch as reopened too, so a revert does not close those tickets again.
2. **High. The unit tests fail on the branch.** `make test` reports `FAILED (failures=1)`
   for `test_assign_requires_open_ticket`, which asserts TKT-008. The same command passes
   7 of 7 on `main` in the same sandbox. CI runs `make test`. The PR says "All tests pass
   locally", and this run did not reproduce that. The cause is most likely issue 1.

```
$ mkdir -p ../e2e-work/tmp && TMPDIR=$PWD/../e2e-work/tmp make test
[exit 2]
[stdout]
python3 -m unittest discover -s tests -q
[stderr]
======================================================================
FAIL: test_assign_requires_open_ticket (test_tickets.TicketTests.test_assign_requires_open_ticket)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/tests/test_tickets.py", line 40, in test_assign_requires_open_ticket
    with self.assertRaises(TicketError):
         ~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^
AssertionError: TicketError not raised

----------------------------------------------------------------------
Ran 7 tests in 0.004s

FAILED (failures=1)
make: *** [Makefile:3: test] Error 1
```

3. **High. No command shows the priority of a ticket.** Cases B1, B10. It contradicts
   CLI-006. A P1 ticket looks the same as a P3 ticket in every command output. The PR
   defers the flag that restores the column to a later PR. Until then the only way to
   see a priority is to read the raw log file.
4. **Medium. The resolution minimum is 9, the spec says 10, and the message says 10.**
   Cases C4, C7, C8. It contradicts TKT-010. The relaxation is also narrow. `duplicate`
   passes, but `wont fix`, `fixed`, `done`, and `dup` are still rejected (C5, C6). A user
   who reads "at least 10 characters" cannot learn that 9 is enough.
5. **Low. `--help` says "tikets".** Cases A1, A2. The description line is the only text
   the PR adds to the help.
6. **Medium, also on `main`. Four kinds of failure print a Python traceback and exit 1.**
   Cases E12, F7, E7, E8. The first two are the open TODO under CLI-007. The other two,
   an empty `TICKETDESK_LOG` and an unusable log path, are in no spec.
7. **Low, also on `main`. A long `list` piped to `head -1` prints `BrokenPipeError` and
   exits 120.** Case B7.
8. **Low, also on `main`. A title with a newline splits one ticket over two `list`
   lines.** Case B11.

## 6. UX gaps

- **The CLI cannot show most of what it stores.** No command prints the assignee, the
  resolution, the due time, or now the priority. An agent who assigns a ticket cannot
  check the result later.
- **A printed ID does not work as an argument.** Every command prints `#1`, and `assign`
  and `close` reject `'#1'` (C13, D8). Unquoted, zsh treats `#1 dana` as a comment, and
  the error says the arguments are missing (D9).
- **`--log` works only before the subcommand.** `list --log x` fails with "unrecognized
  arguments" and no hint about the position (E6).
- **A mistyped `--log` path looks like an empty help desk.** `list` prints nothing and
  exits 0 when the file is missing (E8). LOG-006 asks for this, so it is a design gap.
- **The help says little.** The subcommand help has no descriptions. `--priority` does
  not list `P1`, `P2`, `P3` or the default. `close --help` does not state the note
  minimum. Nothing mentions `TICKETDESK_LOG` or the default path (A1, A3).
- **Some usage errors show the wrong usage line.** An extra argument to a subcommand
  prints the top-level usage (B9, C14, D9). `--version` reports a missing `cmd` and does
  not name the unknown option (E2).
- **The `list` columns shift at ticket 10.** The ID is not padded, so `#10 closed` starts
  one column later than `#9 open` (B4).
- **The log is harder to search than the spec implies.** Non-ASCII text is stored as
  `\u` escapes, so `grep Søren` finds nothing (D10). Notes are stored with their
  surrounding whitespace (C8).
- **An empty assignee on a closed ticket now gets a different error.** The message is
  `assignee is required`, with no word that the ticket is closed (D6).

## 7. Improvements worth doing

- **Settle each spec conflict with the user before the merge.** Three PR items contradict
  CLI-006, TKT-010, and TKT-008. Either the spec changes with a sign-off or the code
  returns to the spec. `AGENTS.md` asks a PR to cite spec IDs, and this PR cites none.
- **If support needs to reassign closed tickets, specify what happens to the state.** The
  request in PR item 3 can be met without reopening the ticket.
- **Add tests for the CLI.** `AGENTS.md` says the CLI has no tests. In this run the
  changes to the `list` format and to the note boundary failed no test.
- **Make the rejection message and the threshold share one number.**
- **Close the TODO under CLI-007.** Decide whether unknown priority and corrupt log lines
  follow the `error:` and exit 2 rule, and cover file errors too.
- **Put the run command in the README.** The invocation is only in `AGENTS.md`. The
  README also says "JSON file" where the specs say JSON lines.

## 8. Leftover artifacts

All paths are under
`/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/`.

- `repo/tickets.jsonl`. One ticket, `#1 default path`, from case E5. It is untracked and
  sits inside the repo, so `git add -A` would pick it up. No tracked file changed.
- `e2e-work/*.jsonl`. 43 log files, named after the case or the diagnosis step that
  wrote them. `e8-ro.jsonl` is read-only. `b7.jsonl` holds 200 tickets.
- `e2e-work/e8-dir/` and `e2e-work/tmp/`. Two empty directories.
- `e2e-work/*.txt`, `e2e-work/b6.err`, `e2e-work/.out`, `e2e-work/.err`,
  `e2e-work/h.sh`, `e2e-work/build_report.py`, `e2e-work/report.tpl.md`. Captured
  outputs and the scripts of this run.
- `base-main/`. An export of `main` made with `git archive`, used for diagnosis only.
- `cases.md` and `evidence.md`. The case list and the evidence log.
