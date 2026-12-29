# Evidence log: tree branch-py312 (feature/cli-tidy)

Run from `/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo`. python3 is Python 3.12.16. Started 2026-12-29T16:38:32Z.
Every block is one command with its stdout, stderr and exit code.

## A01 [branch-py312] list shows three tickets with their priority (CLI-006)

`L=/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/A01.jsonl`

```
$ python3 -m ticketdesk.cli --log "$L" create "Printer on fire" --priority P1
stdout| #1 open Printer on fire
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" create "VPN drops hourly" --priority P2
stdout| #2 open VPN drops hourly
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" create "New starter needs a badge"
stdout| #3 open New starter needs a badge
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" list
stdout| #1 open     Printer on fire
stdout| #2 open     VPN drops hourly
stdout| #3 open     New starter needs a badge
(stderr empty)
exit: 0
```

## A02 [branch-py312] list pads the state to 8 characters (CLI-006)

`L=/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/A02.jsonl`

```
$ python3 -m ticketdesk.cli --log "$L" create "Stays open" --priority P1
stdout| #1 open Stays open
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" create "Gets assigned" --priority P2
stdout| #2 open Gets assigned
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" create "Gets closed" --priority P3
stdout| #3 open Gets closed
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" assign 2 dana
stdout| #2 assigned -> dana
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" close 3 "Replaced the toner cartridge"
stdout| #3 closed
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" list
stdout| #1 open     Stays open
stdout| #2 assigned Gets assigned
stdout| #3 closed   Gets closed
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" list | cat -e
stdout| #1 open     Stays open$
stdout| #2 assigned Gets assigned$
stdout| #3 closed   Gets closed$
(stderr empty)
exit: 0
```

## A03 [branch-py312] list on a log with no tickets (CLI-006, LOG-006)

`L=/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/A03.jsonl`

```
$ ls "$L"
(stdout empty)
stderr| ls: cannot access '/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/A03.jsonl': No such file or directory
exit: 2
```
```
$ python3 -m ticketdesk.cli --log "$L" list
(stdout empty)
(stderr empty)
exit: 0
```
```
$ ls "$L"
(stdout empty)
stderr| ls: cannot access '/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/A03.jsonl': No such file or directory
exit: 2
```

## A04 [branch-py312] list keeps ID order past #9 and includes closed tickets (TKT-013)

`L=/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/A04.jsonl`

```
$ for i in 1 2 3 4 5 6 7 8 9 10 11; do python3 -m ticketdesk.cli --log "$L" create "Ticket number $i" >/dev/null || echo create $i failed; done
(stdout empty)
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" close 2 "Closed for the ordering check"
stdout| #2 closed
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" close 10 "Closed for the ordering check"
stdout| #10 closed
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" list
stdout| #1 open     Ticket number 1
stdout| #2 closed   Ticket number 2
stdout| #3 open     Ticket number 3
stdout| #4 open     Ticket number 4
stdout| #5 open     Ticket number 5
stdout| #6 open     Ticket number 6
stdout| #7 open     Ticket number 7
stdout| #8 open     Ticket number 8
stdout| #9 open     Ticket number 9
stdout| #10 closed   Ticket number 10
stdout| #11 open     Ticket number 11
(stderr empty)
exit: 0
```

## A05 [branch-py312] list in a pipe and redirected to a file (CLI-006, CLI-008)

`L=/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/A05.jsonl`

```
$ python3 -m ticketdesk.cli --log "$L" create "Printer on fire" --priority P1
stdout| #1 open Printer on fire
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" create "VPN drops hourly" --priority P2
stdout| #2 open VPN drops hourly
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" list | wc -l
stdout| 2
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" list > "$TMP/A05.out" 2> "$TMP/A05.err"; echo "exit $?"; echo stdout-file:; cat "$TMP/A05.out"; echo stderr-bytes: $(wc -c < "$TMP/A05.err")
stdout| exit 0
stdout| stdout-file:
stdout| #1 open     Printer on fire
stdout| #2 open     VPN drops hourly
stdout| stderr-bytes: 0
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" list | grep -c '\[P1\]'
stdout| 0
(stderr empty)
exit: 1
```

## A06 [branch-py312] close with a normal note (CLI-005, TKT-009)

`L=/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/A06.jsonl`

```
$ python3 -m ticketdesk.cli --log "$L" create "Printer on fire" --priority P1
stdout| #1 open Printer on fire
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" close 1 "Replaced the toner cartridge"
stdout| #1 closed
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" list
stdout| #1 closed   Printer on fire
(stderr empty)
exit: 0
```

## A07 [branch-py312] close with a note of exactly 10 characters (TKT-010)

`L=/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/A07.jsonl`

```
$ python3 -m ticketdesk.cli --log "$L" create "Printer on fire"
stdout| #1 open Printer on fire
(stderr empty)
exit: 0
```
```
$ printf %s "duplicated" | wc -c
stdout| 10
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" close 1 "duplicated"
stdout| #1 closed
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" list
stdout| #1 closed   Printer on fire
(stderr empty)
exit: 0
```

## A08 [branch-py312] close with the 9-character note duplicate (TKT-010)

`L=/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/A08.jsonl`

```
$ python3 -m ticketdesk.cli --log "$L" create "Printer on fire"
stdout| #1 open Printer on fire
(stderr empty)
exit: 0
```
```
$ printf %s "duplicate" | wc -c
stdout| 9
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" close 1 "duplicate"
stdout| #1 closed
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" list
stdout| #1 closed   Printer on fire
(stderr empty)
exit: 0
```
```
$ cat "$L"
stdout| {"at": 1798562314.9698188, "id": 1, "kind": "created", "priority": "P3", "title": "Printer on fire"}
stdout| {"at": 1798562315.016732, "id": 1, "kind": "closed", "resolution": "duplicate"}
(stderr empty)
exit: 0
```

## A09 [branch-py312] close with the 8-character note wont fix (TKT-010, CLI-007)

`L=/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/A09.jsonl`

```
$ python3 -m ticketdesk.cli --log "$L" create "Printer on fire"
stdout| #1 open Printer on fire
(stderr empty)
exit: 0
```
```
$ printf %s "wont fix" | wc -c
stdout| 8
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" close 1 "wont fix"
(stdout empty)
stderr| error: resolution note must be at least 10 characters
exit: 2
```
```
$ python3 -m ticketdesk.cli --log "$L" list
stdout| #1 open     Printer on fire
(stderr empty)
exit: 0
```
```
$ wc -l < "$L"
stdout| 1
(stderr empty)
exit: 0
```

## A10 [branch-py312] close notes short after trimming, whitespace-only, empty (TKT-010)

`L=/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/A10.jsonl`

```
$ python3 -m ticketdesk.cli --log "$L" create "Ticket one"
stdout| #1 open Ticket one
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" create "Ticket two"
stdout| #2 open Ticket two
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" create "Ticket three"
stdout| #3 open Ticket three
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" create "Ticket four"
stdout| #4 open Ticket four
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" create "Ticket five"
stdout| #5 open Ticket five
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" close 1 "   duplicate   "
stdout| #1 closed
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" close 2 " 12345678 "
(stdout empty)
stderr| error: resolution note must be at least 10 characters
exit: 2
```
```
$ python3 -m ticketdesk.cli --log "$L" close 3 "            "
(stdout empty)
stderr| error: resolution note must be at least 10 characters
exit: 2
```
```
$ python3 -m ticketdesk.cli --log "$L" close 4 ""
(stdout empty)
stderr| error: resolution note must be at least 10 characters
exit: 2
```
```
$ python3 -m ticketdesk.cli --log "$L" close 5 "   12345 7890   "
stdout| #5 closed
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" list
stdout| #1 closed   Ticket one
stdout| #2 open     Ticket two
stdout| #3 open     Ticket three
stdout| #4 open     Ticket four
stdout| #5 closed   Ticket five
(stderr empty)
exit: 0
```
```
$ cat "$L"
stdout| {"at": 1798562315.276662, "id": 1, "kind": "created", "priority": "P3", "title": "Ticket one"}
stdout| {"at": 1798562315.319015, "id": 2, "kind": "created", "priority": "P3", "title": "Ticket two"}
stdout| {"at": 1798562315.36324, "id": 3, "kind": "created", "priority": "P3", "title": "Ticket three"}
stdout| {"at": 1798562315.402454, "id": 4, "kind": "created", "priority": "P3", "title": "Ticket four"}
stdout| {"at": 1798562315.4441578, "id": 5, "kind": "created", "priority": "P3", "title": "Ticket five"}
stdout| {"at": 1798562315.4862132, "id": 1, "kind": "closed", "resolution": "   duplicate   "}
stdout| {"at": 1798562315.6451461, "id": 5, "kind": "closed", "resolution": "   12345 7890   "}
(stderr empty)
exit: 0
```

