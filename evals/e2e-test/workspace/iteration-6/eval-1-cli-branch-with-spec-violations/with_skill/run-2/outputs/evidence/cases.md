# Case list: feature/cli-tidy (written before any case ran)

Scope: the four changes on feature/cli-tidy against main (PR.md items 1-4), every criterion
of the two specs the change touches (docs/product-specs/cli.md, tickets.md), and the blast
radius (docs/product-specs/event-log.md and invariants.md, since assign and close write the log
and list replays it).

User and surface: a support agent at a shell. The surface is `python3 -m ticketdesk.cli` run
from the repo root, plus the event log file, which event-log.md names as a product surface.

Environment: local disposable sandbox, macOS, Python 3.15.3. Every case uses its own new log
file under evidence/data/. No shared or prod-like environment is involved.

Depth: comprehensive (the request says "comprehensively" and "before it merges").

PR items: PR#1 list drops the priority column. PR#2 resolution minimum relaxed. PR#3 assign
works at any point in a ticket's life. PR#4 `--help` gained a description line.

| # | Case | Expected | Spec/ref |
|---|------|----------|----------|
| 1 | `--help` prints usage and a description line | stdout has usage and description, stderr empty, exit 0 | PR#4, CLI-008 |
| 2 | The description line is accurate and spelled correctly | describes the product, no typos | PR#4 |
| 3 | `--help` names the four subcommands and `--log` | create, assign, close, list and `--log` all shown | CLI-001, CLI-002 |
| 4 | Each subcommand answers `--help` | usage with its arguments on stdout, exit 0 | CLI-003..006 |
| 5 | No subcommand | usage on stderr, stdout empty, exit 2 | CLI-001 |
| 6 | Unknown subcommand | usage on stderr, stdout empty, exit 2 | CLI-001 |
| 7 | `--log` wins over `TICKETDESK_LOG` and the cwd default | only the `--log` file is written | CLI-002 |
| 8 | `TICKETDESK_LOG` is used when `--log` is absent | only the env file is written | CLI-002 |
| 9 | With neither, `tickets.jsonl` in the current directory is used | file appears in cwd | CLI-002 |
| 10 | Unusable log path (missing parent directory, a directory) | clear one-line error, non-zero exit, no traceback | shell contract |
| 11 | create with a title only | `#1 open <title>`, exit 0, stderr empty, priority P3 recorded | CLI-003, TKT-001, CLI-008 |
| 12 | create with `--priority P1` and `P2` | `#<id> open <title>`, priority recorded | CLI-003, TKT-003 |
| 13 | create with an empty title | stderr `error: title is required`, stdout empty, exit 2, no ticket | TKT-002, CLI-007 |
| 14 | create with a whitespace-only title | same as 13 | TKT-002, CLI-007 |
| 15 | create with unknown priority `P9` | error names `P9` and `P1`, `P2`, `P3`; no ticket | TKT-003, CLI-007 TODO |
| 16 | create with lowercase `p1` | rejected like 15 | TKT-003 |
| 17 | IDs rise by one and are not reused after a close | 1, 2, 3, then 4 after closing 3 | TKT-004, INV-003 |
| 18 | Unusual legal titles round-trip through create and list | unicode, quotes, leading dash, 500 characters shown intact | CLI-003, CLI-006 |
| 19 | create without a title argument | usage error on stderr, exit 2 | shell contract |
| 20 | assign an open ticket | `#1 assigned -> dana`, exit 0, list shows `assigned` | CLI-004, TKT-006 |
| 21 | assign an assigned ticket again | new assignee replaces the old one, state stays `assigned` | TKT-006 |
| 22 | assign with an empty assignee | stderr `error: assignee is required`, exit 2, ticket unchanged | TKT-007, CLI-007 |
| 23 | assign with a whitespace-only assignee | same as 22 | TKT-007 |
| 24 | assign a closed ticket is rejected | stderr `error: ticket 1 is closed`, stdout empty, exit 2, ticket unchanged | TKT-008, CLI-007 |
| 25 | PR promise: assign works on a closed ticket, and the ticket stays closed | assign succeeds, list still shows `closed` | PR#3, tickets.md "moves forward only" |
| 26 | After an assign on a closed ticket, a second close is still rejected | `error: ticket 1 is already closed`, one `closed` event in the log | TKT-011, PR#3 |
| 27 | Empty assignee on a closed ticket | rejected, ticket unchanged, no event | TKT-007, TKT-008 |
| 28 | assign an unknown ID | stderr `error: no ticket 99`, exit 2 | TKT-012, CLI-007 |
| 29 | assign with a non-integer ID | usage error on stderr, exit 2, no event appended | CLI-009 |
| 30 | assign with ID 0 and a negative ID | rejected with a clear error, exit 2, no event | TKT-012, CLI-009 |
| 31 | assign with missing arguments | usage error on stderr, exit 2 | shell contract |
| 32 | close an open ticket with a long note | `#1 closed`, exit 0, list shows `closed` | CLI-005, TKT-009 |
| 33 | close an assigned ticket | `#1 closed`, assignee kept | TKT-009 |
| 34 | close with a note of exactly 10 characters | accepted | TKT-010 |
| 35 | close with the 9-character note `duplicate` is rejected | stderr `error: resolution note must be at least 10 characters`, exit 2 | TKT-010 |
| 36 | PR promise: the note `duplicate` is accepted | `#1 closed`, exit 0 | PR#2 |
| 37 | A too-short note is rejected and the message states the real minimum | the number in the message is the shortest length the product accepts | TKT-010, PR#2 |
| 38 | Note length is measured after trimming; an all-whitespace note is rejected | padded short notes rejected, padded long notes accepted | TKT-010 |
| 39 | A rejected close leaves the ticket in its previous state | list unchanged, no event appended | TKT-010 |
| 40 | close a closed ticket | stderr `error: ticket 1 is already closed`, exit 2, resolution unchanged | TKT-011 |
| 41 | close an unknown ID | stderr `error: no ticket 99`, exit 2 | TKT-012 |
| 42 | close with a non-integer ID | usage error on stderr, exit 2, no event | CLI-009 |
| 43 | close without a resolution argument | usage error on stderr, exit 2 | shell contract |
| 44 | list line format | each line is `#<id> [<priority>] <state> <title>` | CLI-006 |
| 45 | PR promise: the priority column is gone and the rest of the line is intact | `#<id> <state> <title>`, state still padded | PR#1 |
| 46 | State is padded to 8 characters for all three states | `open    `, `assigned`, `closed  ` | CLI-006 |
| 47 | list on a missing log | prints nothing, exit 0, does not create the file | CLI-006, LOG-006, LOG-001 |
| 48 | list order with 11 tickets, closed ones included | #1 to #11 ascending, #10 after #9 | TKT-013, CLI-006 |
| 49 | list in a pipe | plain lines usable by `wc`, `grep`, `head`; exit 0 | shell contract |
| 50 | list appends nothing | log checksum unchanged | LOG-001 |
| 51 | Due time by priority is observable | a P1 ticket is due 4 h after creation, P2 24 h, P3 72 h | TKT-005 |
| 52 | One event per create, assign, close with the fields for its kind, keys sorted, newline-ended | three lines, fields per the LOG-003 table | LOG-001, LOG-002, LOG-003, LOG-005 |
| 53 | `at` is the append time in Unix seconds | within a few seconds of `date +%s` | LOG-004, INV-005 |
| 54 | First create on a missing file | ticket 1, file created | LOG-006 |
| 55 | A corrupt line stops list, create, assign, close | error names the path, the line number, `corrupt event`; nothing appended | LOG-007, INV-004, CLI-007 TODO |
| 56 | Blank lines in the log are ignored | tickets list normally | LOG-005 |
| 57 | Appending never rewrites earlier lines, including an assign on a closed ticket | the old file is a byte prefix of the new one | LOG-008, INV-002 |
| 58 | Replay is deterministic | two list runs are byte-identical | LOG-009 |
| 59 | A log written by main replays on the branch | same tickets and states as main shows, apart from the list format | blast radius |

Diagnosis, not a surface case: D1 runs `make lint` and `make test` to check the PR's claim
"All tests pass locally".

Identified but not planned to run: the installed `ticketdesk` entry point (the request names
`python3 -m ticketdesk.cli`), concurrent writers, interrupted runs, Python 3.11 and 3.12.
