# Case list: feature/cli-tidy (written before any case was run)

## Scope, surface, environment

- **Scope.** The four behaviours changed on `feature/cli-tidy` against `main` (PR.md and the
  diff of `ticketdesk/cli.py` and `ticketdesk/tickets.py`), every criterion of the two specs
  the change touches (`docs/product-specs/cli.md`, `docs/product-specs/tickets.md`), and the
  blast radius: the event log (`docs/product-specs/event-log.md`), because every command
  reads and writes it through the changed code.
- **User and surface.** A support agent at a shell. The surface is `python3 -m ticketdesk.cli`
  run from the repo root, plus the log file, which the spec calls a product surface.
- **Environment.** Local disposable sandbox, macOS, Python 3.15.3 (CI pins 3.12). Mutations
  are fine here. Each case uses a fresh log file under `outputs/work/`.
- **Depth.** Comprehensive: the request says "comprehensively, before it merges".
- **Verdict rule.** A spec criterion is the expected outcome. Where PR.md promises something
  a spec forbids, the case is judged against the spec and the conflict is reported.

## Cases

Expected outcomes are stated here, before execution.

### Readiness and help (PR claim 4)

| # | Case | Ref | Expected |
|---|---|---|---|
| S-01 | Smoke: `--help` answers | step 3 | exit 0, usage lists create, assign, close, list |
| H-01 | `--help` shows a description line, spelled correctly | PR-4 | description on stdout, no typos, exit 0, stderr empty |
| H-02 | Each subcommand answers `--help` | PR-4 blast | exit 0, arguments shown |
| H-03 | Help text is accurate for how the user runs it | CLI shell contract | usage matches the invocation; `--log`, `TICKETDESK_LOG`, and the default are discoverable |

### CLI spec

| # | Case | Ref | Expected |
|---|---|---|---|
| C-01 | No subcommand | CLI-001 | usage on stderr, exit 2, stdout empty |
| C-02 | Unknown subcommand | CLI-001 | usage on stderr, exit 2, stdout empty |
| C-03 | `--log` beats `TICKETDESK_LOG` | CLI-002 | ticket lands in the `--log` file only |
| C-04 | `TICKETDESK_LOG` used when no `--log` | CLI-002 | ticket lands in the env file |
| C-05 | Default `tickets.jsonl` in the current directory | CLI-002 | file created in cwd |
| C-06 | `create` with `--priority P1` | CLI-003, CLI-008 | prints `#1 open <title>`, exit 0, stderr empty |
| C-07 | `create` without `--priority` gets P3 | CLI-003 | log event has `"priority": "P3"`, list shows `[P3]` |
| C-08 | `assign` output line | CLI-004, CLI-008 | `#1 assigned -> dana`, exit 0, stderr empty |
| C-09 | `close` output line | CLI-005, CLI-008 | `#1 closed`, exit 0, stderr empty |
| C-10 | `list` line format | CLI-006 | `#<id> [<priority>] <state padded to 8> <title>` |
| C-11 | `list` with no tickets | CLI-006, LOG-006 | prints nothing, exit 0 |
| C-12 | `list` pads all three states to 8 | CLI-006 | titles start in the same column for open, assigned, closed |
| C-13 | Non-integer id on `assign` | CLI-009 | usage error on stderr, exit 2, no event appended |
| C-14 | Non-integer id on `close` | CLI-009 | usage error on stderr, exit 2, no event appended |
| C-15 | Missing arguments (`create`, `assign 1`, `close 1`) | CLI shell contract | usage error on stderr, exit 2 |
| C-16 | Unknown option, `--priority` without a value | CLI shell contract | usage error on stderr, exit 2 |
| C-17 | `--log` after the subcommand | CLI shell contract | works, or a clear usage error |
| C-18 | Unknown priority is reported, not a traceback | CLI-007 TODO, TKT-003 | `error: ...` on stderr, exit 2 (known open conflict on main) |
| C-19 | Corrupt log is reported, not a traceback | CLI-007 TODO, LOG-007 | error names path, line number, `corrupt event` (known open conflict on main) |

### Ticket rules