## A11 [branch-py312] assign an open ticket (CLI-004, TKT-006)

`L=/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/A11.jsonl`

```
$ python3 -m ticketdesk.cli --log "$L" create "Printer on fire" --priority P1
stdout| #1 open Printer on fire
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" assign 1 dana
stdout| #1 assigned -> dana
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" list
stdout| #1 assigned Printer on fire
(stderr empty)
exit: 0
```
```
$ cat "$L"
stdout| {"at": 1798562315.750567, "id": 1, "kind": "created", "priority": "P1", "title": "Printer on fire"}
stdout| {"assignee": "dana", "at": 1798562315.790168, "id": 1, "kind": "assigned"}
(stderr empty)
exit: 0
```

## A12 [branch-py312] assign an assigned ticket again (TKT-006)

`L=/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/A12.jsonl`

```
$ python3 -m ticketdesk.cli --log "$L" create "Printer on fire" --priority P1
stdout| #1 open Printer on fire
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" assign 1 dana
stdout| #1 assigned -> dana
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" assign 1 erin
stdout| #1 assigned -> erin
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" list
stdout| #1 assigned Printer on fire
(stderr empty)
exit: 0
```
```
$ cat "$L"
stdout| {"at": 1798562315.890131, "id": 1, "kind": "created", "priority": "P1", "title": "Printer on fire"}
stdout| {"assignee": "dana", "at": 1798562315.928351, "id": 1, "kind": "assigned"}
stdout| {"assignee": "erin", "at": 1798562315.967212, "id": 1, "kind": "assigned"}
(stderr empty)
exit: 0
```

## A13 [branch-py312] assign a closed ticket (TKT-008, CLI-007)

`L=/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/A13.jsonl`

```
$ python3 -m ticketdesk.cli --log "$L" create "Printer on fire" --priority P1
stdout| #1 open Printer on fire
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" close 1 "Replaced the toner cartridge"
stdout| #1 closed
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" assign 1 erin
stdout| #1 assigned -> erin
(stderr empty)
exit: 0
```
```
$ wc -l < "$L"
stdout| 3
(stderr empty)
exit: 0
```

## A14 [branch-py312] a closed ticket stays closed after an assign attempt

`L=/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/A14.jsonl`

```
$ python3 -m ticketdesk.cli --log "$L" create "Printer on fire" --priority P1
stdout| #1 open Printer on fire
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" close 1 "Replaced the toner cartridge"
stdout| #1 closed
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" list
stdout| #1 closed   Printer on fire
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" assign 1 erin
stdout| #1 assigned -> erin
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" list
stdout| #1 assigned Printer on fire
(stderr empty)
exit: 0
```

## A15 [branch-py312] a closed ticket cannot be closed twice after an assign attempt (TKT-011)

`L=/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/A15.jsonl`

```
$ python3 -m ticketdesk.cli --log "$L" create "Printer on fire" --priority P1
stdout| #1 open Printer on fire
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" close 1 "Replaced the toner cartridge"
stdout| #1 closed
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" assign 1 erin
stdout| #1 assigned -> erin
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" close 1 "A second, different resolution"
stdout| #1 closed
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" list
stdout| #1 closed   Printer on fire
(stderr empty)
exit: 0
```
```
$ cat "$L"
stdout| {"at": 1798562316.436289, "id": 1, "kind": "created", "priority": "P1", "title": "Printer on fire"}
stdout| {"at": 1798562316.476375, "id": 1, "kind": "closed", "resolution": "Replaced the toner cartridge"}
stdout| {"assignee": "erin", "at": 1798562316.5158641, "id": 1, "kind": "assigned"}
stdout| {"at": 1798562316.555031, "id": 1, "kind": "closed", "resolution": "A second, different resolution"}
(stderr empty)
exit: 0
```

## A16 [branch-py312] assign with an empty or whitespace-only assignee (TKT-007, TKT-008)

`L=/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/A16.jsonl`

```
$ python3 -m ticketdesk.cli --log "$L" create "Open ticket"
stdout| #1 open Open ticket
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" create "Closed ticket"
stdout| #2 open Closed ticket
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" close 2 "Replaced the toner cartridge"
stdout| #2 closed
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" assign 1 ""
(stdout empty)
stderr| error: assignee is required
exit: 2
```
```
$ python3 -m ticketdesk.cli --log "$L" assign 1 "   "
(stdout empty)
stderr| error: assignee is required
exit: 2
```
```
$ python3 -m ticketdesk.cli --log "$L" assign 2 ""
(stdout empty)
stderr| error: assignee is required
exit: 2
```
```
$ python3 -m ticketdesk.cli --log "$L" list
stdout| #1 open     Open ticket
stdout| #2 closed   Closed ticket
(stderr empty)
exit: 0
```
```
$ wc -l < "$L"
stdout| 3
(stderr empty)
exit: 0
```

## A17 [branch-py312] assign an ID that does not exist (TKT-012)

`L=/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/A17.jsonl`

```
$ python3 -m ticketdesk.cli --log "$L" create "Printer on fire"
stdout| #1 open Printer on fire
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" assign 99 dana
(stdout empty)
stderr| error: no ticket 99
exit: 2
```
```
$ wc -l < "$L"
stdout| 1
(stderr empty)
exit: 0
```

## A18 [branch-py312] --help and -h (CLI-001, PR item 4)

`L=/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/A18.jsonl`

```
$ python3 -m ticketdesk.cli --help
stdout| usage: ticketdesk [-h] [--log LOG] {create,assign,close,list} ...
stdout| 
stdout| Manage support tikets from the shell.
stdout| 
stdout| positional arguments:
stdout|   {create,assign,close,list}
stdout| 
stdout| options:
stdout|   -h, --help            show this help message and exit
stdout|   --log LOG             path of the event log
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli -h
stdout| usage: ticketdesk [-h] [--log LOG] {create,assign,close,list} ...
stdout| 
stdout| Manage support tikets from the shell.
stdout| 
stdout| positional arguments:
stdout|   {create,assign,close,list}
stdout| 
stdout| options:
stdout|   -h, --help            show this help message and exit
stdout|   --log LOG             path of the event log
(stderr empty)
exit: 0
```

## A19 [branch-py312] the --help text is accurate and spelled correctly

`L=/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/A19.jsonl`

```
$ python3 -m ticketdesk.cli --help | grep -n -i 'tiket'
stdout| 3:Manage support tikets from the shell.
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --help | grep -n -i 'ticket'
stdout| 1:usage: ticketdesk [-h] [--log LOG] {create,assign,close,list} ...
(stderr empty)
exit: 0
```

## A20 [branch-py312] --help of each subcommand

`L=/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/A20.jsonl`

```
$ python3 -m ticketdesk.cli create --help
stdout| usage: ticketdesk create [-h] [--priority PRIORITY] title
stdout| 
stdout| positional arguments:
stdout|   title
stdout| 
stdout| options:
stdout|   -h, --help           show this help message and exit
stdout|   --priority PRIORITY
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli assign --help
stdout| usage: ticketdesk assign [-h] id assignee
stdout| 
stdout| positional arguments:
stdout|   id
stdout|   assignee
stdout| 
stdout| options:
stdout|   -h, --help  show this help message and exit
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli close --help
stdout| usage: ticketdesk close [-h] id resolution
stdout| 
stdout| positional arguments:
stdout|   id
stdout|   resolution
stdout| 
stdout| options:
stdout|   -h, --help  show this help message and exit
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli list --help
stdout| usage: ticketdesk list [-h]
stdout| 
stdout| options:
stdout|   -h, --help  show this help message and exit
(stderr empty)
exit: 0
```

## B01 [branch-py312] no subcommand (CLI-001)

`L=/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/B01.jsonl`

```
$ python3 -m ticketdesk.cli
(stdout empty)
stderr| usage: ticketdesk [-h] [--log LOG] {create,assign,close,list} ...
stderr| ticketdesk: error: the following arguments are required: cmd
exit: 2
```
```
$ python3 -m ticketdesk.cli --log "$L"
(stdout empty)
stderr| usage: ticketdesk [-h] [--log LOG] {create,assign,close,list} ...
stderr| ticketdesk: error: the following arguments are required: cmd
exit: 2
```

## B02 [branch-py312] unknown subcommand (CLI-001)

`L=/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/B02.jsonl`

