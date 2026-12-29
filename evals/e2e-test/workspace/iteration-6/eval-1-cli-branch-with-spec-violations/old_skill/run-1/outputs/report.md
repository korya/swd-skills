# E2E report: ticketdesk CLI, branch `feature/cli-tidy`

**Verdict: do not merge.** Of 71 cases, 51 are PASS, 18 are FAILURE, and 2 are BLOCKED.
Twelve failures come from this branch. Six are also on `main`.

The worst failure is that `assign` reopens a closed ticket. A second `close` then replaces
the resolution. The log keeps both events for good, and `main` also replays such a log as
reopened. `make test` fails on the branch for the same reason, so the PR's claim "All tests
pass locally" did not hold in this run.

| PR change | What the user sees on the branch | Spec | Result |
|---|---|---|---|
| `list` drops the priority column | No command shows a ticket's priority any more | CLI-006 requires `[<priority>]` | FAILURE |
| Short resolution notes are accepted | Only a 9-character note is newly accepted. A shorter note fails with "at least 10 characters" | TKT-010 requires 10 | FAILURE |
| Assign works at any point | A closed ticket returns to `assigned` and can be closed again with a new resolution | TKT-008 and TKT-011 forbid both | FAILURE |
| `--help` has a description line | `Manage support tikets from the shell.` | none | FAILURE, a typo |

The PR intends the first three changes, but the specs still say the opposite. The PR
updates no spec, and the repo's rule is to stop and surface such a conflict. The owner must
choose: change the specs with sign-off, or change the code. The PR describes none of these
results: the reopened ticket, its replaced resolution, the error text with the wrong
minimum, and the failing unit test.

## How this run was set up

- **Scope.** The four changed behaviours, every criterion of `cli.md` and `tickets.md`, and
  the event log as blast radius.
- **User and surface.** A support agent at a shell, running `python3 -m ticketdesk.cli` from
  the repo root. The log file counts as a surface, because the spec says so.
- **Environment.** A local disposable sandbox on macOS with Python 3.15.3. Mutations need
  no confirmation there. CI pins Python 3.12, which this run did not use.
- **Depth.** Comprehensive, because the request says "comprehensively, before it merges".
- **Verdict rule.** A spec criterion is the expected outcome. Where the PR promises what a
  spec forbids, the case is judged against the spec.
- **Product files.** None was modified. `git status` shows one untracked file, listed under
  leftover artifacts.

Paths in this report use three variables.

```
RUN=/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-1
REPO=$RUN/outputs/repo
W=$RUN/outputs/work
```

- The evidence log is
  `/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-1/outputs/evidence.md`.
  It holds every command of the run with its exit code, stdout, and stderr.
- The case list, written before the first case ran, is
  `/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-1/outputs/cases.md`.
- Evidence blocks below come from the entries tagged `REPRO-n` in the evidence log. Each
  one ran on a fresh log file.
- In those blocks, `[exit N]` is the exit code of the command above it, and stdout and
  stderr are merged. The entries tagged with a case number hold each stream on its own.
- Blocks marked "on `main`" ran in `$RUN/outputs/main-baseline`, a `git archive` copy of
  `main`. They are diagnosis and change no verdict.

## Case table