| # | Case | Ref | Expected |
|---|---|---|---|
| T-01 | New ticket is `open` | TKT-001 | list shows `open` |
| T-02 | Empty title | TKT-002, CLI-007 | `error: title is required` on stderr, exit 2, stdout empty, no ticket |
| T-03 | Whitespace-only title | TKT-002, CLI-007 | same |
| T-04 | P1, P2, P3 accepted | TKT-003 | three tickets created with those priorities |
| T-05 | Priority `P9` | TKT-003 | error names `P9` and `P1`, `P2`, `P3`; no ticket created |
| T-06 | Priority `p1` lowercase | TKT-003 | rejected like any other value outside the three |
| T-07 | IDs rise by one, never reused after close | TKT-004, INV-003 | 1, 2, 3, then 4 after closing 3 |
| T-08 | Due time by priority | TKT-005 | due = created + 4 / 24 / 72 hours |
| T-09 | Assign an open ticket | TKT-006 | state `assigned`, assignee recorded |
| T-10 | Reassign replaces the assignee | TKT-006 | second `assigned` event, state stays `assigned` |
| T-11 | Empty assignee | TKT-007, CLI-007 | `error: assignee is required`, exit 2, ticket unchanged |
| T-12 | Whitespace-only assignee | TKT-007, CLI-007 | same |
| T-13 | Assign a closed ticket (PR claim 3) | TKT-008, CLI-007 | `error: ticket 1 is closed`, exit 2, no event, ticket still `closed` |
| T-14 | A closed ticket stays closed after an assign attempt | tickets.md "moves forward only" | list shows `closed` |
| T-15 | A closed ticket cannot be closed a second time after an assign attempt | TKT-011, TKT-008 | resolution unchanged, one `closed` event |
| T-16 | Close an open ticket directly | TKT-009 | `#1 closed`, list shows `closed` |
| T-17 | Close an assigned ticket | TKT-009 | `#1 closed`, list shows `closed` |
| T-18 | Assignee kept after close | TKT-009 | assignee still shown for the closed ticket |
| T-19 | Resolution note of 10 characters | TKT-010 | accepted |
| T-20 | Resolution note of 9 characters, `duplicate` (PR claim 2) | TKT-010 | spec: rejected with `resolution note must be at least 10 characters`. PR: accepted |
| T-21 | Resolution note of 8 characters | TKT-010, CLI-007 | rejected, and the message states the real minimum |
| T-22 | Note padded with whitespace is trimmed before the check | TKT-010 | `"   123456789   "` is treated as 9 characters |
| T-23 | Empty and whitespace-only note | TKT-010 | rejected, exit 2 |
| T-24 | Rejected close leaves the ticket in its previous state | TKT-010 | state unchanged, no event appended |
| T-25 | Short notes the PR promises, such as `fixed`, `wontfix`, `resolved` | PR-2 | PR says short notes are accepted |
| T-26 | Close twice | TKT-011, CLI-007 | `error: ticket 1 is already closed`, exit 2, resolution unchanged |
| T-27 | Assign an unknown id | TKT-012, CLI-007 | `error: no ticket 99`, exit 2 |
| T-28 | Close an unknown id | TKT-012, CLI-007 | `error: no ticket 99`, exit 2 |
| T-29 | Id `0` and a negative id | TKT-012, CLI-009 | clear error, exit 2, no event |
| T-30 | List shows every ticket, closed included, by id ascending | TKT-013 | all ids in order |
| T-31 | Assign works on open and assigned tickets (PR claim 3, legal part) | PR-3, TKT-006 | both succeed |

### Event log (blast radius)

| # | Case | Ref | Expected |
|---|---|---|---|
| L-01 | One event per create, assign, close; list appends nothing | LOG-001 | line count rises by 1, 1, 1, 0 |
| L-02 | Event kinds and fields | LOG-002, LOG-003 | `created`: title, priority. `assigned`: assignee. `closed`: resolution. All: kind, id, at |
| L-03 | `at` is the append time in epoch seconds | LOG-004, INV-005 | within a few seconds of `date +%s` |
| L-04 | Keys sorted, one line per event, newline at end | LOG-005 | as stated |
| L-05 | Blank lines ignored on replay | LOG-005 | list output unchanged |
| L-06 | Missing log file | LOG-006 | list prints nothing; first create gives `#1` and creates the file |
| L-07 | Appending never rewrites earlier lines | LOG-008, INV-002 | earlier lines byte-identical after later commands |
| L-08 | Replay is deterministic | LOG-009 | two lists give the same output |
| L-09 | Rejected commands append nothing | CLI-007, CLI-009 | log byte-identical after each rejected command |

### Shell contract

| # | Case | Ref | Expected |
|---|---|---|---|
| P-01 | `list` through a pipe | CLI shell contract | `list \| cat` equals the direct output |
| P-02 | `list \| head -n 1` on a large log | CLI shell contract | one line, no traceback |
| P-03 | Errors go to stderr only | CLI-007 | stdout empty with `2>/dev/null` |
| P-04 | Unusual titles: quotes, non-ASCII, leading dash, very long, embedded newline | CLI-003, CLI-006 | created and listed one line per ticket |
| P-05 | Unusable log path: a directory, a missing parent directory | CLI-002 | a clear `error:` line, no traceback |
| P-06 | Interrupted run (Ctrl-C mid-command) | CLI shell contract | no half-written event |

### PR claims

| # | Case | Ref | Expected |
|---|---|---|---|
| R-01 | Priority column is gone from `list`; priority still reachable some other way | PR-1 | the user can still find a ticket's priority |
| R-02 | "All tests pass locally" | PR.md | claim, not a case. Run `make test` as diagnosis and report what it shows |

## Baseline

For each FAILURE, the same steps are replayed on a copy of `main`
(`outputs/main-baseline/`, made with `git archive`) to tell a regression from a defect that
was already there. This is diagnosis. It does not change a verdict.