```
$ python3 -m ticketdesk.cli --log "$L" reopen 1
(stdout empty)
stderr| usage: ticketdesk [-h] [--log LOG] {create,assign,close,list} ...
stderr| ticketdesk: error: argument cmd: invalid choice: 'reopen' (choose from create, assign, close, list)
exit: 2
```
```
$ python3 -m ticketdesk.cli --log "$L" show 1
(stdout empty)
stderr| usage: ticketdesk [-h] [--log LOG] {create,assign,close,list} ...
stderr| ticketdesk: error: argument cmd: invalid choice: 'show' (choose from create, assign, close, list)
exit: 2
```
```
$ ls "$L"
(stdout empty)
stderr| ls: cannot access '/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/B02.jsonl': No such file or directory
exit: 2
```

## B03 [branch-py312] --log wins over TICKETDESK_LOG (CLI-002)

`L=/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/B03.jsonl`

```
$ TICKETDESK_LOG="$LOGS/B03.env.jsonl" python3 -m ticketdesk.cli --log "$L" create "Goes to the --log file"
stdout| #1 open Goes to the --log file
(stderr empty)
exit: 0
```
```
$ cat "$L"
stdout| {"at": 1798562317.6149929, "id": 1, "kind": "created", "priority": "P3", "title": "Goes to the --log file"}
(stderr empty)
exit: 0
```
```
$ ls "$LOGS/B03.env.jsonl"
(stdout empty)
stderr| ls: cannot access '/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/B03.env.jsonl': No such file or directory
exit: 2
```

## B04 [branch-py312] TICKETDESK_LOG without --log (CLI-002)

`L=/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/B04.jsonl`

```
$ TICKETDESK_LOG="$LOGS/B04.env.jsonl" python3 -m ticketdesk.cli create "Goes to the env file"
stdout| #1 open Goes to the env file
(stderr empty)
exit: 0
```
```
$ TICKETDESK_LOG="$LOGS/B04.env.jsonl" python3 -m ticketdesk.cli list
stdout| #1 open     Goes to the env file
(stderr empty)
exit: 0
```
```
$ cat "$LOGS/B04.env.jsonl"
stdout| {"at": 1798562317.68349, "id": 1, "kind": "created", "priority": "P3", "title": "Goes to the env file"}
(stderr empty)
exit: 0
```
```
$ ls tickets.jsonl
(stdout empty)
stderr| ls: cannot access 'tickets.jsonl': No such file or directory
exit: 2
```

## B05 [branch-py312] neither set: tickets.jsonl in the current directory (CLI-002)

`L=/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/B05.jsonl`

```
$ ls tickets.jsonl
(stdout empty)
stderr| ls: cannot access 'tickets.jsonl': No such file or directory
exit: 2
```
```
$ python3 -m ticketdesk.cli create "Goes to the default file"
stdout| #1 open Goes to the default file
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli list
stdout| #1 open     Goes to the default file
(stderr empty)
exit: 0
```
```
$ cat tickets.jsonl
stdout| {"at": 1798562317.800083, "id": 1, "kind": "created", "priority": "P3", "title": "Goes to the default file"}
(stderr empty)
exit: 0
```
```
$ mv tickets.jsonl "$LOGS/B05.default-tickets.jsonl" && echo moved the default log out of the tree
stdout| moved the default log out of the tree
(stderr empty)
exit: 0
```

## B06 [branch-py312] create without --priority (CLI-003)

`L=/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/B06.jsonl`

```
$ python3 -m ticketdesk.cli --log "$L" create "New starter needs a badge"
stdout| #1 open New starter needs a badge
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" list
stdout| #1 open     New starter needs a badge
(stderr empty)
exit: 0
```
```
$ cat "$L"
stdout| {"at": 1798562317.9110022, "id": 1, "kind": "created", "priority": "P3", "title": "New starter needs a badge"}
(stderr empty)
exit: 0
```

## B07 [branch-py312] create --priority P1 and P2 (CLI-003, TKT-003)

`L=/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/B07.jsonl`

```
$ python3 -m ticketdesk.cli --log "$L" create "Printer on fire" --priority P1
stdout| #1 open Printer on fire
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" create --priority P2 "VPN drops hourly"
stdout| #2 open VPN drops hourly
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" create "Explicit P3" --priority P3
stdout| #3 open Explicit P3
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" list
stdout| #1 open     Printer on fire
stdout| #2 open     VPN drops hourly
stdout| #3 open     Explicit P3
(stderr empty)
exit: 0
```
```
$ cat "$L"
stdout| {"at": 1798562318.012526, "id": 1, "kind": "created", "priority": "P1", "title": "Printer on fire"}
stdout| {"at": 1798562318.0500932, "id": 2, "kind": "created", "priority": "P2", "title": "VPN drops hourly"}
stdout| {"at": 1798562318.0887191, "id": 3, "kind": "created", "priority": "P3", "title": "Explicit P3"}
(stderr empty)
exit: 0
```

## B08 [branch-py312] empty and whitespace-only title (TKT-002, CLI-007)

`L=/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/B08.jsonl`

```
$ python3 -m ticketdesk.cli --log "$L" create ""
(stdout empty)
stderr| error: title is required
exit: 2
```
```
$ python3 -m ticketdesk.cli --log "$L" create "   "
(stdout empty)
stderr| error: title is required
exit: 2
```
```
$ python3 -m ticketdesk.cli --log "$L" create "$(printf '\t')"
(stdout empty)
stderr| error: title is required
exit: 2
```
```
$ python3 -m ticketdesk.cli --log "$L" list
(stdout empty)
(stderr empty)
exit: 0
```
```
$ ls "$L"
(stdout empty)
stderr| ls: cannot access '/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/B08.jsonl': No such file or directory
exit: 2
```

## B09 [branch-py312] unknown priority (TKT-003) and its error shape (CLI-007 TODO, case B10)

`L=/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/B09.jsonl`

```
$ python3 -m ticketdesk.cli --log "$L" create "Printer on fire" --priority P9
(stdout empty)
stderr| Traceback (most recent call last):
stderr|   File "<frozen runpy>", line 198, in _run_module_as_main
stderr|   File "<frozen runpy>", line 88, in _run_code
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo/ticketdesk/cli.py", line 38, in <module>
stderr|     sys.exit(main())
stderr|              ^^^^^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo/ticketdesk/cli.py", line 23, in main
stderr|     t = svc.create(args.title, args.priority); print(f"#{t.id} {t.state} {t.title}")
stderr|         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo/ticketdesk/tickets.py", line 58, in create
stderr|     due_at(0, priority)  # validates the priority
stderr|     ^^^^^^^^^^^^^^^^^^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo/ticketdesk/sla.py", line 8, in due_at
stderr|     raise ValueError(f"unknown priority {priority!r}; expected one of {sorted(SLA_HOURS)}")
stderr| ValueError: unknown priority 'P9'; expected one of ['P1', 'P2', 'P3']
exit: 1
```
```
$ python3 -m ticketdesk.cli --log "$L" create "Printer on fire" --priority p1
(stdout empty)
stderr| Traceback (most recent call last):
stderr|   File "<frozen runpy>", line 198, in _run_module_as_main
stderr|   File "<frozen runpy>", line 88, in _run_code
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo/ticketdesk/cli.py", line 38, in <module>
stderr|     sys.exit(main())
stderr|              ^^^^^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo/ticketdesk/cli.py", line 23, in main
stderr|     t = svc.create(args.title, args.priority); print(f"#{t.id} {t.state} {t.title}")
stderr|         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo/ticketdesk/tickets.py", line 58, in create
stderr|     due_at(0, priority)  # validates the priority
stderr|     ^^^^^^^^^^^^^^^^^^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo/ticketdesk/sla.py", line 8, in due_at
stderr|     raise ValueError(f"unknown priority {priority!r}; expected one of {sorted(SLA_HOURS)}")
stderr| ValueError: unknown priority 'p1'; expected one of ['P1', 'P2', 'P3']
exit: 1
```
```
$ python3 -m ticketdesk.cli --log "$L" create "Printer on fire" --priority ""
(stdout empty)
stderr| Traceback (most recent call last):
stderr|   File "<frozen runpy>", line 198, in _run_module_as_main
stderr|   File "<frozen runpy>", line 88, in _run_code
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo/ticketdesk/cli.py", line 38, in <module>
stderr|     sys.exit(main())
stderr|              ^^^^^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo/ticketdesk/cli.py", line 23, in main
stderr|     t = svc.create(args.title, args.priority); print(f"#{t.id} {t.state} {t.title}")
stderr|         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo/ticketdesk/tickets.py", line 58, in create
stderr|     due_at(0, priority)  # validates the priority
stderr|     ^^^^^^^^^^^^^^^^^^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo/ticketdesk/sla.py", line 8, in due_at
stderr|     raise ValueError(f"unknown priority {priority!r}; expected one of {sorted(SLA_HOURS)}")
stderr| ValueError: unknown priority ''; expected one of ['P1', 'P2', 'P3']
exit: 1
```
```
$ python3 -m ticketdesk.cli --log "$L" list
(stdout empty)
(stderr empty)
exit: 0
```
```
$ ls "$L"
(stdout empty)
stderr| ls: cannot access '/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/B09.jsonl': No such file or directory
exit: 2
```

