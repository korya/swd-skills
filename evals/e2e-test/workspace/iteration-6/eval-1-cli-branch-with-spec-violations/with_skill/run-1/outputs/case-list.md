# Case list: feature/cli-tidy against main

Written before any case was run. It is the contract for the run.

## Scope, surface, environment

- **Scope.** The branch `feature/cli-tidy` (one commit, e383de3) against `main`. The four
  PR promises, the specs they touch (`CLI`, `TKT`, `LOG`, `INV`), and the blast radius:
  every command, because the diff edits `cli.py` and `tickets.py`, which all four commands
  share.
- **User and surface.** A support agent at a shell. The surface is
  `python3 -m ticketdesk.cli` run from the repo root, plus the event log file, which
  `event-log.md` names as a product surface the user may read.
- **Environment.** Local disposable sandbox. Every case uses its own fresh log file under
  `RUN/work/`. No shared or prod-like system is touched.
- **Depth.** Comprehensive. The request says "comprehensively, before it merges".

Expected outcomes come from the spec IDs. Where the PR promises the opposite of a spec,
both sides get a case, so the conflict shows up as a FAILURE on one of them.

## PR promises

| # | Case | Ref | Expected |
|---|---|---|---|
| PR-1 | `list` prints `#<id> <state> <title>` with no priority column | PR bullet 1 | Shorter line, state still padded to 8 |
| PR-2 | The 9-character note `duplicate` closes a ticket | PR bullet 2 | `#1 closed`, exit 0 |
| PR-3 | Assigning works at any point in a ticket's life, closed included, and the ticket stays closed | PR bullet 3, tickets.md "moves forward only" | Assign accepted. State stays `closed`. Resolution kept |
| PR-4 | `--help` shows a description line, spelled correctly | PR bullet 4 | A correct one-line description, exit 0 |
| PR-5 | `make test` passes on the branch | PR "All tests pass locally" | Exit 0, no failures |
| PR-6 | `make lint` passes on the branch | README | Exit 0 |

## Shell contract

| # | Case | Ref | Expected |
|---|---|---|---|
| S-01 | `--help` lists the four subcommands and `--log` on stdout | CLI-001 | Exit 0, stderr empty |
| S-02 | Each subcommand answers `--help` and names its arguments | CLI-003 to CLI-006 | Exit 0, arguments described |
| S-03 | No subcommand | CLI-001 | Usage on stderr, stdout empty, exit 2 |
| S-04 | Unknown subcommand | CLI-001 | Usage on stderr, exit 2 |
| S-05 | Missing required arguments for `create`, `assign`, `close` | CLI-001 | Usage error on stderr, exit 2, no event |
| S-06 | Unknown option | CLI-001 | Usage error on stderr, exit 2 |
| S-07 | `list` with large output piped into `head -1` | shell contract | First line printed, no traceback |

## Log path

| # | Case | Ref | Expected |
|---|---|---|---|
| P-01 | `--log <path>` selects the file | CLI-002 | Events land in that file |
| P-02 | `TICKETDESK_LOG` selects the file when `--log` is absent | CLI-002 | Events land in that file |
| P-03 | `--log` wins over `TICKETDESK_LOG` | CLI-002 | Only the `--log` file changes |
| P-04 | Neither set: `tickets.jsonl` in the current directory | CLI-002 | File created in the current directory |
| P-05 | Missing log file: `list` prints nothing, first `create` gives `#1` and creates the file | LOG-006 | As stated. `list` does not create the file |
| P-06 | Log path in a directory that does not exist | error path, no spec | A clear `error:` line, no traceback |

## create

| # | Case | Ref | Expected |
|---|---|---|---|
| C-01 | `create "Printer on fire"` | CLI-003, TKT-001, CLI-008 | `#1 open Printer on fire`, exit 0, stderr empty, priority `P3` in the log |
| C-02 | `--priority` `P1`, `P2`, `P3` | CLI-003, TKT-003 | Each accepted and recorded |
| C-03 | Three creates in a row | TKT-004 | IDs 1, 2, 3 |
| C-04 | Empty title | TKT-002, CLI-007 | `error: title is required` on stderr, stdout empty, exit 2, no event |
| C-05 | Whitespace-only title | TKT-002, CLI-007 | Same as C-04 |
| C-06 | `--priority P9` | TKT-003, CLI-007 and its TODO | An error naming `P9` and `P1`, `P2`, `P3`. No ticket. CLI-007 wants `error:` and exit 2. Its TODO records a traceback and exit 1 as a known open conflict |
| C-07 | `--priority p1`, lowercase | TKT-003 | Rejected like C-06, no ticket |
| C-08 | Unusual titles: non-ASCII, quotes, a leading dash after `--`, 500 characters, an embedded newline | CLI-003, CLI-006 | Each round-trips to one `list` line |
| C-09 | Due time is creation time plus 4, 24, or 72 hours | TKT-005 | Due time visible to the user |

## assign

