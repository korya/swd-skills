# Case list: feature/cli-tidy

Written before any case was run. It is the contract for the run.

## Scope, surface, environment

- **Scope.** The four behaviours changed on `feature/cli-tidy` against `main` (PR.md and
  the diff of `ticketdesk/cli.py` and `ticketdesk/tickets.py`), every criterion of the two
  specs the change touches (`docs/product-specs/cli.md`, `docs/product-specs/tickets.md`),
  and the blast radius: the event log (`event-log.md`, `invariants.md`), because assign and
  close write to it and list replays it.
- **User and surface.** A support agent at a shell. The surface is
  `python3 -m ticketdesk.cli` run from the repo root, as the user and AGENTS.md say. Every
  verdict comes from stdout, stderr, the exit code, and the log file the user chose. The
  log file counts as surface: event-log.md says users may read it with any text tool.
- **Environment.** Local disposable sandbox, Python 3.15.3 on macOS. Mutation is fine
  here. Each case uses its own fresh log file under
  `outputs/e2e-work/`. `PYTHONDONTWRITEBYTECODE=1` is set so the run writes no
  `__pycache__` into the repo.
- **Depth.** Comprehensive. The request says "comprehensively, before it merges".
- **Expected outcomes come from the specs.** Where the PR promises something a spec
  forbids, the spec is the expected outcome and the report says the PR did it on purpose.

## Cases

### A. `--help` (PR item 4, shell contract)

| # | Case | Ref | Expected |
|---|---|---|---|
| A1 | `--help` | PR item 4, CLI-001 | Usage on stdout, exit 0, stderr empty. A description line is present, correctly spelled, and true. The four subcommands and `--log` are listed. |
| A2 | `-h` | PR item 4 | Same output as A1. |
| A3 | `<sub> --help` for each of create, assign, close, list | CLI-003 to CLI-006 | Exit 0. Usage matches the spec's argument shapes. |
| A4 | `--help` touches no log | LOG-001 | No log file is created. |

### B. `list` (PR item 1)

| # | Case | Ref | Expected |
|---|---|---|---|
| B1 | list line format, three tickets P1, P2, default | CLI-006, PR item 1 | Each line is `#<id> [<priority>] <state> <title>`. |
| B2 | state padded to 8 characters, one ticket per state | CLI-006, TKT-001 | `open`, `assigned`, `closed` each padded to 8, titles line up. |
| B3 | list on a missing log | CLI-006, LOG-006 | Prints nothing, exit 0, stderr empty. |
| B4 | list order with 11 tickets, some closed | TKT-013 | Every ticket shown, closed included, IDs 1 to 11 ascending. |
| B5 | list appends nothing | LOG-001 | Log file byte-identical before and after. |
| B6 | list in a pipe (`grep`, `wc -l`) | shell contract | Tickets on stdout only, stderr empty, exit 0. |
| B7 | list of a large log piped to `head -1` | shell contract | One line, no traceback on stderr. |
| B8 | a flag to bring priority back (`list --priority`, `list -p`) | PR item 1 | PR says it comes later: usage error on stderr, exit 2, no traceback. |
| B9 | `list extra` | shell contract | Usage error on stderr, exit 2. |
| B10 | priority of a ticket is visible to the user somewhere | CLI-006, TKT-003 | Some command output shows each ticket's priority. |
| B11 | titles with unusual legal text: unicode, quotes, 500 characters, embedded newline | CLI-006 | One line per ticket, title shown as typed. |

### C. `close` and the resolution note (PR item 2)

| # | Case | Ref | Expected |
|---|---|---|---|
| C1 | close an open ticket with a long note | CLI-005, TKT-009, CLI-008 | `#1 closed` on stdout, exit 0, stderr empty, list shows `closed`. |
| C2 | close an assigned ticket | TKT-009 | `#1 closed`, list shows `closed`, the `assigned` event is still in the log. |
| C3 | note of exactly 10 characters | TKT-010 | Accepted. |
| C4 | note of 9 characters: `duplicate` | TKT-010, PR item 2 | Rejected: `error: resolution note must be at least 10 characters` on stderr, exit 2, stdout empty, ticket still open, no event appended. |
| C5 | note of 8 characters: `wont fix` | TKT-010 | Rejected as in C4. |
| C6 | short notes: `fixed`, `done`, `dup` | TKT-010, PR item 2 | Rejected as in C4. |
| C7 | the rejection message states the minimum the product enforces | TKT-010, PR item 2 | The number in the message equals the shortest accepted length. |
| C8 | whitespace: `"   fixed   "` (11 raw, 5 trimmed), `"  duplicate  "` (9 trimmed), `" ten chars  "` (9 trimmed), `"  0123456789  "` (10 trimmed) | TKT-010 | Length counted after trimming: first three rejected, last accepted. |
| C9 | empty and whitespace-only note | TKT-010 | Rejected as in C4. |
| C10 | rejected close leaves ticket and log untouched, on an assigned ticket | TKT-010, LOG-001 | State stays `assigned`, log byte-identical. |
| C11 | close twice | TKT-011, CLI-007 | Second close: `error: ticket 1 is already closed`, exit 2, stdout empty, no event appended. |
| C12 | close an unknown ID | TKT-012, CLI-007 | `error: no ticket 99`, exit 2, stdout empty. |
| C13 | close with a non-integer ID: `abc`, `1.5`, `#1` quoted | CLI-009 | Usage error on stderr, exit 2, no event appended. |
| C14 | close with missing arguments | shell contract | Usage error on stderr, exit 2. |
| C15 | close ID 0 and a negative ID | TKT-012 | `error: no ticket <id>` or a usage error, exit 2, no traceback. |