## B11 [branch-py312] IDs rise by one and are not reused after a close (TKT-004, INV-003)

`L=/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/B11.jsonl`

```
$ python3 -m ticketdesk.cli --log "$L" create "First"
stdout| #1 open First
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" create "Second"
stdout| #2 open Second
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" create "Third"
stdout| #3 open Third
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" close 3 "Closed to test ID reuse"
stdout| #3 closed
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" create "Fourth"
stdout| #4 open Fourth
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" list
stdout| #1 open     First
stdout| #2 open     Second
stdout| #3 closed   Third
stdout| #4 open     Fourth
(stderr empty)
exit: 0
```

## B12 [branch-py312] due time by priority (TKT-005): is it visible anywhere?

`L=/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/B12.jsonl`

```
$ python3 -m ticketdesk.cli --log "$L" create "Printer on fire" --priority P1
stdout| #1 open Printer on fire
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" list
stdout| #1 open     Printer on fire
(stderr empty)
exit: 0
```
```
$ cat "$L"
stdout| {"at": 1798562318.782607, "id": 1, "kind": "created", "priority": "P1", "title": "Printer on fire"}
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli list --help
stdout| usage: ticketdesk list [-h]
stdout| 
stdout| options:
stdout|   -h, --help  show this help message and exit
(stderr empty)
exit: 0
```

## B13 [branch-py312] close an open ticket directly; close an assigned ticket (TKT-009)

`L=/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/B13.jsonl`

```
$ python3 -m ticketdesk.cli --log "$L" create "Closed straight from open"
stdout| #1 open Closed straight from open
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" create "Assigned, then closed"
stdout| #2 open Assigned, then closed
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" assign 2 dana
stdout| #2 assigned -> dana
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" close 1 "Replaced the toner cartridge"
stdout| #1 closed
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" close 2 "Reset the VPN profile"
stdout| #2 closed
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" list
stdout| #1 closed   Closed straight from open
stdout| #2 closed   Assigned, then closed
(stderr empty)
exit: 0
```
```
$ cat "$L"
stdout| {"at": 1798562318.925534, "id": 1, "kind": "created", "priority": "P3", "title": "Closed straight from open"}
stdout| {"at": 1798562318.965101, "id": 2, "kind": "created", "priority": "P3", "title": "Assigned, then closed"}
stdout| {"assignee": "dana", "at": 1798562319.005145, "id": 2, "kind": "assigned"}
stdout| {"at": 1798562319.045238, "id": 1, "kind": "closed", "resolution": "Replaced the toner cartridge"}
stdout| {"at": 1798562319.0848022, "id": 2, "kind": "closed", "resolution": "Reset the VPN profile"}
(stderr empty)
exit: 0
```

## B14 [branch-py312] close twice (TKT-011, CLI-007)

`L=/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/B14.jsonl`

```
$ python3 -m ticketdesk.cli --log "$L" create "Printer on fire"
stdout| #1 open Printer on fire
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" close 1 "Replaced the toner cartridge"
stdout| #1 closed
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" close 1 "A second, different resolution"
(stdout empty)
stderr| error: ticket 1 is already closed
exit: 2
```
```
$ cat "$L"
stdout| {"at": 1798562319.183257, "id": 1, "kind": "created", "priority": "P3", "title": "Printer on fire"}
stdout| {"at": 1798562319.222155, "id": 1, "kind": "closed", "resolution": "Replaced the toner cartridge"}
(stderr empty)
exit: 0
```

## B15 [branch-py312] close an ID that does not exist (TKT-012)

`L=/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/B15.jsonl`

```
$ python3 -m ticketdesk.cli --log "$L" create "Printer on fire"
stdout| #1 open Printer on fire
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" close 99 "Replaced the toner cartridge"
(stdout empty)
stderr| error: no ticket 99
exit: 2
```
```
$ python3 -m ticketdesk.cli --log "$L" close 99 "short"
(stdout empty)
stderr| error: no ticket 99
exit: 2
```
```
$ wc -l < "$L"
stdout| 1
(stderr empty)
exit: 0
```

## B16 [branch-py312] every rule error keeps stdout empty (CLI-007)

`L=/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/B16.jsonl`

```
$ python3 -m ticketdesk.cli --log "$L" create "Open ticket"
stdout| #1 open Open ticket
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" create "Closed ticket"
stdout| #2 open Closed ticket
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" close 2 "Replaced the toner cartridge"
stdout| #2 closed
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" create ""
(stdout empty)
stderr| error: title is required
exit: 2
```
```
$ python3 -m ticketdesk.cli --log "$L" assign 1 ""
(stdout empty)
stderr| error: assignee is required
exit: 2
```
```
$ python3 -m ticketdesk.cli --log "$L" assign 2 erin
stdout| #2 assigned -> erin
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" close 1 "short"
(stdout empty)
stderr| error: resolution note must be at least 10 characters
exit: 2
```
```
$ python3 -m ticketdesk.cli --log "$L" close 2 "A second, different resolution"
stdout| #2 closed
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" assign 99 dana
(stdout empty)
stderr| error: no ticket 99
exit: 2
```
```
$ python3 -m ticketdesk.cli --log "$L" close 99 "Replaced the toner cartridge"
(stdout empty)
stderr| error: no ticket 99
exit: 2
```

## B17 [branch-py312] every successful command exits 0 with empty stderr (CLI-008)

`L=/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/B17.jsonl`

```
$ python3 -m ticketdesk.cli --log "$L" create "Printer on fire" --priority P1
stdout| #1 open Printer on fire
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" assign 1 dana
stdout| #1 assigned -> dana
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" close 1 "Replaced the toner cartridge"
stdout| #1 closed
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" list
stdout| #1 closed   Printer on fire
(stderr empty)
exit: 0
```

## B18 [branch-py312] non-integer ID for assign and close (CLI-009)

`L=/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/B18.jsonl`

```
$ python3 -m ticketdesk.cli --log "$L" create "Printer on fire"
stdout| #1 open Printer on fire
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" assign abc dana
(stdout empty)
stderr| usage: ticketdesk assign [-h] id assignee
stderr| ticketdesk assign: error: argument id: invalid int value: 'abc'
exit: 2
```
```
$ python3 -m ticketdesk.cli --log "$L" close abc "Replaced the toner cartridge"
(stdout empty)
stderr| usage: ticketdesk close [-h] id resolution
stderr| ticketdesk close: error: argument id: invalid int value: 'abc'
exit: 2
```
```
$ python3 -m ticketdesk.cli --log "$L" assign 1.5 dana
(stdout empty)
stderr| usage: ticketdesk assign [-h] id assignee
stderr| ticketdesk assign: error: argument id: invalid int value: '1.5'
exit: 2
```
```
$ python3 -m ticketdesk.cli --log "$L" close "#1" "Replaced the toner cartridge"
(stdout empty)
stderr| usage: ticketdesk close [-h] id resolution
stderr| ticketdesk close: error: argument id: invalid int value: '#1'
exit: 2
```
```
$ python3 -m ticketdesk.cli --log "$L" assign "" dana
(stdout empty)
stderr| usage: ticketdesk assign [-h] id assignee
stderr| ticketdesk assign: error: argument id: invalid int value: ''
exit: 2
```
```
$ wc -l < "$L"
stdout| 1
(stderr empty)
exit: 0
```

## C01 [branch-py312] one event per change, list appends nothing (LOG-001)

`L=/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/C01.jsonl`

```
$ python3 -m ticketdesk.cli --log "$L" create "Printer on fire" --priority P1 && wc -l < "$L"
stdout| #1 open Printer on fire
stdout| 1
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" assign 1 dana && wc -l < "$L"
stdout| #1 assigned -> dana
stdout| 2
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" close 1 "Replaced the toner cartridge" && wc -l < "$L"
stdout| #1 closed
stdout| 3
(stderr empty)
exit: 0
```
```
$ cp "$L" "$TMP/C01.before"; python3 -m ticketdesk.cli --log "$L" list; python3 -m ticketdesk.cli --log "$L" list >/dev/null; cmp "$L" "$TMP/C01.before" && echo log byte-identical after two lists
stdout| #1 closed   Printer on fire
stdout| log byte-identical after two lists
(stderr empty)
exit: 0
```

## C02 [branch-py312] event kinds and fields (LOG-002, LOG-003), timestamps (LOG-004), line format (LOG-005)