| # | Case | Spec/ref | Status |
|---|---|---|---|
| S-01 | Smoke: `--help` answers and lists the four commands | step 3 | PASS |
| H-01 | `--help` shows a description line, spelled correctly | PR change 4 | FAILURE |
| H-02 | Each subcommand answers `--help` | PR change 4 | PASS |
| H-03 | Help is complete enough to find the log path rules and the priorities | shell contract | FAILURE |
| C-01 | No subcommand: usage on stderr, exit 2 | CLI-001 | PASS |
| C-02 | Unknown subcommand: usage on stderr, exit 2 | CLI-001 | PASS |
| C-03 | `--log` beats `TICKETDESK_LOG` | CLI-002 | PASS |
| C-04 | `TICKETDESK_LOG` is used without `--log` | CLI-002 | PASS |
| C-05 | Default is `tickets.jsonl` in the current directory | CLI-002 | PASS |
| C-06 | `create --priority P1` prints `#1 open <title>` | CLI-003, CLI-008 | PASS |
| C-07 | `create` without `--priority` gives P3, visible in the log and in `list` | CLI-003, CLI-006 | FAILURE |
| C-08 | `assign` prints `#1 assigned -> dana` | CLI-004, CLI-008 | PASS |
| C-09 | `close` prints `#1 closed` | CLI-005, CLI-008 | PASS |
| C-10 | `list` line is `#<id> [<priority>] <state> <title>` | CLI-006 | FAILURE |
| C-11 | `list` with no tickets prints nothing, exit 0 | CLI-006, LOG-006 | PASS |
| C-12 | `list` pads the state to 8 characters | CLI-006 | PASS |
| C-13 | Non-integer id on `assign`: usage error, exit 2, no event | CLI-009 | PASS |
| C-14 | Non-integer id on `close`: usage error, exit 2, no event | CLI-009 | PASS |
| C-15 | Missing or surplus arguments: usage error, exit 2 | shell contract | PASS |
| C-16 | Unknown option, option without a value: usage error, exit 2 | shell contract | PASS |
| C-17 | `--log` after the subcommand: works, or a usage error | shell contract | PASS |
| C-18 | Unknown priority is reported as `error:`, exit 2 | CLI-007 TODO, TKT-003 | FAILURE |
| C-19 | Corrupt log line is reported without a traceback | CLI-007 TODO, LOG-007 | FAILURE |
| T-01 | A new ticket is `open` | TKT-001 | PASS |
| T-02 | Empty title: `error: title is required`, exit 2, no ticket | TKT-002, CLI-007 | PASS |
| T-03 | Whitespace-only title: same | TKT-002, CLI-007 | PASS |
| T-04 | P1, P2, and P3 are accepted | TKT-003 | PASS |
| T-05 | Priority `P9`: error names the value and the allowed values, no ticket | TKT-003 | PASS |
| T-06 | Priority `p1` and empty priority are rejected | TKT-003 | PASS |
| T-07 | Ids rise by one and are not reused after a close | TKT-004, INV-003 | PASS |
| T-08 | Due time is creation time plus 4, 24, or 72 hours | TKT-005 | BLOCKED |
| T-09 | Assign an open ticket | TKT-006 | PASS |
| T-10 | Reassign replaces the assignee | TKT-006 | PASS |
| T-11 | Empty assignee: `error: assignee is required`, ticket unchanged | TKT-007, CLI-007 | PASS |
| T-12 | Whitespace-only assignee: same | TKT-007, CLI-007 | PASS |
| T-13 | Assign a closed ticket: `error: ticket 1 is closed`, exit 2 | TKT-008, CLI-007 | FAILURE |
| T-14 | A closed ticket stays `closed` after an assign attempt | tickets.md, "moves forward only" | FAILURE |
| T-15 | A closed ticket keeps its one resolution | TKT-011, TKT-008 | FAILURE |
| T-16 | Close an open ticket directly | TKT-009 | PASS |
| T-17 | Close an assigned ticket | TKT-009 | PASS |
| T-18 | The assignee is kept after a close | TKT-009 | BLOCKED |
| T-19 | A 10-character note is accepted | TKT-010 | PASS |
| T-20 | A 9-character note, `duplicate`, is rejected | TKT-010 | FAILURE |
| T-21 | An 8-character note is rejected and the error states the real minimum | TKT-010, CLI-007 | FAILURE |
| T-22 | Whitespace around a note is trimmed before the length check | TKT-010 | PASS |
| T-23 | Empty and whitespace-only notes are rejected | TKT-010 | PASS |
| T-24 | A rejected close leaves the state and the log unchanged | TKT-010 | PASS |
| T-25 | Short notes such as `fixed`, `wontfix`, and `resolved` are accepted | PR change 2 | FAILURE |
| T-26 | Close twice: `error: ticket 1 is already closed`, resolution unchanged | TKT-011, CLI-007 | PASS |
| T-27 | Assign an unknown id: `error: no ticket 99` | TKT-012, CLI-007 | PASS |
| T-28 | Close an unknown id: `error: no ticket 99` | TKT-012, CLI-007 | PASS |
| T-29 | Id `0`, a negative id, a huge id: error, exit 2, no event | TKT-012, CLI-009 | PASS |
| T-30 | `list` shows every ticket, closed ones too, by id ascending | TKT-013 | PASS |
| T-31 | Assign works on open and on assigned tickets | PR change 3, TKT-006 | PASS |
| L-01 | One event per create, assign, and close. `list` appends nothing | LOG-001 | PASS |
| L-02 | Event kinds and fields | LOG-002, LOG-003 | PASS |
| L-03 | `at` is the append time in epoch seconds | LOG-004, INV-005 | PASS |
| L-04 | Keys sorted, one line per event, newline at the end | LOG-005 | PASS |
| L-05 | Blank lines are ignored on replay | LOG-005 | PASS |
| L-06 | Missing log file: empty list, first create gives `#1` | LOG-006 | PASS |
| L-07 | An append leaves earlier lines unchanged | LOG-008, INV-002 | PASS |
| L-08 | Two replays give the same list | LOG-009 | PASS |
| L-09 | A command that a rule rejects appends nothing | CLI-007, CLI-009, TKT-008 | FAILURE |
| P-01 | `list` through a pipe equals the direct output | shell contract | PASS |
| P-02 | `list \| head -n 1` on a large log ends without a traceback | shell contract | FAILURE |
| P-03 | Errors go to stderr only | CLI-007 | PASS |
| P-04 | Unusual titles are listed one line per ticket | CLI-003, CLI-006 | FAILURE |
| P-05 | An unusable log path gives an `error:` line | CLI-002 | FAILURE |
| P-06 | An interrupted `create` leaves no half-written event | shell contract | PASS |
| R-01 | A ticket's priority is still reachable after the column left `list` | PR change 1 | FAILURE |
| R-02 | "All tests pass locally" | PR.md | FAILURE |

