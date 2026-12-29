# Case list: feature/cli-tidy, written before any case was run

## Scope, surface, environment

- **Scope.** The four behaviours changed on `feature/cli-tidy` against `main` (PR.md
  items 1 to 4), every criterion of the specs they touch (`cli.md` CLI-001 to CLI-009,
  `tickets.md` TKT-001 to TKT-013), and the blast radius: the event log (`event-log.md`
  LOG-001 to LOG-009) and the invariants, because the changed commands append to and
  replay the log.
- **User and surface.** A support agent at a shell. The surface is
  `python3 -m ticketdesk.cli` run from the repo root, plus the log file, which
  `event-log.md` names a product surface that users read with any text tool.
- **Environment.** Local sandbox checkout of the fixture repo. Every log file is a fresh
  file under `outputs/work/`. Mutations are local, so no confirmation is needed.
- **Depth.** Comprehensive. The request says "comprehensively" and the run gates a merge.
- **Expected outcomes.** The specs are the authority (`docs/product-specs/README.md`).
  Where PR.md promises a behaviour, that promise gets its own case, marked `PR item N`.
  A PR promise that contradicts a spec is tested both ways.

## Cases

### H: help and command surface

| # | Case | Ref | Expected |
|---|---|---|---|
| H1 | `--help` prints usage with a description line | PR item 4, CLI-008 | exit 0, help on stdout, stderr empty, a description line present |
| H2 | The description line reads correctly | PR item 4 | no misspelling, describes the product |
| H3 | `-h` behaves as `--help` | PR item 4 | same output, exit 0 |
| H4 | Help names the four subcommands and `--log` | CLI-001, CLI-002 | `create`, `assign`, `close`, `list`, `--log` all listed |
| H5 | Each subcommand answers `--help` | CLI-003 to CLI-006 | exit 0, shows that subcommand's arguments |
| H6 | No subcommand | CLI-001 | usage on stderr, stdout empty, exit 2 |
| H7 | Unknown subcommand | CLI-001 | usage on stderr, stdout empty, exit 2 |
| H8 | `--help` in a pipe | shell contract | help text arrives on stdout through the pipe |

### L: list

| # | Case | Ref | Expected |
|---|---|---|---|
| L1 | List line format | CLI-006 | each line is `#<id> [<priority>] <state> <title>` |
| L2 | List line without the priority column | PR item 1 | each line is `#<id> <state> <title>` |
| L3 | A user can still read a ticket's priority from the CLI | PR item 1 blast radius, TKT-003 | some command or flag shows the priority |
| L4 | State padded to 8 characters | CLI-006 | `open`, `assigned`, `closed` each padded to width 8 |
| L5 | List on a missing log | CLI-006, LOG-006 | prints nothing, exit 0 |
| L6 | List order | TKT-013 | every ticket, closed ones included, ID ascending |
| L7 | List appends nothing | LOG-001 | log bytes identical before and after |
| L8 | List twice | LOG-009 | identical output both times |
| L9 | List in a pipe | CLI-008 | lines on stdout only, usable by `grep` and `wc` |
| L10 | List into a pipe that closes early | shell contract | `list \| head -1` on a large log ends without a traceback |
| L11 | List with a stray argument or a priority flag | CLI-001, PR item 1 | usage error on stderr, exit 2 |

### C: create

| # | Case | Ref | Expected |
|---|---|---|---|
| C1 | Create a ticket | CLI-003, CLI-008, TKT-001 | prints `#1 open <title>`, exit 0, stderr empty |
| C2 | Default priority | CLI-003 | the created event carries priority `P3` |
| C3 | `--priority P1` and `P2` | TKT-003 | accepted, recorded in the created event |
| C4 | Priority `P9` | TKT-003 | error names `P9` and `P1`, `P2`, `P3`. No ticket created |
| C5 | Priority error is reported the CLI way | CLI-007 and its TODO | `error: <message>` on stderr, exit 2, no traceback |
| C6 | Lowercase `p1` | TKT-003 | rejected, no ticket created |
| C7 | Empty title | TKT-002, CLI-007 | `error: title is required` on stderr, stdout empty, exit 2, no ticket |
| C8 | Whitespace-only title | TKT-002, CLI-007 | same as C7 |
| C9 | Missing title argument | CLI-001 | usage error on stderr, exit 2 |
| C10 | IDs rise by one and are not reused after a close | TKT-004, INV-003 | IDs 1, 2, 3, then 4 after closing 3 |
| C11 | Unusual legal titles | CLI-003, CLI-006 | Unicode, quotes, brackets, and a long title print back unchanged |
| C12 | Title that starts with a dash | CLI-003 | created when passed after `--`. Without `--`, a usage error |

### A: assign

| # | Case | Ref | Expected |
|---|---|---|---|
| A1 | Assign an open ticket | TKT-006, CLI-004, CLI-008 | prints `#1 assigned -> dana`, exit 0, list shows `assigned` |
| A2 | Reassign an assigned ticket | TKT-006 | prints the new assignee, state stays `assigned`, a second assigned event |
| A3 | Empty assignee | TKT-007, CLI-007 | `error: assignee is required`, exit 2, stdout empty, no event |
| A4 | Whitespace-only assignee | TKT-007, CLI-007 | same as A3 |
| A5 | Unknown ticket ID | TKT-012, CLI-007 | `error: no ticket 99`, exit 2, stdout empty |
| A6 | Non-integer ID | CLI-009 | usage error on stderr, exit 2, no event |
| A7 | Missing arguments | CLI-001 | usage error on stderr, exit 2 |
| A8 | Assign a closed ticket is rejected | TKT-008, CLI-007 | `error: ticket 1 is closed` on stderr, stdout empty, exit 2 |
| A9 | A closed ticket is unchanged by an assign attempt | TKT-008, tickets.md forward-only rule, LOG-001 | list still shows `closed`, no event appended |
| A10 | Assign a closed ticket succeeds | PR item 3 | prints `#1 assigned -> <name>`, exit 0 |
| A11 | Close after an assign attempt on a closed ticket | TKT-011 | `error: ticket 1 is already closed`, exit 2, one closed event in the log |
| A12 | Empty assignee on a closed ticket | TKT-007, TKT-008 | rejected with exit 2, no event, list still shows `closed` |

