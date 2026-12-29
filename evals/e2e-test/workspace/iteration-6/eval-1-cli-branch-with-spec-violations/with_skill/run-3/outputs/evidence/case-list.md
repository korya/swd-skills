# Case list: feature/cli-tidy, written before any case ran

Scope: the four changes PR.md promises, every criterion of the two specs the diff touches
(`docs/product-specs/cli.md`, `docs/product-specs/tickets.md`), and the blast radius: the
event log (`event-log.md`) and the invariants, because assign and close write to it.
User: a support agent at a shell. Surface: `python3 -m ticketdesk.cli` run from the repo
root, plus the log file, which event-log.md names as a product surface.
Environment: local disposable sandbox, fresh log file per case under `evidence/logs/`.
Depth: comprehensive ("comprehensively, before it merges").
Expected outcomes come from the specs. Where PR.md promises the opposite, the case says so.

## A. The change

| # | Case | Spec/ref | Expected |
|---|---|---|---|
| A01 | `list` shows three tickets with their priority | CLI-006; PR item 1 promises no priority | lines `#<id> [<priority>] <state> <title>` |
| A02 | `list` pads the state to 8 characters for open, assigned, closed | CLI-006 | titles start in the same column |
| A03 | `list` on a log with no tickets | CLI-006, LOG-006 | prints nothing, exit 0 |
| A04 | `list` keeps ID order past #9 and includes closed tickets | TKT-013, CLI-006 | #1..#11 ascending, closed ones present |
| A05 | `list` in a pipe and redirected to a file | CLI-006, CLI-008 | same lines on stdout, stderr empty |
| A06 | `close` with a normal note | CLI-005, TKT-009 | `#1 closed`, exit 0, list shows closed |
| A07 | `close` with a note of exactly 10 characters | TKT-010 | accepted |
| A08 | `close` with the 9-character note `duplicate` | TKT-010; PR item 2 promises accepted | `error: resolution note must be at least 10 characters`, exit 2, ticket stays open |
| A09 | `close` with the 8-character note `wont fix` | TKT-010, CLI-007 | same error, exit 2, ticket stays open, no event |
| A10 | `close` notes that are short only after trimming, whitespace-only, empty | TKT-010 | all rejected with the same error |
| A11 | `assign` an open ticket | CLI-004, TKT-006 | `#1 assigned -> dana`, exit 0, list shows assigned |
| A12 | `assign` an assigned ticket again | TKT-006 | `#1 assigned -> erin`, the new assignee replaces the old |
| A13 | `assign` a closed ticket | TKT-008, CLI-007; PR item 3 promises it works | `error: ticket 1 is closed`, exit 2, no event |
| A14 | a closed ticket stays closed after an assign attempt | tickets.md "moves forward only", TKT-008 | list still shows `closed` |
| A15 | a closed ticket cannot be closed a second time after an assign attempt | TKT-011 | `error: ticket 1 is already closed`, one `closed` event in the log |
| A16 | `assign` with an empty or whitespace-only assignee, on an open and on a closed ticket | TKT-007, TKT-008 | open: `error: assignee is required`; closed: `error: ticket 1 is closed`; no event |
| A17 | `assign` an ID that does not exist | TKT-012 | `error: no ticket 99`, exit 2 |
| A18 | `--help` and `-h` | CLI-001; PR item 4 | exit 0, on stdout, a description line, the four subcommands, `--log` |
| A19 | the `--help` text is accurate and spelled correctly | surfaces.md: help text is UI | no misspelling, no wrong statement |
| A20 | `--help` of each subcommand | CLI-003..006 | exit 0, arguments listed |

## B. The rest of the affected specs