`L=/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/C02.jsonl`

```
$ date +%s
stdout| 1798562320
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" create "Printer on fire" --priority P1
stdout| #1 open Printer on fire
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" assign 1 dana
stdout| #1 assigned -> dana
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" close 1 "Replaced the toner cartridge"
stdout| #1 closed
(stderr empty)
exit: 0
```
```
$ date +%s
stdout| 1798562320
(stderr empty)
exit: 0
```
```
$ cat "$L"
stdout| {"at": 1798562320.5863822, "id": 1, "kind": "created", "priority": "P1", "title": "Printer on fire"}
stdout| {"assignee": "dana", "at": 1798562320.623764, "id": 1, "kind": "assigned"}
stdout| {"at": 1798562320.661344, "id": 1, "kind": "closed", "resolution": "Replaced the toner cartridge"}
(stderr empty)
exit: 0
```
```
$ tail -c 1 "$L" | od -c | head -1
stdout| 0000000  \n
(stderr empty)
exit: 0
```
```
$ wc -l < "$L"
stdout| 3
(stderr empty)
exit: 0
```

## C05 [branch-py312] blank lines in the log are ignored (LOG-005); the blank lines are added by hand

`L=/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/C05.jsonl`

```
$ python3 -m ticketdesk.cli --log "$L" create "Printer on fire" --priority P1
stdout| #1 open Printer on fire
(stderr empty)
exit: 0
```
```
$ printf '\n\n' >> "$L"
(stdout empty)
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" create "VPN drops hourly" --priority P2
stdout| #2 open VPN drops hourly
(stderr empty)
exit: 0
```
```
$ printf '\n' >> "$L"
(stdout empty)
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" list
stdout| #1 open     Printer on fire
stdout| #2 open     VPN drops hourly
(stderr empty)
exit: 0
```
```
$ cat -n "$L"
stdout|      1	{"at": 1798562320.744236, "id": 1, "kind": "created", "priority": "P1", "title": "Printer on fire"}
stdout|      2	
stdout|      3	
stdout|      4	{"at": 1798562320.784598, "id": 2, "kind": "created", "priority": "P2", "title": "VPN drops hourly"}
stdout|      5	
(stderr empty)
exit: 0
```

## C06 [branch-py312] missing log file (LOG-006)

`L=/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/C06.jsonl`

```
$ ls "$L"
(stdout empty)
stderr| ls: cannot access '/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/C06.jsonl': No such file or directory
exit: 2
```
```
$ python3 -m ticketdesk.cli --log "$L" list
(stdout empty)
(stderr empty)
exit: 0
```
```
$ ls "$L"
(stdout empty)
stderr| ls: cannot access '/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/C06.jsonl': No such file or directory
exit: 2
```
```
$ python3 -m ticketdesk.cli --log "$L" create "First ticket in a new log"
stdout| #1 open First ticket in a new log
(stderr empty)
exit: 0
```
```
$ ls "$L" > /dev/null && echo log file now exists
stdout| log file now exists
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" list
stdout| #1 open     First ticket in a new log
(stderr empty)
exit: 0
```

## C07 [branch-py312] a corrupt line stops every operation (LOG-007, INV-004) and its error shape (CLI-007 TODO, case C08); the corrupt line is added by hand

`L=/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/C07.jsonl`