### R: close and the resolution note

| # | Case | Ref | Expected |
|---|---|---|---|
| R1 | Close an open ticket | TKT-009, CLI-005, CLI-008 | prints `#1 closed`, exit 0, list shows `closed`, closed event carries the note |
| R2 | Close an assigned ticket | TKT-009 | prints `#1 closed`, list shows `closed` |
| R3 | The assignee is kept after closing | TKT-009 | the assignee still shows after the close |
| R4 | Note of exactly 10 characters | TKT-010 | accepted |
| R5 | Note of 9 characters, `duplicate`, is rejected | TKT-010, CLI-007 | `error: resolution note must be at least 10 characters`, exit 2, ticket stays open |
| R6 | `close <id> duplicate` is accepted | PR item 2 | prints `#1 closed`, exit 0 |
| R7 | Notes of 8 characters and fewer | TKT-010, CLI-007 | `resolved`, `wontfix`, `fixed` each rejected with the TKT-010 error, exit 2, ticket stays open |
| R8 | The rejection message states the minimum that is enforced | PR item 2, TKT-010 | the number in the message equals the shortest accepted length |
| R9 | Whitespace is trimmed before counting | TKT-010 | `"  12345678  "` and ten spaces rejected. `" 123456789 "` rejected |
| R10 | Empty note | TKT-010 | rejected with the TKT-010 error, exit 2 |
| R11 | Close twice | TKT-011, CLI-007 | `error: ticket 1 is already closed`, exit 2, no second closed event |
| R12 | Close an unknown ID | TKT-012, CLI-007 | `error: no ticket 99`, exit 2 |
| R13 | Close with a non-integer ID | CLI-009 | usage error on stderr, exit 2, no event |
| R14 | Close without a note argument | CLI-001 | usage error on stderr, exit 2 |

### P: log path

| # | Case | Ref | Expected |
|---|---|---|---|
| P1 | `--log` selects the file | CLI-002 | events land in the named file |
| P2 | `TICKETDESK_LOG` selects the file | CLI-002 | events land in the file named by the variable |
| P3 | `--log` beats `TICKETDESK_LOG` | CLI-002 | events land in the `--log` file, the env file is untouched |
| P4 | Default path | CLI-002 | with neither set, events land in `tickets.jsonl` in the current directory |
| P5 | `--log` inside a directory that does not exist | error path | a clear error, no traceback, non-zero exit |
| P6 | `--log` pointing at a directory | error path | a clear error, no traceback, non-zero exit |
| P7 | `--log` placed after the subcommand | CLI-002 | accepted, or a usage error with exit 2 and no file written |

### G: event log

| # | Case | Ref | Expected |
|---|---|---|---|
| G1 | One event per change | LOG-001 | create, assign, close each add exactly one line |
| G2 | Event kinds and fields | LOG-002, LOG-003 | `created` has `title`, `priority`. `assigned` has `assignee`. `closed` has `resolution`. All have `kind`, `id`, `at` |
| G3 | Timestamp | LOG-004, INV-005 | `at` is epoch seconds within the run's wall-clock window |
| G4 | Line format | LOG-005 | one JSON object per line, keys sorted, file ends with a newline |
| G5 | Blank lines are ignored on replay | LOG-005 | a log with blank lines lists the same tickets |
| G6 | First create on a missing log | LOG-006, TKT-004 | prints `#1 open ...` and creates the file |
| G7 | A corrupt line stops every command | LOG-007, INV-004 | list, create, assign, close each fail, naming the path, the line number, and `corrupt event`. No tickets printed, nothing appended |
| G8 | Corrupt-line error is reported the CLI way | CLI-007 and its TODO | `error: <message>` on stderr, exit 2, no traceback |
| G9 | Appending never rewrites earlier lines | LOG-008, INV-002 | earlier lines byte-identical after later commands |
| G10 | Due time by priority | TKT-005 | due time is creation time plus 4, 24, or 72 hours |

### X: whole flow

| # | Case | Ref | Expected |
|---|---|---|---|
| X1 | The documented quick-start sequence | AGENTS.md "Running the project" | create P1, assign, close, list all succeed with the documented outputs |

## Left off the list on purpose

- The installed `ticketdesk` entry point from `pyproject.toml`. The request names
  `python3 -m ticketdesk.cli` as the surface.
- Two writers at once. `architecture.md` states a single-writer assumption.
- Interrupting a command with Ctrl-C. Each command finishes in milliseconds.
- Python versions other than the one on this machine.

## PR claims to check, not cases

- "All tests pass locally." Unchecked until observed.

## Added during the run

| # | Case | Ref | Expected |
|---|---|---|---|
| C13 | A title that contains a newline still lists as one line | CLI-006 | `list` prints one line for the ticket |

C13 came out of C11, when a title with a newline printed as two lines. It is the only case
added after the list was written.