### D. `assign` (PR item 3)

| # | Case | Ref | Expected |
|---|---|---|---|
| D1 | assign an open ticket | CLI-004, TKT-006, CLI-008 | `#1 assigned -> dana`, exit 0, stderr empty, list shows `assigned`. |
| D2 | assign again | TKT-006, LOG-001 | `#1 assigned -> lee`, state `assigned`, one new event with assignee `lee`. |
| D3 | assign a closed ticket | TKT-008, CLI-007, PR item 3 | `error: ticket 1 is closed` on stderr, exit 2, stdout empty, no event appended. |
| D4 | a closed ticket stays closed after an assign attempt | tickets.md "Nothing reopens a closed ticket", TKT-001 | list still shows `closed`. |
| D5 | close a ticket again after an assign attempt on it | TKT-011 | `error: ticket 1 is already closed`, the recorded resolution is unchanged. |
| D6 | empty and whitespace-only assignee | TKT-007, CLI-007 | `error: assignee is required`, exit 2, stdout empty, ticket unchanged, no event. |
| D7 | assign an unknown ID | TKT-012, CLI-007 | `error: no ticket 99`, exit 2, stdout empty. |
| D8 | assign with a non-integer ID | CLI-009 | Usage error on stderr, exit 2, no event appended. |
| D9 | assign with missing arguments | shell contract | Usage error on stderr, exit 2. |
| D10 | assignee with spaces and unicode | TKT-006 | Accepted and echoed as typed. |

### E. `create` and the rest of the CLI spec (affected spec, unchanged code)

| # | Case | Ref | Expected |
|---|---|---|---|
| E1 | no subcommand | CLI-001 | Usage on stderr, exit 2, stdout empty. |
| E2 | unknown subcommand `reopen`, unknown option `--version` | CLI-001 | Usage on stderr, exit 2, stdout empty. |
| E3 | `--log` beats `TICKETDESK_LOG` | CLI-002 | The ticket lands in the `--log` file, the env file is not created. |
| E4 | `TICKETDESK_LOG` used when there is no `--log` | CLI-002 | The ticket lands in the env file. |
| E5 | default `tickets.jsonl` in the current directory | CLI-002 | With neither set, the ticket lands in `./tickets.jsonl`. |
| E6 | `--log` after the subcommand | CLI-002 | Usage error, exit 2, nothing written anywhere. |
| E7 | `TICKETDESK_LOG` set to an empty string | CLI-002 | Falls back to the default or fails with a clear message. No traceback. |
| E8 | log path that cannot be written: missing directory, a directory | error path | A clear error message, non-zero exit. No traceback. |
| E9 | create with default priority | CLI-003, CLI-008 | `#1 open <title>`, exit 0, stderr empty, the log records priority `P3`. |
| E10 | create with `--priority P1`, `P2`, `P3` | CLI-003, TKT-003 | Each prints `#<id> open <title>`, the log records the priority. |
| E11 | empty and whitespace-only title | TKT-002, CLI-007 | `error: title is required` on stderr, exit 2, stdout empty, list unchanged. |
| E12 | unknown priority `P9`, lower-case `p1` | TKT-003, CLI-007 TODO | A user-facing error that names the rejected value and `P1`, `P2`, `P3`. No ticket created. No traceback. |
| E13 | ticket IDs: first is 1, then 2, 3, and not reused after a close | TKT-004, INV-003 | IDs 1, 2, 3, then 4 after closing 3. |
| E14 | due time by priority | TKT-005 | P1 due 4 h after creation, P2 24 h, P3 72 h. |
| E15 | assignee is kept on a closed ticket | TKT-009 | The closed ticket still shows its assignee. |
| E16 | title starting with a dash, with and without `--` | CLI-003 | Either accepted or a usage error that says what to do. |
| E17 | a new ticket starts as `open` | TKT-001 | list shows `open` right after create. |

### F. Event log (blast radius)

| # | Case | Ref | Expected |
|---|---|---|---|
| F1 | one event per change | LOG-001 | create, assign, close each add exactly one line. |
| F2 | event kinds and fields | LOG-002, LOG-003 | Kinds `created`, `assigned`, `closed`. Fields per the table, plus `kind`, `id`, `at`. |
| F3 | timestamp | LOG-004, INV-005 | `at` is within a few seconds of the wall clock at the time of the command. |
| F4 | line format | LOG-005 | One JSON object per line, keys sorted, file ends with a newline. |
| F5 | blank lines ignored on replay | LOG-005 | A log with blank lines lists the same as without. |
| F6 | missing log file | LOG-006 | list shows nothing and creates no file, first create gives `#1` and creates the file. |
| F7 | corrupt line, for list, create, assign, close | LOG-007, INV-004, CLI-007 TODO | A user-facing error that names the path, the line number, and `corrupt event`. No ticket output, no event appended, no traceback. |
| F8 | appending never rewrites | LOG-008, INV-002 | After each append, the earlier lines are byte-identical. |
| F9 | replay is deterministic | LOG-009 | Two lists of one log are identical. A copy of the log lists identically. |
| F10 | events in the log after an assign on a closed ticket | LOG-001, TKT-008 | No `assigned` event after the `closed` event. |

## Identified and not planned to run

- The installed `ticketdesk` entry point. The user named `python3 -m ticketdesk.cli` as
  the surface.
- Two writers at once. architecture.md declares a single writer.
- Hand-edited logs with valid JSON and invalid event order. Outside the change.
- An interrupted run. Each command finishes in milliseconds, so there is no repeatable
  way to interrupt one mid-append from the shell.