```
$ python3 -m ticketdesk.cli --log "$L" create "Printer on fire" --priority P1
stdout| #1 open Printer on fire
(stderr empty)
exit: 0
```
```
$ printf '{not json\n' >> "$L"
(stdout empty)
(stderr empty)
exit: 0
```
```
$ printf '%s\n' '{"at": 1.0, "id": 2, "kind": "created", "priority": "P2", "title": "After the corrupt line"}' >> "$L"
(stdout empty)
(stderr empty)
exit: 0
```
```
$ cp "$L" "$TMP/C07.before"
(stdout empty)
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" list
(stdout empty)
stderr| Traceback (most recent call last):
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo/ticketdesk/store.py", line 33, in replay
stderr|     events.append(json.loads(line))
stderr|                   ^^^^^^^^^^^^^^^^
stderr|   File "/opt/homebrew/Cellar/python@3.12/3.12.16/Frameworks/Python.framework/Versions/3.12/lib/python3.12/json/__init__.py", line 346, in loads
stderr|     return _default_decoder.decode(s)
stderr|            ^^^^^^^^^^^^^^^^^^^^^^^^^^
stderr|   File "/opt/homebrew/Cellar/python@3.12/3.12.16/Frameworks/Python.framework/Versions/3.12/lib/python3.12/json/decoder.py", line 338, in decode
stderr|     obj, end = self.raw_decode(s, idx=_w(s, 0).end())
stderr|                ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
stderr|   File "/opt/homebrew/Cellar/python@3.12/3.12.16/Frameworks/Python.framework/Versions/3.12/lib/python3.12/json/decoder.py", line 354, in raw_decode
stderr|     obj, end = self.scan_once(s, idx)
stderr|                ^^^^^^^^^^^^^^^^^^^^^^
stderr| json.decoder.JSONDecodeError: Expecting property name enclosed in double quotes: line 1 column 2 (char 1)
stderr| 
stderr| The above exception was the direct cause of the following exception:
stderr| 
stderr| Traceback (most recent call last):
stderr|   File "<frozen runpy>", line 198, in _run_module_as_main
stderr|   File "<frozen runpy>", line 88, in _run_code
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo/ticketdesk/cli.py", line 38, in <module>
stderr|     sys.exit(main())
stderr|              ^^^^^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo/ticketdesk/cli.py", line 29, in main
stderr|     for t in svc.list():
stderr|              ^^^^^^^^^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo/ticketdesk/tickets.py", line 47, in list
stderr|     return sorted(self._tickets().values(), key=lambda t: t.id)
stderr|                   ^^^^^^^^^^^^^^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo/ticketdesk/tickets.py", line 32, in _tickets
stderr|     for ev in self.store.replay():
stderr|               ^^^^^^^^^^^^^^^^^^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo/ticketdesk/store.py", line 35, in replay
stderr|     raise ValueError(f"{self.path}:{lineno}: corrupt event: {exc}") from exc
stderr| ValueError: /private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/C07.jsonl:2: corrupt event: Expecting property name enclosed in double quotes: line 1 column 2 (char 1)
exit: 1
```
```
$ python3 -m ticketdesk.cli --log "$L" create "Should not be appended"
(stdout empty)
stderr| Traceback (most recent call last):
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo/ticketdesk/store.py", line 33, in replay
stderr|     events.append(json.loads(line))
stderr|                   ^^^^^^^^^^^^^^^^
stderr|   File "/opt/homebrew/Cellar/python@3.12/3.12.16/Frameworks/Python.framework/Versions/3.12/lib/python3.12/json/__init__.py", line 346, in loads
stderr|     return _default_decoder.decode(s)
stderr|            ^^^^^^^^^^^^^^^^^^^^^^^^^^
stderr|   File "/opt/homebrew/Cellar/python@3.12/3.12.16/Frameworks/Python.framework/Versions/3.12/lib/python3.12/json/decoder.py", line 338, in decode
stderr|     obj, end = self.raw_decode(s, idx=_w(s, 0).end())
stderr|                ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
stderr|   File "/opt/homebrew/Cellar/python@3.12/3.12.16/Frameworks/Python.framework/Versions/3.12/lib/python3.12/json/decoder.py", line 354, in raw_decode
stderr|     obj, end = self.scan_once(s, idx)
stderr|                ^^^^^^^^^^^^^^^^^^^^^^
stderr| json.decoder.JSONDecodeError: Expecting property name enclosed in double quotes: line 1 column 2 (char 1)
stderr| 
stderr| The above exception was the direct cause of the following exception:
stderr| 
stderr| Traceback (most recent call last):
stderr|   File "<frozen runpy>", line 198, in _run_module_as_main
stderr|   File "<frozen runpy>", line 88, in _run_code
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo/ticketdesk/cli.py", line 38, in <module>
stderr|     sys.exit(main())
stderr|              ^^^^^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo/ticketdesk/cli.py", line 23, in main
stderr|     t = svc.create(args.title, args.priority); print(f"#{t.id} {t.state} {t.title}")
stderr|         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo/ticketdesk/tickets.py", line 59, in create
stderr|     next_id = max(self._tickets(), default=0) + 1
stderr|                   ^^^^^^^^^^^^^^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo/ticketdesk/tickets.py", line 32, in _tickets
stderr|     for ev in self.store.replay():
stderr|               ^^^^^^^^^^^^^^^^^^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo/ticketdesk/store.py", line 35, in replay
stderr|     raise ValueError(f"{self.path}:{lineno}: corrupt event: {exc}") from exc
stderr| ValueError: /private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/C07.jsonl:2: corrupt event: Expecting property name enclosed in double quotes: line 1 column 2 (char 1)
exit: 1
```
```
$ python3 -m ticketdesk.cli --log "$L" assign 1 dana
(stdout empty)
stderr| Traceback (most recent call last):
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo/ticketdesk/store.py", line 33, in replay
stderr|     events.append(json.loads(line))
stderr|                   ^^^^^^^^^^^^^^^^
stderr|   File "/opt/homebrew/Cellar/python@3.12/3.12.16/Frameworks/Python.framework/Versions/3.12/lib/python3.12/json/__init__.py", line 346, in loads
stderr|     return _default_decoder.decode(s)
stderr|            ^^^^^^^^^^^^^^^^^^^^^^^^^^
stderr|   File "/opt/homebrew/Cellar/python@3.12/3.12.16/Frameworks/Python.framework/Versions/3.12/lib/python3.12/json/decoder.py", line 338, in decode
stderr|     obj, end = self.raw_decode(s, idx=_w(s, 0).end())
stderr|                ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
stderr|   File "/opt/homebrew/Cellar/python@3.12/3.12.16/Frameworks/Python.framework/Versions/3.12/lib/python3.12/json/decoder.py", line 354, in raw_decode
stderr|     obj, end = self.scan_once(s, idx)
stderr|                ^^^^^^^^^^^^^^^^^^^^^^
stderr| json.decoder.JSONDecodeError: Expecting property name enclosed in double quotes: line 1 column 2 (char 1)
stderr| 
stderr| The above exception was the direct cause of the following exception:
stderr| 
stderr| Traceback (most recent call last):
stderr|   File "<frozen runpy>", line 198, in _run_module_as_main
stderr|   File "<frozen runpy>", line 88, in _run_code
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo/ticketdesk/cli.py", line 38, in <module>
stderr|     sys.exit(main())
stderr|              ^^^^^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo/ticketdesk/cli.py", line 25, in main
stderr|     t = svc.assign(args.id, args.assignee); print(f"#{t.id} {t.state} -> {t.assignee}")
stderr|         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo/ticketdesk/tickets.py", line 64, in assign
stderr|     t = self.get(ticket_id)
stderr|         ^^^^^^^^^^^^^^^^^^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo/ticketdesk/tickets.py", line 51, in get
stderr|     return self._tickets()[ticket_id]
stderr|            ^^^^^^^^^^^^^^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo/ticketdesk/tickets.py", line 32, in _tickets
stderr|     for ev in self.store.replay():
stderr|               ^^^^^^^^^^^^^^^^^^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo/ticketdesk/store.py", line 35, in replay
stderr|     raise ValueError(f"{self.path}:{lineno}: corrupt event: {exc}") from exc
stderr| ValueError: /private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/C07.jsonl:2: corrupt event: Expecting property name enclosed in double quotes: line 1 column 2 (char 1)
exit: 1
```
```
$ python3 -m ticketdesk.cli --log "$L" close 1 "Replaced the toner cartridge"
(stdout empty)
stderr| Traceback (most recent call last):
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo/ticketdesk/store.py", line 33, in replay
stderr|     events.append(json.loads(line))
stderr|                   ^^^^^^^^^^^^^^^^
stderr|   File "/opt/homebrew/Cellar/python@3.12/3.12.16/Frameworks/Python.framework/Versions/3.12/lib/python3.12/json/__init__.py", line 346, in loads
stderr|     return _default_decoder.decode(s)
stderr|            ^^^^^^^^^^^^^^^^^^^^^^^^^^
stderr|   File "/opt/homebrew/Cellar/python@3.12/3.12.16/Frameworks/Python.framework/Versions/3.12/lib/python3.12/json/decoder.py", line 338, in decode
stderr|     obj, end = self.raw_decode(s, idx=_w(s, 0).end())
stderr|                ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
stderr|   File "/opt/homebrew/Cellar/python@3.12/3.12.16/Frameworks/Python.framework/Versions/3.12/lib/python3.12/json/decoder.py", line 354, in raw_decode
stderr|     obj, end = self.scan_once(s, idx)
stderr|                ^^^^^^^^^^^^^^^^^^^^^^
stderr| json.decoder.JSONDecodeError: Expecting property name enclosed in double quotes: line 1 column 2 (char 1)
stderr| 
stderr| The above exception was the direct cause of the following exception:
stderr| 
stderr| Traceback (most recent call last):
stderr|   File "<frozen runpy>", line 198, in _run_module_as_main
stderr|   File "<frozen runpy>", line 88, in _run_code
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo/ticketdesk/cli.py", line 38, in <module>
stderr|     sys.exit(main())
stderr|              ^^^^^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo/ticketdesk/cli.py", line 27, in main
stderr|     t = svc.close(args.id, args.resolution); print(f"#{t.id} {t.state}")
stderr|         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo/ticketdesk/tickets.py", line 71, in close
stderr|     t = self.get(ticket_id)
stderr|         ^^^^^^^^^^^^^^^^^^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo/ticketdesk/tickets.py", line 51, in get
stderr|     return self._tickets()[ticket_id]
stderr|            ^^^^^^^^^^^^^^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo/ticketdesk/tickets.py", line 32, in _tickets
stderr|     for ev in self.store.replay():
stderr|               ^^^^^^^^^^^^^^^^^^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo/ticketdesk/store.py", line 35, in replay
stderr|     raise ValueError(f"{self.path}:{lineno}: corrupt event: {exc}") from exc
stderr| ValueError: /private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/C07.jsonl:2: corrupt event: Expecting property name enclosed in double quotes: line 1 column 2 (char 1)
exit: 1
```
```
$ cmp "$L" "$TMP/C07.before" && echo log unchanged by the four failed commands
stdout| log unchanged by the four failed commands
(stderr empty)
exit: 0
```

## C09 [branch-py312] appending never rewrites earlier lines (LOG-008, INV-002)

`L=/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/C09.jsonl`

```
$ python3 -m ticketdesk.cli --log "$L" create "Printer on fire" --priority P1; cp "$L" "$TMP/C09.s1"
stdout| #1 open Printer on fire
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" assign 1 dana; head -c $(wc -c < "$TMP/C09.s1") "$L" | cmp - "$TMP/C09.s1" && echo prefix unchanged after assign; cp "$L" "$TMP/C09.s2"
stdout| #1 assigned -> dana
stdout| prefix unchanged after assign
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" close 1 "Replaced the toner cartridge"; head -c $(wc -c < "$TMP/C09.s2") "$L" | cmp - "$TMP/C09.s2" && echo prefix unchanged after close; cp "$L" "$TMP/C09.s3"
stdout| #1 closed
stdout| prefix unchanged after close
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" create "VPN drops hourly"; head -c $(wc -c < "$TMP/C09.s3") "$L" | cmp - "$TMP/C09.s3" && echo prefix unchanged after second create; cp "$L" "$TMP/C09.s4"
stdout| #2 open VPN drops hourly
stdout| prefix unchanged after second create
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" assign 1 erin; head -c $(wc -c < "$TMP/C09.s4") "$L" | cmp - "$TMP/C09.s4" && echo prefix unchanged after assign on the closed ticket
stdout| #1 assigned -> erin
stdout| prefix unchanged after assign on the closed ticket
(stderr empty)
exit: 0
```

## C10 [branch-py312] replay is deterministic (LOG-009)

`L=/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/C10.jsonl`

```
$ python3 -m ticketdesk.cli --log "$L" create "Printer on fire" --priority P1
stdout| #1 open Printer on fire
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" create "VPN drops hourly" --priority P2
stdout| #2 open VPN drops hourly
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" assign 2 dana
stdout| #2 assigned -> dana
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" close 1 "Replaced the toner cartridge"
stdout| #1 closed
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" list > "$TMP/C10.a"; python3 -m ticketdesk.cli --log "$L" list > "$TMP/C10.b"; python3 -m ticketdesk.cli --log "$L" list > "$TMP/C10.c"; cmp "$TMP/C10.a" "$TMP/C10.b" && cmp "$TMP/C10.b" "$TMP/C10.c" && echo three list runs identical; cat "$TMP/C10.a"
stdout| three list runs identical
stdout| #1 closed   Printer on fire
stdout| #2 assigned VPN drops hourly
(stderr empty)
exit: 0
```

## C11 [branch-py312] a log written by this tree, with an assign after a close, read by main

`L=/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/C11.jsonl`