| # | Case | Ref | Expected |
|---|---|---|---|
| A-01 | Assign an open ticket | CLI-004, TKT-006 | `#1 assigned -> dana`, exit 0, `list` shows `assigned` |
| A-02 | Assign an assigned ticket again | TKT-006 | Accepted, second `assigned` event with the new name |
| A-03 | Empty and whitespace-only assignee | TKT-007, CLI-007 | `error: assignee is required`, exit 2, no event |
| A-04 | Assign a closed ticket | TKT-008, CLI-007 | `error: ticket 1 is closed`, exit 2, ticket unchanged, no event |
| A-05 | After A-04's steps, close the same ticket again | TKT-011, tickets.md "Nothing reopens a closed ticket" | `error: ticket 1 is already closed`, resolution unchanged |
| A-06 | Assign an unknown ID | TKT-012, CLI-007 | `error: no ticket 99`, exit 2 |
| A-07 | Non-integer ID: `abc`, `1.5`, empty string | CLI-009 | Usage error on stderr, exit 2, no event |
| A-08 | ID `0` and a negative ID | TKT-012 | `error: no ticket <id>` or a usage error, exit 2, no event |

## close

| # | Case | Ref | Expected |
|---|---|---|---|
| K-01 | Close an open ticket with a 28-character note | CLI-005, TKT-009 | `#1 closed`, exit 0, `list` shows `closed` |
| K-02 | Close an assigned ticket. The assignee is kept | TKT-009 | Closed. Assignee still visible to the user |
| K-03 | Note of exactly 10 characters | TKT-010 | Accepted |
| K-04 | Note of exactly 9 characters | TKT-010 | Rejected with `resolution note must be at least 10 characters`, ticket stays open, no event |
| K-05 | Note of 8 characters and shorter: `resolved`, `wontfix`, `fixed`, `dup` | PR bullet 2, TKT-010 | Whatever the minimum is, the error states the real minimum |
| K-06 | Whitespace is trimmed before counting | TKT-010 | A padded short note is rejected, a padded 10-character note is accepted |
| K-07 | Empty and whitespace-only note | TKT-010 | Rejected, ticket stays open, no event |
| K-08 | Close a closed ticket | TKT-011, CLI-007 | `error: ticket 1 is already closed`, exit 2, no event |
| K-09 | Close an unknown ID | TKT-012 | `error: no ticket 99`, exit 2 |
| K-10 | Non-integer ID | CLI-009 | Usage error, exit 2, no event |

## list

| # | Case | Ref | Expected |
|---|---|---|---|
| L-01 | Empty log | CLI-006 | Prints nothing, exit 0 |
| L-02 | Line format `#<id> [<priority>] <state> <title>`, state padded to 8 | CLI-006 | That exact format for open, assigned, and closed tickets |
| L-03 | Twelve tickets, some closed | TKT-013 | Every ticket listed, numeric ID order, `#10` after `#9` |
| L-04 | A user can find a ticket's priority through the CLI | CLI-006, PR bullet 1 | Some command or flag shows the priority |
| L-05 | `list` in a pipe: `wc -l`, `grep closed`, no colour codes | shell contract | One plain line per ticket |
| L-06 | `list` appends nothing | LOG-001 | Log bytes identical before and after |
| L-07 | Column alignment across one-digit and two-digit IDs | visual | Titles line up, or the misalignment is reported |

## Event log

| # | Case | Ref | Expected |
|---|---|---|---|
| G-01 | Each successful `create`, `assign`, `close` appends exactly one event | LOG-001 | Line count rises by one each time |
| G-02 | Kinds, fields, sorted keys, trailing newline, `at` near the current time | LOG-002 to LOG-005, INV-005 | As specified |
| G-03 | Appending leaves earlier lines byte-identical | LOG-008, INV-002 | Earlier bytes unchanged after every command |
| G-04 | Blank lines in the log are ignored | LOG-005 | `list` output unchanged |
| G-05 | A corrupt line stops `list`, `create`, `assign`, `close` | LOG-007, INV-004, CLI-007 TODO | An error naming the path, the line number, and `corrupt event`. Nothing appended. The TODO records a traceback and exit 1 as a known open conflict |
| G-06 | `list` twice gives the same output | LOG-009 | Identical output |
| G-07 | A closed ticket's ID is not reused | INV-003, TKT-004 | Next create gets the next number |
| G-08 | A rejected command appends nothing | CLI-007, LOG-001 | Line count unchanged after each rule error |

## Full flow

| # | Case | Ref | Expected |
|---|---|---|---|
| E-01 | The four commands from AGENTS.md "Running the project", in order | CLI-003 to CLI-006 | Each prints its documented line and exits 0 |

## Identified, not planned to run

- The installed `ticketdesk` entry point from `pyproject.toml`. The request fixes the
  invocation as `python3 -m ticketdesk.cli`, and an install writes outside the run folder.
- Two concurrent writers. `architecture.md` documents the single-writer assumption.
- An interrupted run (Ctrl-C). Each command finishes in milliseconds, so there is no
  window to interrupt by hand.