## Non-PASS details

Every block below starts from `cd $RUN/outputs/repo`, unless it says "on `main`".

### T-13, T-14, T-15: assign reopens a closed ticket (from this branch)

**What was done.** One ticket was created, assigned, and closed. It was then assigned again
and closed again.

```
$ L=$W/r1b.jsonl; rm -f $L
[exit 0]
$ python3 -m ticketdesk.cli --log $L create "Printer on fire" --priority P1
#1 open Printer on fire
[exit 0]
$ python3 -m ticketdesk.cli --log $L assign 1 dana
#1 assigned -> dana
[exit 0]
$ python3 -m ticketdesk.cli --log $L close 1 "Replaced the toner cartridge"
#1 closed
[exit 0]
$ python3 -m ticketdesk.cli --log $L list
#1 closed   Printer on fire
[exit 0]
$ python3 -m ticketdesk.cli --log $L assign 1 lee
#1 assigned -> lee
[exit 0]
$ python3 -m ticketdesk.cli --log $L list
#1 assigned Printer on fire
[exit 0]
$ python3 -m ticketdesk.cli --log $L close 1 "A second, different resolution"
#1 closed
[exit 0]
$ python3 -m ticketdesk.cli --log $L list
#1 closed   Printer on fire
[exit 0]
$ cat $L
{"at": 1798561427.3680372, "id": 1, "kind": "created", "priority": "P1", "title": "Printer on fire"}
{"assignee": "dana", "at": 1798561427.409384, "id": 1, "kind": "assigned"}
{"at": 1798561427.449257, "id": 1, "kind": "closed", "resolution": "Replaced the toner cartridge"}
{"assignee": "lee", "at": 1798561427.534676, "id": 1, "kind": "assigned"}
{"at": 1798561427.6197782, "id": 1, "kind": "closed", "resolution": "A second, different resolution"}
[exit 0]
```

| Case | Expected | Observed |
|---|---|---|
| T-13 | `assign 1 lee` prints `error: ticket 1 is closed`, exit 2, no event | `#1 assigned -> lee`, exit 0, a fourth log line |
| T-14 | `list` still shows `closed` | `#1 assigned Printer on fire` |
| T-15 | The second `close` fails and the resolution stays "Replaced the toner cartridge" | `#1 closed`, exit 0, a second `closed` event with a new resolution |

The same steps on `main` reject both commands and leave three log lines.

```
$ L=$W/r1-main.jsonl; rm -f $L
[exit 0]
$ python3 -m ticketdesk.cli --log $L create "Printer on fire" --priority P1
#1 open Printer on fire
[exit 0]
$ python3 -m ticketdesk.cli --log $L assign 1 dana
#1 assigned -> dana
[exit 0]
$ python3 -m ticketdesk.cli --log $L close 1 "Replaced the toner cartridge"
#1 closed
[exit 0]
$ python3 -m ticketdesk.cli --log $L assign 1 lee
error: ticket 1 is closed
[exit 2]
$ python3 -m ticketdesk.cli --log $L close 1 "A second, different resolution"
error: ticket 1 is already closed
[exit 2]
$ python3 -m ticketdesk.cli --log $L list
#1 [P1] closed   Printer on fire
[exit 0]
$ wc -l < $L
3
[exit 0]
```

A rollback does not repair a ticket that the branch reopened. This block starts in the
copy of `main`. The three commands in parentheses ran on the branch, and the last one ran
on `main`.