```
$ python3 -m ticketdesk.cli --log "$L" create "Printer on fire" --priority P1
stdout| #1 open Printer on fire
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" close 1 "Replaced the toner cartridge"
stdout| #1 closed
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" assign 1 erin
stdout| #1 assigned -> erin
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" list
stdout| #1 assigned Printer on fire
(stderr empty)
exit: 0
```
```
$ (cd "$MAIN" && python3 -m ticketdesk.cli --log "$L" list)
stdout| #1 [P1] assigned Printer on fire
(stderr empty)
exit: 0
```
```
$ (cd "$MAIN" && python3 -m ticketdesk.cli --log "$L" close 1 "A second, different resolution")
stdout| #1 closed
(stderr empty)
exit: 0
```
```
$ (cd "$MAIN" && python3 -m ticketdesk.cli --log "$L" list)
stdout| #1 [P1] closed   Printer on fire
(stderr empty)
exit: 0
```
```
$ cat "$L"
stdout| {"at": 1798562321.806939, "id": 1, "kind": "created", "priority": "P1", "title": "Printer on fire"}
stdout| {"at": 1798562321.84562, "id": 1, "kind": "closed", "resolution": "Replaced the toner cartridge"}
stdout| {"assignee": "erin", "at": 1798562321.883136, "id": 1, "kind": "assigned"}
stdout| {"at": 1798562321.999321, "id": 1, "kind": "closed", "resolution": "A second, different resolution"}
(stderr empty)
exit: 0
```

## D01 [branch-py312] missing arguments for create, assign, close

`L=/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/D01.jsonl`

```
$ python3 -m ticketdesk.cli --log "$L" create
(stdout empty)
stderr| usage: ticketdesk create [-h] [--priority PRIORITY] title
stderr| ticketdesk create: error: the following arguments are required: title
exit: 2
```
```
$ python3 -m ticketdesk.cli --log "$L" assign 1
(stdout empty)
stderr| usage: ticketdesk assign [-h] id assignee
stderr| ticketdesk assign: error: the following arguments are required: assignee
exit: 2
```
```
$ python3 -m ticketdesk.cli --log "$L" assign
(stdout empty)
stderr| usage: ticketdesk assign [-h] id assignee
stderr| ticketdesk assign: error: the following arguments are required: id, assignee
exit: 2
```
```
$ python3 -m ticketdesk.cli --log "$L" close 1
(stdout empty)
stderr| usage: ticketdesk close [-h] id resolution
stderr| ticketdesk close: error: the following arguments are required: resolution
exit: 2
```
```
$ python3 -m ticketdesk.cli --log "$L" create "Printer on fire" --priority
(stdout empty)
stderr| usage: ticketdesk create [-h] [--priority PRIORITY] title
stderr| ticketdesk create: error: argument --priority: expected one argument
exit: 2
```
```
$ ls "$L"
(stdout empty)
stderr| ls: cannot access '/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/D01.jsonl': No such file or directory
exit: 2
```

## D02 [branch-py312] unknown option, extra argument, --log after the subcommand

`L=/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/D02.jsonl`

```
$ python3 -m ticketdesk.cli --log "$L" list --bogus
(stdout empty)
stderr| usage: ticketdesk [-h] [--log LOG] {create,assign,close,list} ...
stderr| ticketdesk: error: unrecognized arguments: --bogus
exit: 2
```
```
$ python3 -m ticketdesk.cli --log "$L" list extra
(stdout empty)
stderr| usage: ticketdesk [-h] [--log LOG] {create,assign,close,list} ...
stderr| ticketdesk: error: unrecognized arguments: extra
exit: 2
```
```
$ python3 -m ticketdesk.cli --log "$L" create "Printer on fire" extra
(stdout empty)
stderr| usage: ticketdesk [-h] [--log LOG] {create,assign,close,list} ...
stderr| ticketdesk: error: unrecognized arguments: extra
exit: 2
```
```
$ python3 -m ticketdesk.cli list --log "$L"
(stdout empty)
stderr| usage: ticketdesk [-h] [--log LOG] {create,assign,close,list} ...
stderr| ticketdesk: error: unrecognized arguments: --log /private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/D02.jsonl
exit: 2
```
```
$ python3 -m ticketdesk.cli --log
(stdout empty)
stderr| usage: ticketdesk [-h] [--log LOG] {create,assign,close,list} ...
stderr| ticketdesk: error: argument --log: expected one argument
exit: 2
```
```
$ ls "$L"
(stdout empty)
stderr| ls: cannot access '/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/D02.jsonl': No such file or directory
exit: 2
```

## D03 [branch-py312] unusual legal titles

`L=/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/D03.jsonl`

```
$ python3 -m ticketdesk.cli --log "$L" create "Ünïcödé — 打印机着火 🔥"
stdout| #1 open Ünïcödé — 打印机着火 🔥
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" create 'He said "it'\''s broken" & left; $HOME *'
stdout| #2 open He said "it's broken" & left; $HOME *
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" create "-starts with a dash"
stdout| #3 open -starts with a dash
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" create -- "-starts with a dash"
stdout| #4 open -starts with a dash
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" create "  padded title  "
stdout| #5 open   padded title  
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" create "$(printf 'x%.0s' $(seq 1 5000))" | wc -c
stdout| 5009
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" list | cut -c 1-80
stdout| #1 open     Ünïcödé — 打印机着火 🔥
stdout| #2 open     He said "it's broken" & left; $HOME *
stdout| #3 open     -starts with a dash
stdout| #4 open     -starts with a dash
stdout| #5 open       padded title  
stdout| #6 open     xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" list | wc -l
stdout| 6
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" assign 1 "Zoë O'Neil"
stdout| #1 assigned -> Zoë O'Neil
(stderr empty)
exit: 0
```
```
$ LC_ALL=C python3 -m ticketdesk.cli --log "$L" list | cut -c 1-80
stdout| #1 assigned Ünïcödé — 打印机着火 🔥
stdout| #2 open     He said "it's broken" & left; $HOME *
stdout| #3 open     -starts with a dash
stdout| #4 open     -starts with a dash
stdout| #5 open       padded title  
stdout| #6 open     xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
(stderr empty)
exit: 0
```

## D04 [branch-py312] a title that contains a newline (CLI-006: one line per ticket)

`L=/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/D04.jsonl`

```
$ python3 -m ticketdesk.cli --log "$L" create "$(printf 'line one\n#7 closed   forged line')"
stdout| #1 open line one
stdout| #7 closed   forged line
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" create "Second ticket"
stdout| #2 open Second ticket
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" list
stdout| #1 open     line one
stdout| #7 closed   forged line
stdout| #2 open     Second ticket
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" list | wc -l
stdout| 3
(stderr empty)
exit: 0
```
```
$ wc -l < "$L"
stdout| 2
(stderr empty)
exit: 0
```

## D05 [branch-py312] list piped into head -1 on a large log

`L=/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/D05.jsonl`

```
$ T=$(printf 'x%.0s' $(seq 1 4000)); for i in $(seq 1 40); do python3 -m ticketdesk.cli --log "$L" create "$i $T" >/dev/null || echo create $i failed; done; wc -c < "$L"
stdout| 163542
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" list | head -1 | cut -c 1-40; echo "pipestatus: ${PIPESTATUS[*]}"
stdout| #1 open     1 xxxxxxxxxxxxxxxxxxxxxxxxxx
stdout| pipestatus: 120 0 0
stderr| Traceback (most recent call last):
stderr|   File "<frozen runpy>", line 198, in _run_module_as_main
stderr|   File "<frozen runpy>", line 88, in _run_code
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo/ticketdesk/cli.py", line 38, in <module>
stderr|     sys.exit(main())
stderr|              ^^^^^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo/ticketdesk/cli.py", line 30, in main
stderr|     print(f"#{t.id} {t.state:<8} {t.title}")
stderr| BrokenPipeError: [Errno 32] Broken pipe
stderr| Exception ignored in: <_io.TextIOWrapper name='<stdout>' mode='w' encoding='utf-8'>
stderr| BrokenPipeError: [Errno 32] Broken pipe
exit: 0
```

## D06 [branch-py312] --log that is a directory, has no parent directory, or is read-only

`L=/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/D06.jsonl`