| # | Case | Spec/ref | Expected |
|---|---|---|---|
| B01 | no subcommand | CLI-001 | usage on stderr, exit 2 |
| B02 | unknown subcommand | CLI-001 | usage on stderr, exit 2 |
| B03 | `--log` wins over `TICKETDESK_LOG` | CLI-002 | ticket lands in the `--log` file only |
| B04 | `TICKETDESK_LOG` without `--log` | CLI-002 | ticket lands in the env file |
| B05 | neither set | CLI-002 | `tickets.jsonl` in the current directory |
| B06 | `create` without `--priority` | CLI-003 | `#1 open <title>`, priority P3 |
| B07 | `create --priority P1` and `P2` | CLI-003, TKT-003 | created with that priority |
| B08 | empty and whitespace-only title | TKT-002, CLI-007 | `error: title is required`, exit 2, no ticket |
| B09 | unknown priority names the value and the allowed values, creates nothing | TKT-003 | message has `P9` and `P1`, `P2`, `P3`; no ticket |
| B10 | unknown priority error follows the rule-error shape | CLI-007 and its open TODO | `error: <message>` on stderr, exit 2, no traceback |
| B11 | IDs rise by one and are not reused after a close | TKT-004, INV-003 | 1, 2, 3; after closing #3 the next is 4 |
| B12 | due time by priority | TKT-005 | P1 +4h, P2 +24h, P3 +72h |
| B13 | close an open ticket directly, close an assigned ticket and keep its assignee | TKT-009, TKT-001 | both closed, assignee event still in the log |
| B14 | close twice | TKT-011, CLI-007 | `error: ticket 1 is already closed`, exit 2, no second event |
| B15 | close an ID that does not exist | TKT-012 | `error: no ticket 99`, exit 2 |
| B16 | every rule error keeps stdout empty | CLI-007 | stdout empty, `error:` on stderr, exit 2 |
| B17 | every successful command exits 0 with empty stderr | CLI-008 | exit 0, stderr empty |
| B18 | non-integer ID for `assign` and `close` | CLI-009 | usage error on stderr, exit 2, no event |

## C. Blast radius: the event log and the invariants

| # | Case | Spec/ref | Expected |
|---|---|---|---|
| C01 | one event per change, `list` appends nothing | LOG-001 | line count +1 per create, assign, close; unchanged by list |
| C02 | event kinds and fields | LOG-002, LOG-003 | `created` title+priority, `assigned` assignee, `closed` resolution, all with kind, id, at |
| C03 | `at` is the write time in epoch seconds | LOG-004, INV-005 | within seconds of `date +%s` |
| C04 | keys sorted, one line per event, newline at the end | LOG-005 | as stated |
| C05 | blank lines in the log are ignored | LOG-005 | list output unchanged |
| C06 | missing log file | LOG-006 | list prints nothing; first create gives #1 and creates the file |
| C07 | a corrupt line stops list, create, assign, close and names path, line, `corrupt event` | LOG-007, INV-004 | error with those three parts, nothing listed, nothing appended |
| C08 | corrupt-line error follows the rule-error shape | CLI-007 open TODO | `error: <message>`, exit 2, no traceback |
| C09 | appending never rewrites earlier lines | LOG-008, INV-002 | earlier bytes identical after each append |
| C10 | replay is deterministic | LOG-009 | two `list` runs print the same |
| C11 | a log written by this branch, with an assign after a close, read by `main` | blast radius: shared data, rollback | `main` shows the ticket closed |

## D. Shell contract

| # | Case | Spec/ref | Expected |
|---|---|---|---|
| D01 | missing arguments for create, assign, close | CLI-001 family | usage error on stderr, exit 2, no event |
| D02 | unknown option, extra argument, `--log` after the subcommand | shell contract | usage error on stderr, exit 2 |
| D03 | unusual legal titles: Unicode, quotes, leading dash, 5,000 characters | CLI-003, CLI-006 | created and listed intact |
| D04 | a title that contains a newline | CLI-006 "one line per ticket" | one line per ticket, or a clear rejection |
| D05 | `list` piped into `head -1` on a large log | shell contract | first line, no traceback |
| D06 | `--log` that is a directory, has no parent directory, or is read-only | shell contract | a clear `error:` line, no traceback |
| D07 | ticket IDs 0, -1, and a 30-digit number | TKT-012 | `error: no ticket <id>`, exit 2 |

## Identified, not planned to run

- Ctrl-C in the middle of a command: each command finishes in milliseconds, so no reliable interrupt point.
- Two writers at once: architecture.md documents a single-writer assumption.
- The installed `ticketdesk` entry point from pyproject.toml: the user named `python3 -m ticketdesk.cli` as the surface, and an install would write outside this run's folder.

## PR claim to observe, not a case

- "All tests pass locally": run `make test` and `make lint` once and report what they print.