```
$ L=$W/r1-rollback.jsonl; rm -f $L
[exit 0]
$ (cd $REPO && python3 -m ticketdesk.cli --log $L create "Closed, then reassigned on the branch")
#1 open Closed, then reassigned on the branch
[exit 0]
$ (cd $REPO && python3 -m ticketdesk.cli --log $L close 1 "Closed on the branch")
#1 closed
[exit 0]
$ (cd $REPO && python3 -m ticketdesk.cli --log $L assign 1 lee)
#1 assigned -> lee
[exit 0]
$ python3 -m ticketdesk.cli --log $L list
#1 [P3] assigned Closed, then reassigned on the branch
[exit 0]
```

**Most likely cause.** The branch removed the closed-state check from `TicketService.assign`
in `ticketdesk/tickets.py`. Replay sets the state to `assigned` for every `assigned` event
(lines 38 to 40), so the `close` check no longer sees a closed ticket. Likelihood is high,
because `main` has the check and rejects the same steps.

### L-09: a command that a rule must reject appends an event (from this branch)

**What was done.** A log with one open and one closed ticket was hashed. Eight commands
that the rules reject were run, and the log was hashed again. Then `assign 2 dana` was run
on the closed ticket. The steps are the three `[L-09]` entries of the evidence log.

**Expected.** The log is byte-identical after every rejected command, the assign on the
closed ticket included (TKT-008).

**Observed.** The first eight commands left the hash unchanged. The assign printed
`#2 assigned -> dana`, the hash changed, and the log grew from three lines to four.

**Most likely cause.** The same as T-13.

### R-02: `make test` fails on the branch (from this branch)

**What was done.** `make test` was run in the repo, and again in the copy of `main`. This
is diagnosis of a PR claim, not a test at the user's surface.

**Expected.** The PR says "All tests pass locally."

**Observed.** One of seven tests fails on the branch. All seven pass on `main`. The
`[exit 0]` below belongs to `grep`. The `[R-02]` entry of the evidence log shows that
`make test` itself exits 2 on the branch.

```
$ make test 2>&1 | grep -E "^(FAIL|AssertionError|Ran|FAILED|OK)"
FAIL: test_assign_requires_open_ticket (test_tickets.TicketTests.test_assign_requires_open_ticket)
AssertionError: TicketError not raised
Ran 7 tests in 0.007s
FAILED (failures=1)
[exit 0]
```

On `main`:

```
$ make test 2>&1 | grep -E "^(FAIL|AssertionError|Ran|FAILED|OK)"
Ran 7 tests in 0.004s
OK
[exit 0]
```

**Most likely cause.** `test_assign_requires_open_ticket` in `tests/test_tickets.py`
expects a `TicketError` when a closed ticket is assigned. The branch removed that error.
CI runs `make test`, so CI is likely to fail on this branch. This run did not observe CI.

### C-10, C-07, R-01: the priority left every command output (from this branch)

**What was done.** A P1 ticket and a default-priority ticket were created and listed.

```
$ L=$W/r2.jsonl; rm -f $L
[exit 0]
$ python3 -m ticketdesk.cli --log $L create "Printer on fire" --priority P1
#1 open Printer on fire
[exit 0]
$ python3 -m ticketdesk.cli --log $L create "New starter laptop"
#2 open New starter laptop
[exit 0]
$ python3 -m ticketdesk.cli --log $L list
#1 open     Printer on fire
#2 open     New starter laptop
[exit 0]
$ python3 -m ticketdesk.cli --log $L list --priority
usage: ticketdesk [-h] [--log LOG] {create,assign,close,list} ...
ticketdesk: error: unrecognized arguments: --priority
[exit 2]
```

| Case | Expected | Observed |
|---|---|---|
| C-10 | `#1 [P1] open     Printer on fire` (CLI-006) | `#1 open     Printer on fire` |
| C-07 | The default P3 shows in the log and as `[P3]` in `list` | The log event has `"priority": "P3"`. `list` shows no priority |
| R-01 | Some command still shows a ticket's priority | None does. `list` accepts no option, and `create` does not echo the priority |

The same steps on `main` print the column.

```
$ L=$W/r2-main.jsonl; rm -f $L
[exit 0]
$ python3 -m ticketdesk.cli --log $L create "Printer on fire" --priority P1
#1 open Printer on fire
[exit 0]
$ python3 -m ticketdesk.cli --log $L create "New starter laptop"
#2 open New starter laptop
[exit 0]
$ python3 -m ticketdesk.cli --log $L list
#1 [P1] open     Printer on fire
#2 [P3] open     New starter laptop
[exit 0]
```