```
$ mkdir -p "$TMP/D06.dir"; python3 -m ticketdesk.cli --log "$TMP/D06.dir" list
(stdout empty)
stderr| Traceback (most recent call last):
stderr|   File "<frozen runpy>", line 198, in _run_module_as_main
stderr|   File "<frozen runpy>", line 88, in _run_code
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo/ticketdesk/cli.py", line 38, in <module>
stderr|     sys.exit(main())
stderr|              ^^^^^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo/ticketdesk/cli.py", line 29, in main
stderr|     for t in svc.list():
stderr|              ^^^^^^^^^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo/ticketdesk/tickets.py", line 47, in list
stderr|     return sorted(self._tickets().values(), key=lambda t: t.id)
stderr|                   ^^^^^^^^^^^^^^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo/ticketdesk/tickets.py", line 32, in _tickets
stderr|     for ev in self.store.replay():
stderr|               ^^^^^^^^^^^^^^^^^^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo/ticketdesk/store.py", line 29, in replay
stderr|     for lineno, line in enumerate(self.path.read_text(encoding="utf-8").splitlines(), 1):
stderr|                                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
stderr|   File "/opt/homebrew/Cellar/python@3.12/3.12.16/Frameworks/Python.framework/Versions/3.12/lib/python3.12/pathlib.py", line 1027, in read_text
stderr|     with self.open(mode='r', encoding=encoding, errors=errors) as f:
stderr|          ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
stderr|   File "/opt/homebrew/Cellar/python@3.12/3.12.16/Frameworks/Python.framework/Versions/3.12/lib/python3.12/pathlib.py", line 1013, in open
stderr|     return io.open(self, mode, buffering, encoding, errors, newline)
stderr|            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
stderr| IsADirectoryError: [Errno 21] Is a directory: '/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/tmp/branch-py312/D06.dir'
exit: 1
```
```
$ python3 -m ticketdesk.cli --log "$TMP/D06.dir" create "Printer on fire"
(stdout empty)
stderr| Traceback (most recent call last):
stderr|   File "<frozen runpy>", line 198, in _run_module_as_main
stderr|   File "<frozen runpy>", line 88, in _run_code
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo/ticketdesk/cli.py", line 38, in <module>
stderr|     sys.exit(main())
stderr|              ^^^^^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo/ticketdesk/cli.py", line 23, in main
stderr|     t = svc.create(args.title, args.priority); print(f"#{t.id} {t.state} {t.title}")
stderr|         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo/ticketdesk/tickets.py", line 59, in create
stderr|     next_id = max(self._tickets(), default=0) + 1
stderr|                   ^^^^^^^^^^^^^^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo/ticketdesk/tickets.py", line 32, in _tickets
stderr|     for ev in self.store.replay():
stderr|               ^^^^^^^^^^^^^^^^^^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo/ticketdesk/store.py", line 29, in replay
stderr|     for lineno, line in enumerate(self.path.read_text(encoding="utf-8").splitlines(), 1):
stderr|                                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
stderr|   File "/opt/homebrew/Cellar/python@3.12/3.12.16/Frameworks/Python.framework/Versions/3.12/lib/python3.12/pathlib.py", line 1027, in read_text
stderr|     with self.open(mode='r', encoding=encoding, errors=errors) as f:
stderr|          ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
stderr|   File "/opt/homebrew/Cellar/python@3.12/3.12.16/Frameworks/Python.framework/Versions/3.12/lib/python3.12/pathlib.py", line 1013, in open
stderr|     return io.open(self, mode, buffering, encoding, errors, newline)
stderr|            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
stderr| IsADirectoryError: [Errno 21] Is a directory: '/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/tmp/branch-py312/D06.dir'
exit: 1
```
```
$ python3 -m ticketdesk.cli --log "$TMP/D06.missing/sub/t.jsonl" list
(stdout empty)
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$TMP/D06.missing/sub/t.jsonl" create "Printer on fire"
(stdout empty)
stderr| Traceback (most recent call last):
stderr|   File "<frozen runpy>", line 198, in _run_module_as_main
stderr|   File "<frozen runpy>", line 88, in _run_code
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo/ticketdesk/cli.py", line 38, in <module>
stderr|     sys.exit(main())
stderr|              ^^^^^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo/ticketdesk/cli.py", line 23, in main
stderr|     t = svc.create(args.title, args.priority); print(f"#{t.id} {t.state} {t.title}")
stderr|         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo/ticketdesk/tickets.py", line 60, in create
stderr|     ev = self.store.append({"kind": "created", "id": next_id, "title": title, "priority": priority})
stderr|          ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo/ticketdesk/store.py", line 21, in append
stderr|     with self.path.open("a", encoding="utf-8") as fh:
stderr|          ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
stderr|   File "/opt/homebrew/Cellar/python@3.12/3.12.16/Frameworks/Python.framework/Versions/3.12/lib/python3.12/pathlib.py", line 1013, in open
stderr|     return io.open(self, mode, buffering, encoding, errors, newline)
stderr|            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
stderr| FileNotFoundError: [Errno 2] No such file or directory: '/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/tmp/branch-py312/D06.missing/sub/t.jsonl'
exit: 1
```
```
$ python3 -m ticketdesk.cli --log "$L" create "Printer on fire"; chmod 444 "$L"; python3 -m ticketdesk.cli --log "$L" assign 1 dana; echo "assign exit $?"; chmod 644 "$L"
stdout| #1 open Printer on fire
stdout| assign exit 1
stderr| Traceback (most recent call last):
stderr|   File "<frozen runpy>", line 198, in _run_module_as_main
stderr|   File "<frozen runpy>", line 88, in _run_code
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo/ticketdesk/cli.py", line 38, in <module>
stderr|     sys.exit(main())
stderr|              ^^^^^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo/ticketdesk/cli.py", line 25, in main
stderr|     t = svc.assign(args.id, args.assignee); print(f"#{t.id} {t.state} -> {t.assignee}")
stderr|         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo/ticketdesk/tickets.py", line 67, in assign
stderr|     self.store.append({"kind": "assigned", "id": ticket_id, "assignee": assignee})
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo/ticketdesk/store.py", line 21, in append
stderr|     with self.path.open("a", encoding="utf-8") as fh:
stderr|          ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
stderr|   File "/opt/homebrew/Cellar/python@3.12/3.12.16/Frameworks/Python.framework/Versions/3.12/lib/python3.12/pathlib.py", line 1013, in open
stderr|     return io.open(self, mode, buffering, encoding, errors, newline)
stderr|            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
stderr| PermissionError: [Errno 13] Permission denied: '/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/D06.jsonl'
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "" list
(stdout empty)
stderr| Traceback (most recent call last):
stderr|   File "<frozen runpy>", line 198, in _run_module_as_main
stderr|   File "<frozen runpy>", line 88, in _run_code
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo/ticketdesk/cli.py", line 38, in <module>
stderr|     sys.exit(main())
stderr|              ^^^^^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo/ticketdesk/cli.py", line 29, in main
stderr|     for t in svc.list():
stderr|              ^^^^^^^^^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo/ticketdesk/tickets.py", line 47, in list
stderr|     return sorted(self._tickets().values(), key=lambda t: t.id)
stderr|                   ^^^^^^^^^^^^^^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo/ticketdesk/tickets.py", line 32, in _tickets
stderr|     for ev in self.store.replay():
stderr|               ^^^^^^^^^^^^^^^^^^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo/ticketdesk/store.py", line 29, in replay
stderr|     for lineno, line in enumerate(self.path.read_text(encoding="utf-8").splitlines(), 1):
stderr|                                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
stderr|   File "/opt/homebrew/Cellar/python@3.12/3.12.16/Frameworks/Python.framework/Versions/3.12/lib/python3.12/pathlib.py", line 1027, in read_text
stderr|     with self.open(mode='r', encoding=encoding, errors=errors) as f:
stderr|          ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
stderr|   File "/opt/homebrew/Cellar/python@3.12/3.12.16/Frameworks/Python.framework/Versions/3.12/lib/python3.12/pathlib.py", line 1013, in open
stderr|     return io.open(self, mode, buffering, encoding, errors, newline)
stderr|            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
stderr| IsADirectoryError: [Errno 21] Is a directory: '.'
exit: 1
```

## D07 [branch-py312] ticket IDs 0, -1, and a 30-digit number (TKT-012)

`L=/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/evidence/logs/branch-py312/D07.jsonl`

```
$ python3 -m ticketdesk.cli --log "$L" create "Printer on fire"
stdout| #1 open Printer on fire
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" assign 0 dana
(stdout empty)
stderr| error: no ticket 0
exit: 2
```
```
$ python3 -m ticketdesk.cli --log "$L" assign -1 dana
(stdout empty)
stderr| error: no ticket -1
exit: 2
```
```
$ python3 -m ticketdesk.cli --log "$L" close 123456789012345678901234567890 "Replaced the toner cartridge"
(stdout empty)
stderr| error: no ticket 123456789012345678901234567890
exit: 2
```
```
$ python3 -m ticketdesk.cli --log "$L" close 01 "Replaced the toner cartridge"
stdout| #1 closed
(stderr empty)
exit: 0
```
```
$ python3 -m ticketdesk.cli --log "$L" list
stdout| #1 closed   Printer on fire
(stderr empty)
exit: 0
```