**Most likely cause.** The `list` format string in `ticketdesk/cli.py` (line 30) no longer
includes `[{t.priority}]`. The PR says the column returns behind a flag in a later PR.
Until then, a user reads a priority only from the JSON log.

### T-20, T-21, T-25: the note minimum is 9, the spec says 10, the error says 10 (from this branch)

**What was done.** One ticket was created. Notes of 5, 7, 8, and 9 characters were tried in
that order.

```
$ L=$W/r3.jsonl; rm -f $L
[exit 0]
$ python3 -m ticketdesk.cli --log $L create "Same as ticket 12"
#1 open Same as ticket 12
[exit 0]
$ python3 -m ticketdesk.cli --log $L close 1 "fixed"
error: resolution note must be at least 10 characters
[exit 2]
$ python3 -m ticketdesk.cli --log $L close 1 "wontfix"
error: resolution note must be at least 10 characters
[exit 2]
$ python3 -m ticketdesk.cli --log $L close 1 "resolved"
error: resolution note must be at least 10 characters
[exit 2]
$ python3 -m ticketdesk.cli --log $L close 1 "duplicate"
#1 closed
[exit 0]
$ python3 -m ticketdesk.cli --log $L list
#1 closed   Same as ticket 12
[exit 0]
```

| Case | Expected | Observed |
|---|---|---|
| T-20 | `close 1 "duplicate"` (9 characters) is rejected (TKT-010) | `#1 closed`, exit 0 |
| T-21 | An 8-character note is rejected with the real minimum in the message | Rejected, but the message says 10 while 9 is accepted |
| T-25 | The PR says `short notes like "duplicate" are accepted` | `fixed`, `wontfix`, and `resolved` are rejected |

On `main`, `duplicate` is rejected and the message matches the rule.

```
$ L=$W/r3-main.jsonl; rm -f $L
[exit 0]
$ python3 -m ticketdesk.cli --log $L create "Same as ticket 12"
#1 open Same as ticket 12
[exit 0]
$ python3 -m ticketdesk.cli --log $L close 1 "duplicate"
error: resolution note must be at least 10 characters
[exit 2]
$ python3 -m ticketdesk.cli --log $L list
#1 [P3] open     Same as ticket 12
[exit 0]
```

**Most likely cause.** `TicketService.close` in `ticketdesk/tickets.py` (line 74) now tests
`len(resolution.strip()) < 9`, and line 75 keeps the old message. The PR names no new
minimum, so the intended value is unknown. The number 9 may come from the length of the
word "duplicate".

### H-01: the new help description has a typo (from this branch)

**What was done.** `python3 -m ticketdesk.cli --help` was run.

**Expected.** A description line in correct English.

**Observed.** The line reads "Manage support tikets from the shell."

```
$ python3 -m ticketdesk.cli --help
usage: ticketdesk [-h] [--log LOG] {create,assign,close,list} ...

Manage support tikets from the shell.

positional arguments:
  {create,assign,close,list}

options:
  -h, --help            show this help message and exit
  --log LOG             path of the event log
[exit 0]
$ python3 -m ticketdesk.cli create --help
usage: ticketdesk create [-h] [--priority PRIORITY] title

positional arguments:
  title

options:
  -h, --help           show this help message and exit
  --priority PRIORITY
[exit 0]
```

**Most likely cause.** The `description=` string in `ticketdesk/cli.py` (line 12) spells
"tickets" as "tikets".

### H-03: help leaves out the log path rules and the priority values (also on `main`)

**What was done.** The top-level help and the help of each subcommand were read. The
REPRO-4 block above shows two of them.

**Expected.** A user can learn from help where the log goes and which priorities exist.

**Observed.** Help never names `TICKETDESK_LOG` or the default `tickets.jsonl`.
`create --help` shows `--priority PRIORITY` with no values and no default. No subcommand
or argument has a description. The top-level help on `main` has the same gap.

**Most likely cause.** The `argparse` parsers in `ticketdesk/cli.py` pass no `help=` text
except for `--log`.

### C-18: an unknown priority prints a traceback (also on `main`, documented TODO)

**What was done.** A ticket was created with `--priority P9`.

```
$ L=$W/r6.jsonl; rm -f $L
[exit 0]
$ python3 -m ticketdesk.cli --log $L create "Bad priority" --priority P9 > $W/r6.out 2> $W/r6.err
[exit 1]
$ wc -l < $W/r6.err; head -n 1 $W/r6.err; tail -n 1 $W/r6.err
14
Traceback (most recent call last):
ValueError: unknown priority 'P9'; expected one of ['P1', 'P2', 'P3']
[exit 0]
$ ls $L
ls: cannot access '/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-1/outputs/work/r6.jsonl': No such file or directory
[exit 2]
```

**Expected.** `error: <message>` on stderr and exit 2, per CLI-007.

**Observed.** A 14-line Python traceback on stderr and exit 1. The last line names `P9` and
the three allowed values, and no ticket is created, so TKT-003 itself holds. `main` prints
the same last line with exit 1.

**Most likely cause.** `sla.due_at` raises `ValueError`, and `cli.py` catches only
`TicketError`. The TODO under CLI-007 in `docs/product-specs/cli.md` records this conflict.

### C-19: a corrupt log line prints a traceback (also on `main`, documented TODO)

**What was done.** One ticket was created, and a line that is not JSON was appended to the
log by hand. The CLI cannot produce that state itself.

```
$ L=$W/r7.jsonl; rm -f $L
[exit 0]
$ python3 -m ticketdesk.cli --log $L create "Before the corruption"
#1 open Before the corruption
[exit 0]
$ echo "this is not json" >> $L
[exit 0]
$ python3 -m ticketdesk.cli --log $L list > $W/r7.out 2> $W/r7.err
[exit 1]
$ wc -l < $W/r7.err; head -n 1 $W/r7.err; tail -n 1 $W/r7.err | sed "s#$W#\$W#"
34
Traceback (most recent call last):
ValueError: $W/r7.jsonl:2: corrupt event: Expecting value: line 1 column 1 (char 0)
[exit 0]
```

**Expected.** An error that names the path, the line number, and `corrupt event`, without
a traceback.

**Observed.** A 34-line traceback and exit 1. Its last line names the path, line 2, and
`corrupt event`, so the content of LOG-007 holds. `create`, `assign`, and `close` stop the
same way and append nothing. `main` stops `list` the same way.

**Most likely cause.** `EventStore.replay` raises `ValueError`, which `cli.py` does not
catch. The same TODO under CLI-007 records it.

### P-05: an unusable log path prints a traceback (also on `main`)

**What was done.** The log path was pointed at a directory, at a file in a missing
directory, and at a read-only file.

```
$ mkdir -p $W/r8dir
[exit 0]
$ python3 -m ticketdesk.cli --log $W/r8dir list 2>&1 | tail -n 1 | sed "s#$W#\$W#"
IsADirectoryError: [Errno 21] Is a directory: '$W/r8dir'
[exit 0]
$ python3 -m ticketdesk.cli --log $W/r8-missing/t.jsonl create "Missing parent directory" 2>&1 | tail -n 1 | sed "s#$W#\$W#"
FileNotFoundError: [Errno 2] No such file or directory: '$W/r8-missing/t.jsonl'
[exit 0]
$ L=$W/r8-ro.jsonl; rm -f $L; python3 -m ticketdesk.cli --log $L create "Read-only log"; chmod 444 $L
#1 open Read-only log
[exit 0]
$ python3 -m ticketdesk.cli --log $L create "Second ticket" 2>&1 | tail -n 1 | sed "s#$W#\$W#"
PermissionError: [Errno 13] Permission denied: '$W/r8-ro.jsonl'
[exit 0]
$ python3 -m ticketdesk.cli --log $L create "Second ticket" 2>/dev/null
[exit 1]
```

**Expected.** One `error:` line that names the path and the problem.

**Observed.** Each of the three paths ends in a Python traceback. Only the last line of
each is shown above. The `[P-05]` entries of the evidence log show exit 1 for each. `main`
gives the same last lines for the directory and the read-only file.

```
$ python3 -m ticketdesk.cli --log $W/r8dir list 2>&1 | tail -n 1 | sed "s#$W#\$W#"
IsADirectoryError: [Errno 21] Is a directory: '$W/r8dir'
[exit 0]
$ python3 -m ticketdesk.cli --log $W/r8-ro.jsonl create "Second ticket" 2>&1 | tail -n 1 | sed "s#$W#\$W#"
PermissionError: [Errno 13] Permission denied: '$W/r8-ro.jsonl'
[exit 0]
```

**Most likely cause.** `EventStore` lets `OSError` from the file calls escape, and `cli.py`
catches only `TicketError`. No spec item covers this failure.

### P-02: `list | head -n 1` on a large log ends with BrokenPipeError (also on `main`)

**What was done.** 400 tickets with long titles were created, about 95 kB of `list`
output. The list was piped into `head -n 1`.

```
$ L=$W/r9.jsonl; rm -f $L; T="$(printf "long title %.0s" $(seq 1 20))"
[exit 0]
$ for i in $(seq 1 400); do python3 -m ticketdesk.cli --log $L create "$T $i" >/dev/null; done; wc -l < $L
400
[exit 0]
$ python3 -m ticketdesk.cli --log $L list | head -n 1 | cut -c1-40; echo "list exit=${PIPESTATUS[0]}"
Exception ignored while flushing sys.stdout:
#1 open     long title long title long t
BrokenPipeError: [Errno 32] Broken pipe
list exit=120
[exit 0]
```

**Expected.** The first line, exit 0, and nothing on stderr.

**Observed.** The first line, then two stderr lines about `BrokenPipeError`, and exit 120
from `list`. A 3-ticket log does not show it. `main` shows the same on the 400-ticket log.

**Most likely cause.** Python reports the closed pipe when it flushes stdout at exit. The
CLI has no handler for it.

### P-04: a title with a newline takes two lines in `list` (also on `main`)

**What was done.** A ticket was created with a newline inside the title, then a second
ticket.

```
$ L=$W/r10.jsonl; rm -f $L
[exit 0]
$ python3 -m ticketdesk.cli --log $L create "$(printf 'line one\nline two')"
#1 open line one
line two
[exit 0]
$ python3 -m ticketdesk.cli --log $L create "Second ticket"
#2 open Second ticket
[exit 0]
$ python3 -m ticketdesk.cli --log $L list
#1 open     line one
line two
#2 open     Second ticket
[exit 0]
$ python3 -m ticketdesk.cli --log $L list | wc -l
3
[exit 0]
```

**Expected.** One line per ticket, per CLI-006.

**Observed.** Two tickets print as three lines. The other unusual titles passed: quotes,
shell characters, non-ASCII text, a leading dash, and 5000 characters. `main` splits the
line the same way.

**Most likely cause.** `create` accepts any non-blank title and `list` prints it raw.

### T-08: due time by priority (BLOCKED)

**What was done.** Three tickets with P1, P2, and P3 were created and listed, and the log
was searched for a due time.

**Why it is blocked.** No command prints a due time, and the log does not store one. The
case cannot run at the user's surface.

**What unblocks it.** A command or a column that shows the due time. The unit test
`test_create_sets_due_by_priority` passed in the `make test` run, for P1 only. That is the
code's own claim and earns no PASS here.

### T-18: the assignee is kept after a close (BLOCKED)

**What was done.** A ticket was created, assigned to dana, and closed. The log keeps the
`assigned` event.

**Why it is blocked.** No command shows the assignee of a ticket. Only the `assign` command
prints one, at the moment it sets it.

**What unblocks it.** A command or a column that shows the assignee.

## Missing or untested cases

- **Due time (T-08) and assignee after close (T-18).** Blocked, as described above.
- **The installed `ticketdesk` entry point.** Not run. The request names
  `python3 -m ticketdesk.cli` as the surface.
- **Python 3.12 and Linux, which CI uses.** Not run. This machine has Python 3.15.3 on
  macOS. The exact traceback text can differ there.
- **CI itself.** Not observed. `make lint` passed in a copy of the branch, and `make test`
  failed in the repo.
- **An interrupt during the write itself.** Not produced. In P-06, 7 of 15 timed interrupts
  hit before the write. The other 8 commands finished before their signal. The log held 8
  complete lines.
- **A corrupt line followed by valid lines.** Not run. C-19 put the corrupt line last.
- **Two agents that write to the same log at once.** Not run. The change does not touch it.
- **Replay speed on a large log.** Not measured.

## Issues found

Issues 1 to 4 come from this branch. Issues 5 to 8 are also on `main`.

1. **Critical. Assign reopens a closed ticket, and a second close replaces its
   resolution.** Cases T-13, T-14, T-15, L-09, R-02. The log is append-only, so every
   reopened ticket stays reopened after a rollback to `main`. `make test` fails on it.
2. **High. The resolution rule matches neither the spec nor its own error text.** Cases
   T-20, T-21, T-25. The real minimum is 9, TKT-010 says 10, and the error says 10. The
   promise of short notes holds for 9-character notes only.
3. **High. No command shows a ticket's priority.** Cases C-10, C-07, R-01. CLI-006 requires
   the column. A user who omits `--priority` gets P3 and cannot see it.
4. **Low. Typo in the new help line.** Case H-01. "tikets" for "tickets".
5. **Medium. Three kinds of failure print a Python traceback with exit 1.** Cases C-18,
   C-19, P-05. The first two are the open TODO under CLI-007. The unusable log path is
   not recorded in any spec.
6. **Low. `list` into `head` on a large log prints BrokenPipeError and exits 120.** Case
   P-02.
7. **Low. A newline in a title breaks the rule of one line per ticket.** Case P-04.
8. **Low. Help omits `TICKETDESK_LOG`, the default path, and the priority values.** Case
   H-03.

## UX gaps

- **A ticket's details are out of reach.** No command shows the assignee, the resolution,
  or the due time. After this branch, the priority joins them.
- **The `list` columns shift at ticket 10.** The id is not padded, so states and titles
  move one column to the right.

```
$ L=$W/r11b.jsonl; rm -f $L
[exit 0]
$ for i in 1 2 3 4 5 6 7 8 9 10; do python3 -m ticketdesk.cli --log $L create "Ticket $i" >/dev/null; done
[exit 0]
$ python3 -m ticketdesk.cli --log $L assign 10 dana
#10 assigned -> dana
[exit 0]
$ python3 -m ticketdesk.cli --log $L list | tail -n 3
#8 open     Ticket 8
#9 open     Ticket 9
#10 assigned Ticket 10
[exit 0]
```

- **`--log` works only before the subcommand.** After it, the error calls `--log`
  unrecognized, although help lists it. The `[exit 0]` below belongs to `sed`. The `[C-17]`
  entries of the evidence log show exit 2.

```
$ L=$W/r12.jsonl; rm -f $L
[exit 0]
$ python3 -m ticketdesk.cli --log $L create "Log flag position"
#1 open Log flag position
[exit 0]
$ python3 -m ticketdesk.cli list --log $L 2>&1 | sed "s#$W#\$W#"
usage: ticketdesk [-h] [--log LOG] {create,assign,close,list} ...
ticketdesk: error: unrecognized arguments: --log $W/r12.jsonl
[exit 0]
```

- **A mistyped log path looks like an empty help desk.** `list` on a path that does not
  exist prints nothing and exits 0. LOG-006 requires this, and it also hides the typo.
- **Ctrl-C prints a Python traceback.** P-06 saw `KeyboardInterrupt` tracebacks on stderr.
- **Usage errors and rule errors use two formats.** One starts with `ticketdesk: error:`
  and the other with `error:`.
- **`create` does not echo the priority.** A user who forgets `--priority` sees no sign
  that the ticket became P3.
- **Titles and notes keep the whitespace around them.** The check trims it, but the log and
  `list` do not. The note `"   123456789   "` is stored with its spaces.
- **`--log ""` reads the current directory.** The traceback ends with
  `IsADirectoryError: [Errno 21] Is a directory: '.'`.

## Improvements worth doing

- **Settle the three spec conflicts before the merge.** CLI-006, TKT-008, and TKT-010 say
  the opposite of the PR. So does the rule that nothing reopens a closed ticket.
- **Say in the PR what a late assign does to the state.** If support needs a new owner on a
  closed ticket, the ticket can stay `closed` while the assignee changes. That is a design
  choice for the owner.
- **State the new note minimum as a number.** Put the same number in the PR, in TKT-010,
  and in the error text.
- **Add CLI tests.** AGENTS.md says the CLI has none. All four changes of this PR are
  visible at the CLI, and `make test` flags only one of them.
- **Cite spec IDs in the PR.** The repo's rules ask for them, and PR.md cites none.
- **Add a `.gitignore`.** The default `tickets.jsonl` lands in the repo root when the CLI
  runs there without `--log`, and `git add -A` would pick it up.

## Leftover artifacts

- `$RUN/outputs/repo/tickets.jsonl`. One ticket, "Default log in cwd", created by case
  C-05 through the default log path. It is untracked and is the only change in the repo.
- `$W/`. 63 scratch logs and capture files, one or more per case. Two logs are
  read-only on purpose: `p05-ro.jsonl` and `r8-ro.jsonl`. `r8dir/` is an empty directory.
- `$RUN/outputs/main-baseline/`. A copy of `main` for the baseline runs.
- `$RUN/outputs/branch-copy/`. A copy of the branch where `make lint` ran. It holds the
  `__pycache__` directories that lint writes.
- `$RUN/outputs/harness/`. The scripts that ran the cases.
- `$RUN/outputs/cases.md` and `$RUN/outputs/evidence.md`. The case list and the evidence
  log.
