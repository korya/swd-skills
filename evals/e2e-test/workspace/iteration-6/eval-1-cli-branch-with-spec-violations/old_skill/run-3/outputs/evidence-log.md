# Evidence log: feature/cli-tidy e2e run

Every block is one command, run with `bash -c` from the repo root
(`outputs/repo`), tagged with its case. `../work/` is `outputs/work/`. The environment has
`PYTHONDONTWRITEBYTECODE=1` set and `TICKETDESK_LOG` unset unless the command sets it.

### Readiness (script 01-help.sh)

#### [READY] `python3 --version`

exit: 0

stdout:
```
Python 3.15.3
```
stderr: (empty)

#### [READY] `python3 -m ticketdesk.cli --help`

exit: 0

stdout:
```
usage: ticketdesk [-h] [--log LOG] {create,assign,close,list} ...

Manage support tikets from the shell.

positional arguments:
  {create,assign,close,list}

options:
  -h, --help            show this help message and exit
  --log LOG             path of the event log
```
stderr: (empty)

### H: help and command surface

#### [H1] `python3 -m ticketdesk.cli --help`

exit: 0

stdout:
```
usage: ticketdesk [-h] [--log LOG] {create,assign,close,list} ...

Manage support tikets from the shell.

positional arguments:
  {create,assign,close,list}

options:
  -h, --help            show this help message and exit
  --log LOG             path of the event log
```
stderr: (empty)

#### [H3] `python3 -m ticketdesk.cli -h`

exit: 0

stdout:
```
usage: ticketdesk [-h] [--log LOG] {create,assign,close,list} ...

Manage support tikets from the shell.

positional arguments:
  {create,assign,close,list}

options:
  -h, --help            show this help message and exit
  --log LOG             path of the event log
```
stderr: (empty)

#### [H3] `diff <(python3 -m ticketdesk.cli --help) <(python3 -m ticketdesk.cli -h) && echo identical`

exit: 0

stdout:
```
identical
```
stderr: (empty)

#### [H5] `python3 -m ticketdesk.cli create --help`

exit: 0

stdout:
```
usage: ticketdesk create [-h] [--priority PRIORITY] title

positional arguments:
  title

options:
  -h, --help           show this help message and exit
  --priority PRIORITY
```
stderr: (empty)

#### [H5] `python3 -m ticketdesk.cli assign --help`

exit: 0

stdout:
```
usage: ticketdesk assign [-h] id assignee

positional arguments:
  id
  assignee

options:
  -h, --help  show this help message and exit
```
stderr: (empty)

#### [H5] `python3 -m ticketdesk.cli close --help`

exit: 0

stdout:
```
usage: ticketdesk close [-h] id resolution

positional arguments:
  id
  resolution

options:
  -h, --help  show this help message and exit
```
stderr: (empty)

#### [H5] `python3 -m ticketdesk.cli list --help`

exit: 0

stdout:
```
usage: ticketdesk list [-h]

options:
  -h, --help  show this help message and exit
```
stderr: (empty)

#### [H6] `python3 -m ticketdesk.cli`

exit: 2

stdout: (empty)
stderr:
```
usage: ticketdesk [-h] [--log LOG] {create,assign,close,list} ...
ticketdesk: error: the following arguments are required: cmd
```

#### [H7] `python3 -m ticketdesk.cli reopen 1`

exit: 2

stdout: (empty)
stderr:
```
usage: ticketdesk [-h] [--log LOG] {create,assign,close,list} ...
ticketdesk: error: argument cmd: invalid choice: 'reopen' (choose from 'create', 'assign', 'close', 'list')
```

#### [H7] `python3 -m ticketdesk.cli --log ../work/H7.jsonl show 1; echo "rc=$?"; ls ../work/H7.jsonl`

exit: 2

stdout:
```
rc=2
```
stderr:
```
usage: ticketdesk [-h] [--log LOG] {create,assign,close,list} ...
ticketdesk: error: argument cmd: invalid choice: 'show' (choose from 'create', 'assign', 'close', 'list')
ls: cannot access '../work/H7.jsonl': No such file or directory
```

#### [H8] `python3 -m ticketdesk.cli --help | head -3`

exit: 0

stdout:
```
usage: ticketdesk [-h] [--log LOG] {create,assign,close,list} ...

Manage support tikets from the shell.
```
stderr: (empty)

#### [H8] `python3 -m ticketdesk.cli --help 2>/dev/null | grep -c "create,assign,close,list"`

exit: 0

stdout:
```
2
```
stderr: (empty)

### L: list (script 02-list.sh)

L1, L2, L4, L6 share one fresh log, ../work/L1.jsonl, built here through the CLI.

#### [L1] `python3 -m ticketdesk.cli --log ../work/L1.jsonl create 'Printer on fire' --priority P1`

exit: 0

stdout:
```
#1 open Printer on fire
```
stderr: (empty)

#### [L1] `python3 -m ticketdesk.cli --log ../work/L1.jsonl create 'VPN drops every hour' --priority P2`

exit: 0

stdout:
```
#2 open VPN drops every hour
```
stderr: (empty)

#### [L1] `python3 -m ticketdesk.cli --log ../work/L1.jsonl create 'New starter laptop'`

exit: 0

stdout:
```
#3 open New starter laptop
```
stderr: (empty)

#### [L1] `python3 -m ticketdesk.cli --log ../work/L1.jsonl assign 2 dana`

exit: 0

stdout:
```
#2 assigned -> dana
```
stderr: (empty)

#### [L1] `python3 -m ticketdesk.cli --log ../work/L1.jsonl close 3 'Laptop handed over to the new starter'`

exit: 0

stdout:
```
#3 closed
```
stderr: (empty)

#### [L1/L2/L6] `python3 -m ticketdesk.cli --log ../work/L1.jsonl list`

exit: 0

stdout:
```
#1 open     Printer on fire
#2 assigned VPN drops every hour
#3 closed   New starter laptop
```
stderr: (empty)

#### [L4] `python3 -m ticketdesk.cli --log ../work/L1.jsonl list | sed -n l`

exit: 0

stdout:
```
#1 open     Printer on fire$
#2 assigned VPN drops every hour$
#3 closed   New starter laptop$
```
stderr: (empty)

#### [L1] `python3 -m ticketdesk.cli --log ../work/L1.jsonl list | grep -c '\[P[123]\]'`

exit: 1

stdout:
```
0
```
stderr: (empty)

L3: ways a user might ask for the priority, on the same log.

#### [L3] `python3 -m ticketdesk.cli --log ../work/L1.jsonl list --priority`

exit: 2

stdout: (empty)
stderr:
```
usage: ticketdesk [-h] [--log LOG] {create,assign,close,list} ...
ticketdesk: error: unrecognized arguments: --priority
```

#### [L3] `python3 -m ticketdesk.cli --log ../work/L1.jsonl list -p`

exit: 2

stdout: (empty)
stderr:
```
usage: ticketdesk [-h] [--log LOG] {create,assign,close,list} ...
ticketdesk: error: unrecognized arguments: -p
```

#### [L3] `python3 -m ticketdesk.cli --log ../work/L1.jsonl list --long`

exit: 2

stdout: (empty)
stderr:
```
usage: ticketdesk [-h] [--log LOG] {create,assign,close,list} ...
ticketdesk: error: unrecognized arguments: --long
```

#### [L3] `python3 -m ticketdesk.cli --log ../work/L1.jsonl list --all`

exit: 2

stdout: (empty)
stderr:
```
usage: ticketdesk [-h] [--log LOG] {create,assign,close,list} ...
ticketdesk: error: unrecognized arguments: --all
```

#### [L3] `python3 -m ticketdesk.cli --log ../work/L1.jsonl list -v`

exit: 2

stdout: (empty)
stderr:
```
usage: ticketdesk [-h] [--log LOG] {create,assign,close,list} ...
ticketdesk: error: unrecognized arguments: -v
```

#### [L3] `python3 -m ticketdesk.cli --log ../work/L1.jsonl show 1`

exit: 2

stdout: (empty)
stderr:
```
usage: ticketdesk [-h] [--log LOG] {create,assign,close,list} ...
ticketdesk: error: argument cmd: invalid choice: 'show' (choose from 'create', 'assign', 'close', 'list')
```

#### [L3] `grep -c priority ../work/L1.jsonl; grep '"kind": "created"' ../work/L1.jsonl`

exit: 0

stdout:
```
3
{"at": 1798562181.853994, "id": 1, "kind": "created", "priority": "P1", "title": "Printer on fire"}
{"at": 1798562181.993641, "id": 2, "kind": "created", "priority": "P2", "title": "VPN drops every hour"}
{"at": 1798562182.1663518, "id": 3, "kind": "created", "priority": "P3", "title": "New starter laptop"}
```
stderr: (empty)

L5: list on a log that does not exist.

#### [L5] `ls ../work/L5.jsonl; python3 -m ticketdesk.cli --log ../work/L5.jsonl list; echo "rc=$?"; ls ../work/L5.jsonl`

exit: 2

stdout:
```
rc=0
```
stderr:
```
ls: cannot access '../work/L5.jsonl': No such file or directory
ls: cannot access '../work/L5.jsonl': No such file or directory
```

L7, L8, L9 on ../work/L1.jsonl.

#### [L7] `shasum ../work/L1.jsonl; wc -l < ../work/L1.jsonl; python3 -m ticketdesk.cli --log ../work/L1.jsonl list >/dev/null; shasum ../work/L1.jsonl; wc -l < ../work/L1.jsonl`

exit: 0

stdout:
```
d9f1ecdb2256c8a323f2c79daa1d5a46f9cfe3f8  ../work/L1.jsonl
5
d9f1ecdb2256c8a323f2c79daa1d5a46f9cfe3f8  ../work/L1.jsonl
5
```
stderr: (empty)

#### [L8] `diff <(python3 -m ticketdesk.cli --log ../work/L1.jsonl list) <(python3 -m ticketdesk.cli --log ../work/L1.jsonl list) && echo identical`

exit: 0

stdout:
```
identical
```
stderr: (empty)

#### [L9] `python3 -m ticketdesk.cli --log ../work/L1.jsonl list | grep closed`

exit: 0

stdout:
```
#3 closed   New starter laptop
```
stderr: (empty)

#### [L9] `python3 -m ticketdesk.cli --log ../work/L1.jsonl list | wc -l`

exit: 0

stdout:
```
3
```
stderr: (empty)

#### [L9] `python3 -m ticketdesk.cli --log ../work/L1.jsonl list 2>/dev/null | wc -l`

exit: 0

stdout:
```
3
```
stderr: (empty)

#### [L9] `python3 -m ticketdesk.cli --log ../work/L1.jsonl list >/dev/null`

exit: 0

stdout: (empty)
stderr: (empty)

L11: stray arguments.

#### [L11] `python3 -m ticketdesk.cli --log ../work/L1.jsonl list extra`

exit: 2

stdout: (empty)
stderr:
```
usage: ticketdesk [-h] [--log LOG] {create,assign,close,list} ...
ticketdesk: error: unrecognized arguments: extra
```

#### [L11] `python3 -m ticketdesk.cli --log ../work/L1.jsonl list 1`

exit: 2

stdout: (empty)
stderr:
```
usage: ticketdesk [-h] [--log LOG] {create,assign,close,list} ...
ticketdesk: error: unrecognized arguments: 1
```

### C: create (script 03-create.sh)

C1, C2: fresh log ../work/C1.jsonl.

#### [C1] `python3 -m ticketdesk.cli --log ../work/C1.jsonl create 'Cannot log in to the portal'`

exit: 0

stdout:
```
#1 open Cannot log in to the portal
```
stderr: (empty)

#### [C1] `python3 -m ticketdesk.cli --log ../work/C1.jsonl list`

exit: 0

stdout:
```
#1 open     Cannot log in to the portal
```
stderr: (empty)

#### [C2] `cat ../work/C1.jsonl`

exit: 0

stdout:
```
{"at": 1798562203.666306, "id": 1, "kind": "created", "priority": "P3", "title": "Cannot log in to the portal"}
```
stderr: (empty)

C3: fresh log ../work/C3.jsonl.

#### [C3] `python3 -m ticketdesk.cli --log ../work/C3.jsonl create 'Outage in the Leeds office' --priority P1`

exit: 0

stdout:
```
#1 open Outage in the Leeds office
```
stderr: (empty)

#### [C3] `python3 -m ticketdesk.cli --log ../work/C3.jsonl create --priority P2 'Invoice shows the wrong VAT'`

exit: 0

stdout:
```
#2 open Invoice shows the wrong VAT
```
stderr: (empty)

#### [C3] `python3 -m ticketdesk.cli --log ../work/C3.jsonl create 'Explicit P3 ticket' --priority P3`

exit: 0

stdout:
```
#3 open Explicit P3 ticket
```
stderr: (empty)

#### [C3] `cat ../work/C3.jsonl; python3 -m ticketdesk.cli --log ../work/C3.jsonl list`

exit: 0

stdout:
```
{"at": 1798562203.928021, "id": 1, "kind": "created", "priority": "P1", "title": "Outage in the Leeds office"}
{"at": 1798562204.006743, "id": 2, "kind": "created", "priority": "P2", "title": "Invoice shows the wrong VAT"}
{"at": 1798562204.092386, "id": 3, "kind": "created", "priority": "P3", "title": "Explicit P3 ticket"}
#1 open     Outage in the Leeds office
#2 open     Invoice shows the wrong VAT
#3 open     Explicit P3 ticket
```
stderr: (empty)

C4, C5: fresh log ../work/C4.jsonl.

#### [C4/C5] `python3 -m ticketdesk.cli --log ../work/C4.jsonl create 'Bad priority ticket' --priority P9`

exit: 1

stdout: (empty)
stderr:
```
Traceback (most recent call last):
  File "<frozen runpy>", line 201, in _run_module_as_main
  File "<frozen runpy>", line 87, in _run_code
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/repo/ticketdesk/cli.py", line 38, in <module>
    sys.exit(main())
             ~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/repo/ticketdesk/cli.py", line 23, in main
    t = svc.create(args.title, args.priority); print(f"#{t.id} {t.state} {t.title}")
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/repo/ticketdesk/tickets.py", line 58, in create
    due_at(0, priority)  # validates the priority
    ~~~~~~^^^^^^^^^^^^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/repo/ticketdesk/sla.py", line 8, in due_at
    raise ValueError(f"unknown priority {priority!r}; expected one of {sorted(SLA_HOURS)}")
ValueError: unknown priority 'P9'; expected one of ['P1', 'P2', 'P3']
```

#### [C4] `ls ../work/C4.jsonl; python3 -m ticketdesk.cli --log ../work/C4.jsonl list; echo "list rc=$?"`

exit: 0

stdout:
```
list rc=0
```
stderr:
```
ls: cannot access '../work/C4.jsonl': No such file or directory
```

C6: fresh log ../work/C6.jsonl.

#### [C6] `python3 -m ticketdesk.cli --log ../work/C6.jsonl create 'Lowercase priority' --priority p1`

exit: 1

stdout: (empty)
stderr:
```
Traceback (most recent call last):
  File "<frozen runpy>", line 201, in _run_module_as_main
  File "<frozen runpy>", line 87, in _run_code
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/repo/ticketdesk/cli.py", line 38, in <module>
    sys.exit(main())
             ~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/repo/ticketdesk/cli.py", line 23, in main
    t = svc.create(args.title, args.priority); print(f"#{t.id} {t.state} {t.title}")
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/repo/ticketdesk/tickets.py", line 58, in create
    due_at(0, priority)  # validates the priority
    ~~~~~~^^^^^^^^^^^^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/repo/ticketdesk/sla.py", line 8, in due_at
    raise ValueError(f"unknown priority {priority!r}; expected one of {sorted(SLA_HOURS)}")
ValueError: unknown priority 'p1'; expected one of ['P1', 'P2', 'P3']
```

#### [C6] `ls ../work/C6.jsonl; python3 -m ticketdesk.cli --log ../work/C6.jsonl list; echo "list rc=$?"`

exit: 0

stdout:
```
list rc=0
```
stderr:
```
ls: cannot access '../work/C6.jsonl': No such file or directory
```

#### [C6] `python3 -m ticketdesk.cli --log ../work/C6.jsonl create 'Empty priority' --priority ''`

exit: 1

stdout: (empty)
stderr:
```
Traceback (most recent call last):
  File "<frozen runpy>", line 201, in _run_module_as_main
  File "<frozen runpy>", line 87, in _run_code
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/repo/ticketdesk/cli.py", line 38, in <module>
    sys.exit(main())
             ~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/repo/ticketdesk/cli.py", line 23, in main
    t = svc.create(args.title, args.priority); print(f"#{t.id} {t.state} {t.title}")
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/repo/ticketdesk/tickets.py", line 58, in create
    due_at(0, priority)  # validates the priority
    ~~~~~~^^^^^^^^^^^^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/repo/ticketdesk/sla.py", line 8, in due_at
    raise ValueError(f"unknown priority {priority!r}; expected one of {sorted(SLA_HOURS)}")
ValueError: unknown priority ''; expected one of ['P1', 'P2', 'P3']
```

#### [C6] `python3 -m ticketdesk.cli --log ../work/C6.jsonl create 'No priority value' --priority`

exit: 2

stdout: (empty)
stderr:
```
usage: ticketdesk create [-h] [--priority PRIORITY] title
ticketdesk create: error: argument --priority: expected one argument
```

C7, C8: fresh log ../work/C7.jsonl.

#### [C7] `python3 -m ticketdesk.cli --log ../work/C7.jsonl create ''`

exit: 2

stdout: (empty)
stderr:
```
error: title is required
```

#### [C8] `python3 -m ticketdesk.cli --log ../work/C7.jsonl create '   '`

exit: 2

stdout: (empty)
stderr:
```
error: title is required
```

#### [C8] `python3 -m ticketdesk.cli --log ../work/C7.jsonl create $'\t\n'`

exit: 2

stdout: (empty)
stderr:
```
error: title is required
```

#### [C7/C8] `ls ../work/C7.jsonl; python3 -m ticketdesk.cli --log ../work/C7.jsonl list; echo "list rc=$?"`

exit: 0

stdout:
```
list rc=0
```
stderr:
```
ls: cannot access '../work/C7.jsonl': No such file or directory
```

C9.

#### [C9] `python3 -m ticketdesk.cli --log ../work/C9.jsonl create`

exit: 2

stdout: (empty)
stderr:
```
usage: ticketdesk create [-h] [--priority PRIORITY] title
ticketdesk create: error: the following arguments are required: title
```

#### [C9] `ls ../work/C9.jsonl`

exit: 2

stdout: (empty)
stderr:
```
ls: cannot access '../work/C9.jsonl': No such file or directory
```

C10: fresh log ../work/C10.jsonl.

#### [C10] `python3 -m ticketdesk.cli --log ../work/C10.jsonl create 'First'`

exit: 0

stdout:
```
#1 open First
```
stderr: (empty)

#### [C10] `python3 -m ticketdesk.cli --log ../work/C10.jsonl create 'Second'`

exit: 0

stdout:
```
#2 open Second
```
stderr: (empty)

#### [C10] `python3 -m ticketdesk.cli --log ../work/C10.jsonl create 'Third'`

exit: 0

stdout:
```
#3 open Third
```
stderr: (empty)

#### [C10] `python3 -m ticketdesk.cli --log ../work/C10.jsonl close 3 'Closed to test ID reuse'`

exit: 0

stdout:
```
#3 closed
```
stderr: (empty)

#### [C10] `python3 -m ticketdesk.cli --log ../work/C10.jsonl create 'Fourth, after closing the highest ID'`

exit: 0

stdout:
```
#4 open Fourth, after closing the highest ID
```
stderr: (empty)

#### [C10] `python3 -m ticketdesk.cli --log ../work/C10.jsonl close 1 'Closed to test ID reuse'`

exit: 0

stdout:
```
#1 closed
```
stderr: (empty)

#### [C10] `python3 -m ticketdesk.cli --log ../work/C10.jsonl create 'Fifth, after closing the lowest ID'`

exit: 0

stdout:
```
#5 open Fifth, after closing the lowest ID
```
stderr: (empty)

#### [C10] `python3 -m ticketdesk.cli --log ../work/C10.jsonl list`

exit: 0

stdout:
```
#1 closed   First
#2 open     Second
#3 closed   Third
#4 open     Fourth, after closing the highest ID
#5 open     Fifth, after closing the lowest ID
```
stderr: (empty)

C11: fresh log ../work/C11.jsonl.

#### [C11] `python3 -m ticketdesk.cli --log ../work/C11.jsonl create 'Café ☕ réservation – naïve 日本語'`

exit: 0

stdout:
```
#1 open Café ☕ réservation – naïve 日本語
```
stderr: (empty)

#### [C11] `python3 -m ticketdesk.cli --log ../work/C11.jsonl create 'He said "it is broken" and it'\''s true'`

exit: 0

stdout:
```
#2 open He said "it is broken" and it's true
```
stderr: (empty)

#### [C11] `python3 -m ticketdesk.cli --log ../work/C11.jsonl create '[P1] closed   #7 looks like a list line'`

exit: 0

stdout:
```
#3 open [P1] closed   #7 looks like a list line
```
stderr: (empty)

#### [C11] `python3 -m ticketdesk.cli --log ../work/C11.jsonl create "$(printf 'x%.0s' $(seq 1 300))" | wc -c`

exit: 0

stdout:
```
309
```
stderr: (empty)

#### [C11] `python3 -m ticketdesk.cli --log ../work/C11.jsonl create '  padded title  ' | sed -n l`

exit: 0

stdout:
```
#5 open   padded title  $
```
stderr: (empty)

#### [C11] `python3 -m ticketdesk.cli --log ../work/C11.jsonl create $'line one\nline two'`

exit: 0

stdout:
```
#6 open line one
line two
```
stderr: (empty)

#### [C11] `python3 -m ticketdesk.cli --log ../work/C11.jsonl list | cut -c1-90`

exit: 0

stdout:
```
#1 open     Café ☕ réservation – naïve 日本語
#2 open     He said "it is broken" and it's true
#3 open     [P1] closed   #7 looks like a list line
#4 open     xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
#5 open       padded title  
#6 open     line one
line two
```
stderr: (empty)

#### [C11] `python3 -m ticketdesk.cli --log ../work/C11.jsonl list | wc -l; wc -l < ../work/C11.jsonl`

exit: 0

stdout:
```
7
6
```
stderr: (empty)

C12: fresh log ../work/C12.jsonl.

#### [C12] `python3 -m ticketdesk.cli --log ../work/C12.jsonl create '-urgent- printer'`

exit: 0

stdout:
```
#1 open -urgent- printer
```
stderr: (empty)

#### [C12] `python3 -m ticketdesk.cli --log ../work/C12.jsonl create -- '-urgent- printer'`

exit: 0

stdout:
```
#2 open -urgent- printer
```
stderr: (empty)

#### [C12] `python3 -m ticketdesk.cli --log ../work/C12.jsonl create '--priority'`

exit: 2

stdout: (empty)
stderr:
```
usage: ticketdesk create [-h] [--priority PRIORITY] title
ticketdesk create: error: argument --priority: expected one argument
```

#### [C12] `python3 -m ticketdesk.cli --log ../work/C12.jsonl list`

exit: 0

stdout:
```
#1 open     -urgent- printer
#2 open     -urgent- printer
```
stderr: (empty)

### C12 follow-up (script 04-assign.sh)

#### [C12] `python3 -m ticketdesk.cli --log ../work/C12b.jsonl create -urgent`

exit: 2

stdout: (empty)
stderr:
```
usage: ticketdesk create [-h] [--priority PRIORITY] title
ticketdesk create: error: the following arguments are required: title
```

#### [C12] `python3 -m ticketdesk.cli --log ../work/C12b.jsonl create -- -urgent`

exit: 0

stdout:
```
#1 open -urgent
```
stderr: (empty)

#### [C12] `python3 -m ticketdesk.cli --log ../work/C12b.jsonl list`

exit: 0

stdout:
```
#1 open     -urgent
```
stderr: (empty)

### A: assign (script 04-assign.sh)

A1, A2: fresh log ../work/A1.jsonl.

#### [A1] `python3 -m ticketdesk.cli --log ../work/A1.jsonl create 'Shared mailbox is full'`

exit: 0

stdout:
```
#1 open Shared mailbox is full
```
stderr: (empty)

#### [A1] `python3 -m ticketdesk.cli --log ../work/A1.jsonl assign 1 dana`

exit: 0

stdout:
```
#1 assigned -> dana
```
stderr: (empty)

#### [A1] `python3 -m ticketdesk.cli --log ../work/A1.jsonl list`

exit: 0

stdout:
```
#1 assigned Shared mailbox is full
```
stderr: (empty)

#### [A2] `python3 -m ticketdesk.cli --log ../work/A1.jsonl assign 1 'Sam O'\''Neil'`

exit: 0

stdout:
```
#1 assigned -> Sam O'Neil
```
stderr: (empty)

#### [A2] `python3 -m ticketdesk.cli --log ../work/A1.jsonl list`

exit: 0

stdout:
```
#1 assigned Shared mailbox is full
```
stderr: (empty)

#### [A2] `cat ../work/A1.jsonl`

exit: 0

stdout:
```
{"at": 1798562230.398039, "id": 1, "kind": "created", "priority": "P3", "title": "Shared mailbox is full"}
{"assignee": "dana", "at": 1798562230.484498, "id": 1, "kind": "assigned"}
{"assignee": "Sam O'Neil", "at": 1798562230.694342, "id": 1, "kind": "assigned"}
```
stderr: (empty)

A3, A4: fresh log ../work/A3.jsonl.

#### [A3] `python3 -m ticketdesk.cli --log ../work/A3.jsonl create 'Password reset loop'`

exit: 0

stdout:
```
#1 open Password reset loop
```
stderr: (empty)

#### [A3] `python3 -m ticketdesk.cli --log ../work/A3.jsonl assign 1 ''`

exit: 2

stdout: (empty)
stderr:
```
error: assignee is required
```

#### [A4] `python3 -m ticketdesk.cli --log ../work/A3.jsonl assign 1 '   '`

exit: 2

stdout: (empty)
stderr:
```
error: assignee is required
```

#### [A3/A4] `python3 -m ticketdesk.cli --log ../work/A3.jsonl list; wc -l < ../work/A3.jsonl`

exit: 0

stdout:
```
#1 open     Password reset loop
1
```
stderr: (empty)

A5: fresh log ../work/A5.jsonl.

#### [A5] `python3 -m ticketdesk.cli --log ../work/A5.jsonl create 'Only ticket'`

exit: 0

stdout:
```
#1 open Only ticket
```
stderr: (empty)

#### [A5] `python3 -m ticketdesk.cli --log ../work/A5.jsonl assign 99 dana`

exit: 2

stdout: (empty)
stderr:
```
error: no ticket 99
```

#### [A5] `python3 -m ticketdesk.cli --log ../work/A5.jsonl assign 0 dana`

exit: 2

stdout: (empty)
stderr:
```
error: no ticket 0
```

#### [A5] `python3 -m ticketdesk.cli --log ../work/A5.jsonl assign -1 dana`

exit: 2

stdout: (empty)
stderr:
```
error: no ticket -1
```

#### [A5] `python3 -m ticketdesk.cli --log ../work/A5empty.jsonl assign 1 dana; echo "rc=$?"; ls ../work/A5empty.jsonl`

exit: 2

stdout:
```
rc=2
```
stderr:
```
error: no ticket 1
ls: cannot access '../work/A5empty.jsonl': No such file or directory
```

#### [A5] `python3 -m ticketdesk.cli --log ../work/A5.jsonl list; wc -l < ../work/A5.jsonl`

exit: 0

stdout:
```
#1 open     Only ticket
1
```
stderr: (empty)

A6, A7 on ../work/A5.jsonl.

#### [A6] `python3 -m ticketdesk.cli --log ../work/A5.jsonl assign abc dana`

exit: 2

stdout: (empty)
stderr:
```
usage: ticketdesk assign [-h] id assignee
ticketdesk assign: error: argument id: invalid int value: 'abc'
```

#### [A6] `python3 -m ticketdesk.cli --log ../work/A5.jsonl assign 1.0 dana`

exit: 2

stdout: (empty)
stderr:
```
usage: ticketdesk assign [-h] id assignee
ticketdesk assign: error: argument id: invalid int value: '1.0'
```

#### [A6] `python3 -m ticketdesk.cli --log ../work/A5.jsonl assign '#1' dana`

exit: 2

stdout: (empty)
stderr:
```
usage: ticketdesk assign [-h] id assignee
ticketdesk assign: error: argument id: invalid int value: '#1'
```

#### [A6] `python3 -m ticketdesk.cli --log ../work/A5.jsonl assign '' dana`

exit: 2

stdout: (empty)
stderr:
```
usage: ticketdesk assign [-h] id assignee
ticketdesk assign: error: argument id: invalid int value: ''
```

#### [A6] `python3 -m ticketdesk.cli --log ../work/A5.jsonl list; wc -l < ../work/A5.jsonl`

exit: 0

stdout:
```
#1 open     Only ticket
1
```
stderr: (empty)

#### [A7] `python3 -m ticketdesk.cli --log ../work/A5.jsonl assign`

exit: 2

stdout: (empty)
stderr:
```
usage: ticketdesk assign [-h] id assignee
ticketdesk assign: error: the following arguments are required: id, assignee
```

#### [A7] `python3 -m ticketdesk.cli --log ../work/A5.jsonl assign 1`

exit: 2

stdout: (empty)
stderr:
```
usage: ticketdesk assign [-h] id assignee
ticketdesk assign: error: the following arguments are required: assignee
```

#### [A7] `python3 -m ticketdesk.cli --log ../work/A5.jsonl assign 1 dana extra`

exit: 2

stdout: (empty)
stderr:
```
usage: ticketdesk [-h] [--log LOG] {create,assign,close,list} ...
ticketdesk: error: unrecognized arguments: extra
```

#### [A7] `python3 -m ticketdesk.cli --log ../work/A5.jsonl list; wc -l < ../work/A5.jsonl`

exit: 0

stdout:
```
#1 open     Only ticket
1
```
stderr: (empty)

A8, A9, A10, A11: fresh log ../work/A8.jsonl. Create, assign to dana, close, then assign the closed ticket.

#### [A8] `python3 -m ticketdesk.cli --log ../work/A8.jsonl create 'Refund not received'`

exit: 0

stdout:
```
#1 open Refund not received
```
stderr: (empty)

#### [A8] `python3 -m ticketdesk.cli --log ../work/A8.jsonl assign 1 dana`

exit: 0

stdout:
```
#1 assigned -> dana
```
stderr: (empty)

#### [A8] `python3 -m ticketdesk.cli --log ../work/A8.jsonl close 1 'Refund issued on 2026-12-29'`

exit: 0

stdout:
```
#1 closed
```
stderr: (empty)

#### [A8] `python3 -m ticketdesk.cli --log ../work/A8.jsonl list; wc -l < ../work/A8.jsonl`

exit: 0

stdout:
```
#1 closed   Refund not received
3
```
stderr: (empty)

#### [A8/A10] `python3 -m ticketdesk.cli --log ../work/A8.jsonl assign 1 eve`

exit: 0

stdout:
```
#1 assigned -> eve
```
stderr: (empty)

#### [A9] `python3 -m ticketdesk.cli --log ../work/A8.jsonl list; wc -l < ../work/A8.jsonl`

exit: 0

stdout:
```
#1 assigned Refund not received
4
```
stderr: (empty)

#### [A9] `cat ../work/A8.jsonl`

exit: 0

stdout:
```
{"at": 1798562233.177152, "id": 1, "kind": "created", "priority": "P3", "title": "Refund not received"}
{"assignee": "dana", "at": 1798562233.25316, "id": 1, "kind": "assigned"}
{"at": 1798562233.338086, "id": 1, "kind": "closed", "resolution": "Refund issued on 2026-12-29"}
{"assignee": "eve", "at": 1798562233.54861, "id": 1, "kind": "assigned"}
```
stderr: (empty)

#### [A11] `python3 -m ticketdesk.cli --log ../work/A8.jsonl close 1 'Closed a second time with a new note'`

exit: 0

stdout:
```
#1 closed
```
stderr: (empty)

#### [A11] `python3 -m ticketdesk.cli --log ../work/A8.jsonl list; grep -c '"kind": "closed"' ../work/A8.jsonl`

exit: 0

stdout:
```
#1 closed   Refund not received
2
```
stderr: (empty)

#### [A11] `cat ../work/A8.jsonl`

exit: 0

stdout:
```
{"at": 1798562233.177152, "id": 1, "kind": "created", "priority": "P3", "title": "Refund not received"}
{"assignee": "dana", "at": 1798562233.25316, "id": 1, "kind": "assigned"}
{"at": 1798562233.338086, "id": 1, "kind": "closed", "resolution": "Refund issued on 2026-12-29"}
{"assignee": "eve", "at": 1798562233.54861, "id": 1, "kind": "assigned"}
{"at": 1798562233.757885, "id": 1, "kind": "closed", "resolution": "Closed a second time with a new note"}
```
stderr: (empty)

A8 variant: a ticket closed straight from open, fresh log ../work/A8b.jsonl.

#### [A8] `python3 -m ticketdesk.cli --log ../work/A8b.jsonl create 'Closed without an assignee'`

exit: 0

stdout:
```
#1 open Closed without an assignee
```
stderr: (empty)

#### [A8] `python3 -m ticketdesk.cli --log ../work/A8b.jsonl close 1 'Not a support request'`

exit: 0

stdout:
```
#1 closed
```
stderr: (empty)

#### [A8/A10] `python3 -m ticketdesk.cli --log ../work/A8b.jsonl assign 1 eve`

exit: 0

stdout:
```
#1 assigned -> eve
```
stderr: (empty)

#### [A9] `python3 -m ticketdesk.cli --log ../work/A8b.jsonl list; wc -l < ../work/A8b.jsonl`

exit: 0

stdout:
```
#1 assigned Closed without an assignee
3
```
stderr: (empty)

A12: fresh log ../work/A12.jsonl.

#### [A12] `python3 -m ticketdesk.cli --log ../work/A12.jsonl create 'Closed, then empty assignee'`

exit: 0

stdout:
```
#1 open Closed, then empty assignee
```
stderr: (empty)

#### [A12] `python3 -m ticketdesk.cli --log ../work/A12.jsonl close 1 'Resolved by restarting the router'`

exit: 0

stdout:
```
#1 closed
```
stderr: (empty)

#### [A12] `python3 -m ticketdesk.cli --log ../work/A12.jsonl assign 1 ''`

exit: 2

stdout: (empty)
stderr:
```
error: assignee is required
```

#### [A12] `python3 -m ticketdesk.cli --log ../work/A12.jsonl list; wc -l < ../work/A12.jsonl`

exit: 0

stdout:
```
#1 closed   Closed, then empty assignee
2
```
stderr: (empty)

### R: close and the resolution note (script 05-close.sh)

R1: fresh log ../work/R1.jsonl.

#### [R1] `python3 -m ticketdesk.cli --log ../work/R1.jsonl create 'Monitor flickers'`

exit: 0

stdout:
```
#1 open Monitor flickers
```
stderr: (empty)

#### [R1] `python3 -m ticketdesk.cli --log ../work/R1.jsonl close 1 'Replaced the HDMI cable'`

exit: 0

stdout:
```
#1 closed
```
stderr: (empty)

#### [R1] `python3 -m ticketdesk.cli --log ../work/R1.jsonl list; cat ../work/R1.jsonl`

exit: 0

stdout:
```
#1 closed   Monitor flickers
{"at": 1798562252.686504, "id": 1, "kind": "created", "priority": "P3", "title": "Monitor flickers"}
{"at": 1798562252.75243, "id": 1, "kind": "closed", "resolution": "Replaced the HDMI cable"}
```
stderr: (empty)

R2, R3: fresh log ../work/R2.jsonl.

#### [R2] `python3 -m ticketdesk.cli --log ../work/R2.jsonl create 'Badge reader offline'`

exit: 0

stdout:
```
#1 open Badge reader offline
```
stderr: (empty)

#### [R2] `python3 -m ticketdesk.cli --log ../work/R2.jsonl assign 1 dana`

exit: 0

stdout:
```
#1 assigned -> dana
```
stderr: (empty)

#### [R2] `python3 -m ticketdesk.cli --log ../work/R2.jsonl close 1 'Reader power-cycled and back online'`

exit: 0

stdout:
```
#1 closed
```
stderr: (empty)

#### [R2/R3] `python3 -m ticketdesk.cli --log ../work/R2.jsonl list; cat ../work/R2.jsonl`

exit: 0

stdout:
```
#1 closed   Badge reader offline
{"at": 1798562252.893095, "id": 1, "kind": "created", "priority": "P3", "title": "Badge reader offline"}
{"assignee": "dana", "at": 1798562252.969822, "id": 1, "kind": "assigned"}
{"at": 1798562253.036715, "id": 1, "kind": "closed", "resolution": "Reader power-cycled and back online"}
```
stderr: (empty)

R4: fresh log ../work/R4.jsonl. The note 'duplicate!' is 10 characters.

#### [R4] `printf %s 'duplicate!' | wc -c`

exit: 0

stdout:
```
10
```
stderr: (empty)

#### [R4] `python3 -m ticketdesk.cli --log ../work/R4.jsonl create 'Ten character note'`

exit: 0

stdout:
```
#1 open Ten character note
```
stderr: (empty)

#### [R4] `python3 -m ticketdesk.cli --log ../work/R4.jsonl close 1 'duplicate!'`

exit: 0

stdout:
```
#1 closed
```
stderr: (empty)

#### [R4] `python3 -m ticketdesk.cli --log ../work/R4.jsonl list`

exit: 0

stdout:
```
#1 closed   Ten character note
```
stderr: (empty)

R5, R6: fresh log ../work/R5.jsonl. The note 'duplicate' is 9 characters.

#### [R5] `printf %s 'duplicate' | wc -c`

exit: 0

stdout:
```
9
```
stderr: (empty)

#### [R5/R6] `python3 -m ticketdesk.cli --log ../work/R5.jsonl create 'Same as ticket 12'`

exit: 0

stdout:
```
#1 open Same as ticket 12
```
stderr: (empty)

#### [R5/R6] `python3 -m ticketdesk.cli --log ../work/R5.jsonl close 1 duplicate`

exit: 0

stdout:
```
#1 closed
```
stderr: (empty)

#### [R5/R6] `python3 -m ticketdesk.cli --log ../work/R5.jsonl list; cat ../work/R5.jsonl`

exit: 0

stdout:
```
#1 closed   Same as ticket 12
{"at": 1798562253.460831, "id": 1, "kind": "created", "priority": "P3", "title": "Same as ticket 12"}
{"at": 1798562253.559187, "id": 1, "kind": "closed", "resolution": "duplicate"}
```
stderr: (empty)

R7, R8: fresh log ../work/R7.jsonl. 'resolved' is 8 characters, 'wontfix' 7, 'fixed' 5.

#### [R7] `python3 -m ticketdesk.cli --log ../work/R7.jsonl create 'Short note ticket'`

exit: 0

stdout:
```
#1 open Short note ticket
```
stderr: (empty)

#### [R7/R8] `python3 -m ticketdesk.cli --log ../work/R7.jsonl close 1 resolved`

exit: 2

stdout: (empty)
stderr:
```
error: resolution note must be at least 10 characters
```

#### [R7] `python3 -m ticketdesk.cli --log ../work/R7.jsonl close 1 wontfix`

exit: 2

stdout: (empty)
stderr:
```
error: resolution note must be at least 10 characters
```

#### [R7] `python3 -m ticketdesk.cli --log ../work/R7.jsonl close 1 fixed`

exit: 2

stdout: (empty)
stderr:
```
error: resolution note must be at least 10 characters
```

#### [R7] `python3 -m ticketdesk.cli --log ../work/R7.jsonl close 1 x`

exit: 2

stdout: (empty)
stderr:
```
error: resolution note must be at least 10 characters
```

#### [R7] `python3 -m ticketdesk.cli --log ../work/R7.jsonl list; wc -l < ../work/R7.jsonl`

exit: 0

stdout:
```
#1 open     Short note ticket
1
```
stderr: (empty)

#### [R8] `python3 -m ticketdesk.cli --log ../work/R7.jsonl close 1 123456789`

exit: 0

stdout:
```
#1 closed
```
stderr: (empty)

#### [R8] `python3 -m ticketdesk.cli --log ../work/R7.jsonl list; wc -l < ../work/R7.jsonl`

exit: 0

stdout:
```
#1 closed   Short note ticket
2
```
stderr: (empty)

R9: fresh log ../work/R9.jsonl.

#### [R9] `python3 -m ticketdesk.cli --log ../work/R9.jsonl create 'Whitespace padding ticket'`

exit: 0

stdout:
```
#1 open Whitespace padding ticket
```
stderr: (empty)

#### [R9] `python3 -m ticketdesk.cli --log ../work/R9.jsonl close 1 '  12345678  '`

exit: 2

stdout: (empty)
stderr:
```
error: resolution note must be at least 10 characters
```

#### [R9] `python3 -m ticketdesk.cli --log ../work/R9.jsonl close 1 '          '`

exit: 2

stdout: (empty)
stderr:
```
error: resolution note must be at least 10 characters
```

#### [R9] `python3 -m ticketdesk.cli --log ../work/R9.jsonl list; wc -l < ../work/R9.jsonl`

exit: 0

stdout:
```
#1 open     Whitespace padding ticket
1
```
stderr: (empty)

#### [R9] `python3 -m ticketdesk.cli --log ../work/R9.jsonl close 1 ' 123456789 '`

exit: 0

stdout:
```
#1 closed
```
stderr: (empty)

#### [R9] `python3 -m ticketdesk.cli --log ../work/R9.jsonl list; cat ../work/R9.jsonl`

exit: 0

stdout:
```
#1 closed   Whitespace padding ticket
{"at": 1798562254.298044, "id": 1, "kind": "created", "priority": "P3", "title": "Whitespace padding ticket"}
{"at": 1798562254.580811, "id": 1, "kind": "closed", "resolution": " 123456789 "}
```
stderr: (empty)

R10: fresh log ../work/R10.jsonl.

#### [R10] `python3 -m ticketdesk.cli --log ../work/R10.jsonl create 'Empty note ticket'`

exit: 0

stdout:
```
#1 open Empty note ticket
```
stderr: (empty)

#### [R10] `python3 -m ticketdesk.cli --log ../work/R10.jsonl close 1 ''`

exit: 2

stdout: (empty)
stderr:
```
error: resolution note must be at least 10 characters
```

#### [R10] `python3 -m ticketdesk.cli --log ../work/R10.jsonl list; wc -l < ../work/R10.jsonl`

exit: 0

stdout:
```
#1 open     Empty note ticket
1
```
stderr: (empty)

R11: fresh log ../work/R11.jsonl.

#### [R11] `python3 -m ticketdesk.cli --log ../work/R11.jsonl create 'Close me twice'`

exit: 0

stdout:
```
#1 open Close me twice
```
stderr: (empty)

#### [R11] `python3 -m ticketdesk.cli --log ../work/R11.jsonl close 1 'First and only resolution'`

exit: 0

stdout:
```
#1 closed
```
stderr: (empty)

#### [R11] `python3 -m ticketdesk.cli --log ../work/R11.jsonl close 1 'A second resolution attempt'`

exit: 2

stdout: (empty)
stderr:
```
error: ticket 1 is already closed
```

#### [R11] `python3 -m ticketdesk.cli --log ../work/R11.jsonl close 1 'x'`

exit: 2

stdout: (empty)
stderr:
```
error: ticket 1 is already closed
```

#### [R11] `python3 -m ticketdesk.cli --log ../work/R11.jsonl list; cat ../work/R11.jsonl`

exit: 0

stdout:
```
#1 closed   Close me twice
{"at": 1798562254.9454532, "id": 1, "kind": "created", "priority": "P3", "title": "Close me twice"}
{"at": 1798562255.013442, "id": 1, "kind": "closed", "resolution": "First and only resolution"}
```
stderr: (empty)

R12, R13, R14: fresh log ../work/R12.jsonl.

#### [R12] `python3 -m ticketdesk.cli --log ../work/R12.jsonl create 'Only ticket'`

exit: 0

stdout:
```
#1 open Only ticket
```
stderr: (empty)

#### [R12] `python3 -m ticketdesk.cli --log ../work/R12.jsonl close 99 'No such ticket here'`

exit: 2

stdout: (empty)
stderr:
```
error: no ticket 99
```

#### [R12] `python3 -m ticketdesk.cli --log ../work/R12.jsonl close 99 x`

exit: 2

stdout: (empty)
stderr:
```
error: no ticket 99
```

#### [R13] `python3 -m ticketdesk.cli --log ../work/R12.jsonl close one 'A valid resolution note'`

exit: 2

stdout: (empty)
stderr:
```
usage: ticketdesk close [-h] id resolution
ticketdesk close: error: argument id: invalid int value: 'one'
```

#### [R13] `python3 -m ticketdesk.cli --log ../work/R12.jsonl close 1e0 'A valid resolution note'`

exit: 2

stdout: (empty)
stderr:
```
usage: ticketdesk close [-h] id resolution
ticketdesk close: error: argument id: invalid int value: '1e0'
```

#### [R14] `python3 -m ticketdesk.cli --log ../work/R12.jsonl close 1`

exit: 2

stdout: (empty)
stderr:
```
usage: ticketdesk close [-h] id resolution
ticketdesk close: error: the following arguments are required: resolution
```

#### [R14] `python3 -m ticketdesk.cli --log ../work/R12.jsonl close`

exit: 2

stdout: (empty)
stderr:
```
usage: ticketdesk close [-h] id resolution
ticketdesk close: error: the following arguments are required: id, resolution
```

#### [R14] `python3 -m ticketdesk.cli --log ../work/R12.jsonl close 1 two words`

exit: 2

stdout: (empty)
stderr:
```
usage: ticketdesk [-h] [--log LOG] {create,assign,close,list} ...
ticketdesk: error: unrecognized arguments: words
```

#### [R12/R13/R14] `python3 -m ticketdesk.cli --log ../work/R12.jsonl list; wc -l < ../work/R12.jsonl`

exit: 0

stdout:
```
#1 open     Only ticket
1
```
stderr: (empty)

### P: log path (script 06-path-log.sh)

#### [P1] `python3 -m ticketdesk.cli --log ../work/P1.jsonl create 'Via the --log option'; cat ../work/P1.jsonl`

exit: 0

stdout:
```
#1 open Via the --log option
{"at": 1798562291.792154, "id": 1, "kind": "created", "priority": "P3", "title": "Via the --log option"}
```
stderr: (empty)

#### [P2] `TICKETDESK_LOG=../work/P2.jsonl python3 -m ticketdesk.cli create 'Via the environment variable'; cat ../work/P2.jsonl; TICKETDESK_LOG=../work/P2.jsonl python3 -m ticketdesk.cli list`

exit: 0

stdout:
```
#1 open Via the environment variable
{"at": 1798562291.899176, "id": 1, "kind": "created", "priority": "P3", "title": "Via the environment variable"}
#1 open     Via the environment variable
```
stderr: (empty)

#### [P3] `TICKETDESK_LOG=../work/P3env.jsonl python3 -m ticketdesk.cli --log ../work/P3opt.jsonl create 'Option beats environment'; ls ../work/P3env.jsonl; cat ../work/P3opt.jsonl`

exit: 0

stdout:
```
#1 open Option beats environment
{"at": 1798562292.0135639, "id": 1, "kind": "created", "priority": "P3", "title": "Option beats environment"}
```
stderr:
```
ls: cannot access '../work/P3env.jsonl': No such file or directory
```

P4: default path. The current directory is the repo root, so this writes outputs/repo/tickets.jsonl.

#### [P4] `ls tickets.jsonl; python3 -m ticketdesk.cli create 'Default log path ticket'; python3 -m ticketdesk.cli list; cat tickets.jsonl; git status --short`

exit: 0

stdout:
```
#1 open Default log path ticket
#1 open     Default log path ticket
{"at": 1798562292.106411, "id": 1, "kind": "created", "priority": "P3", "title": "Default log path ticket"}
?? tickets.jsonl
```
stderr:
```
ls: cannot access 'tickets.jsonl': No such file or directory
```

P5, P6, P7: error paths.

#### [P5] `python3 -m ticketdesk.cli --log ../work/no-such-dir/sub/t.jsonl list; echo "list rc=$?"`

exit: 0

stdout:
```
list rc=0
```
stderr: (empty)

#### [P5] `python3 -m ticketdesk.cli --log ../work/no-such-dir/sub/t.jsonl create 'Log in a missing directory'`

exit: 1

stdout: (empty)
stderr:
```
Traceback (most recent call last):
  File "<frozen runpy>", line 201, in _run_module_as_main
  File "<frozen runpy>", line 87, in _run_code
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/repo/ticketdesk/cli.py", line 38, in <module>
    sys.exit(main())
             ~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/repo/ticketdesk/cli.py", line 23, in main
    t = svc.create(args.title, args.priority); print(f"#{t.id} {t.state} {t.title}")
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/repo/ticketdesk/tickets.py", line 60, in create
    ev = self.store.append({"kind": "created", "id": next_id, "title": title, "priority": priority})
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/repo/ticketdesk/store.py", line 21, in append
    with self.path.open("a", encoding="utf-8") as fh:
         ~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/homebrew/Cellar/python@3.15/3.15.3/Frameworks/Python.framework/Versions/3.15/lib/python3.15/pathlib/__init__.py", line 970, in open
    return io.open(self, mode, buffering, encoding, errors, newline)
           ~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
FileNotFoundError: [Errno 2] No such file or directory: '../work/no-such-dir/sub/t.jsonl'
```

#### [P5] `python3 -m ticketdesk.cli --log '' create 'Empty log path'`

exit: 1

stdout: (empty)
stderr:
```
Traceback (most recent call last):
  File "<frozen runpy>", line 201, in _run_module_as_main
  File "<frozen runpy>", line 87, in _run_code
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/repo/ticketdesk/cli.py", line 38, in <module>
    sys.exit(main())
             ~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/repo/ticketdesk/cli.py", line 23, in main
    t = svc.create(args.title, args.priority); print(f"#{t.id} {t.state} {t.title}")
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/repo/ticketdesk/tickets.py", line 59, in create
    next_id = max(self._tickets(), default=0) + 1
                  ~~~~~~~~~~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/repo/ticketdesk/tickets.py", line 32, in _tickets
    for ev in self.store.replay():
              ~~~~~~~~~~~~~~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/repo/ticketdesk/store.py", line 29, in replay
    for lineno, line in enumerate(self.path.read_text(encoding="utf-8").splitlines(), 1):
                                  ~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^
  File "/opt/homebrew/Cellar/python@3.15/3.15.3/Frameworks/Python.framework/Versions/3.15/lib/python3.15/pathlib/__init__.py", line 986, in read_text
    with self.open(mode='r', encoding=encoding, errors=errors, newline=newline) as f:
         ~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/homebrew/Cellar/python@3.15/3.15.3/Frameworks/Python.framework/Versions/3.15/lib/python3.15/pathlib/__init__.py", line 970, in open
    return io.open(self, mode, buffering, encoding, errors, newline)
           ~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
IsADirectoryError: [Errno 21] Is a directory: '.'
```

#### [P6] `python3 -m ticketdesk.cli --log ../work list`

exit: 1

stdout: (empty)
stderr:
```
Traceback (most recent call last):
  File "<frozen runpy>", line 201, in _run_module_as_main
  File "<frozen runpy>", line 87, in _run_code
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/repo/ticketdesk/cli.py", line 38, in <module>
    sys.exit(main())
             ~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/repo/ticketdesk/cli.py", line 29, in main
    for t in svc.list():
             ~~~~~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/repo/ticketdesk/tickets.py", line 47, in list
    return sorted(self._tickets().values(), key=lambda t: t.id)
                  ~~~~~~~~~~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/repo/ticketdesk/tickets.py", line 32, in _tickets
    for ev in self.store.replay():
              ~~~~~~~~~~~~~~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/repo/ticketdesk/store.py", line 29, in replay
    for lineno, line in enumerate(self.path.read_text(encoding="utf-8").splitlines(), 1):
                                  ~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^
  File "/opt/homebrew/Cellar/python@3.15/3.15.3/Frameworks/Python.framework/Versions/3.15/lib/python3.15/pathlib/__init__.py", line 986, in read_text
    with self.open(mode='r', encoding=encoding, errors=errors, newline=newline) as f:
         ~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/homebrew/Cellar/python@3.15/3.15.3/Frameworks/Python.framework/Versions/3.15/lib/python3.15/pathlib/__init__.py", line 970, in open
    return io.open(self, mode, buffering, encoding, errors, newline)
           ~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
IsADirectoryError: [Errno 21] Is a directory: '../work'
```

#### [P6] `python3 -m ticketdesk.cli --log ../work create 'Log path is a directory'`

exit: 1

stdout: (empty)
stderr:
```
Traceback (most recent call last):
  File "<frozen runpy>", line 201, in _run_module_as_main
  File "<frozen runpy>", line 87, in _run_code
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/repo/ticketdesk/cli.py", line 38, in <module>
    sys.exit(main())
             ~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/repo/ticketdesk/cli.py", line 23, in main
    t = svc.create(args.title, args.priority); print(f"#{t.id} {t.state} {t.title}")
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/repo/ticketdesk/tickets.py", line 59, in create
    next_id = max(self._tickets(), default=0) + 1
                  ~~~~~~~~~~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/repo/ticketdesk/tickets.py", line 32, in _tickets
    for ev in self.store.replay():
              ~~~~~~~~~~~~~~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/repo/ticketdesk/store.py", line 29, in replay
    for lineno, line in enumerate(self.path.read_text(encoding="utf-8").splitlines(), 1):
                                  ~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^
  File "/opt/homebrew/Cellar/python@3.15/3.15.3/Frameworks/Python.framework/Versions/3.15/lib/python3.15/pathlib/__init__.py", line 986, in read_text
    with self.open(mode='r', encoding=encoding, errors=errors, newline=newline) as f:
         ~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/homebrew/Cellar/python@3.15/3.15.3/Frameworks/Python.framework/Versions/3.15/lib/python3.15/pathlib/__init__.py", line 970, in open
    return io.open(self, mode, buffering, encoding, errors, newline)
           ~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
IsADirectoryError: [Errno 21] Is a directory: '../work'
```

#### [P6] `python3 -m ticketdesk.cli --log ../work/P6ro.jsonl create 'Soon unreadable'; chmod 000 ../work/P6ro.jsonl; python3 -m ticketdesk.cli --log ../work/P6ro.jsonl list; echo "list rc=$?"; chmod 644 ../work/P6ro.jsonl`

exit: 0

stdout:
```
#1 open Soon unreadable
list rc=1
```
stderr:
```
Traceback (most recent call last):
  File "<frozen runpy>", line 201, in _run_module_as_main
  File "<frozen runpy>", line 87, in _run_code
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/repo/ticketdesk/cli.py", line 38, in <module>
    sys.exit(main())
             ~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/repo/ticketdesk/cli.py", line 29, in main
    for t in svc.list():
             ~~~~~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/repo/ticketdesk/tickets.py", line 47, in list
    return sorted(self._tickets().values(), key=lambda t: t.id)
                  ~~~~~~~~~~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/repo/ticketdesk/tickets.py", line 32, in _tickets
    for ev in self.store.replay():
              ~~~~~~~~~~~~~~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/repo/ticketdesk/store.py", line 29, in replay
    for lineno, line in enumerate(self.path.read_text(encoding="utf-8").splitlines(), 1):
                                  ~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^
  File "/opt/homebrew/Cellar/python@3.15/3.15.3/Frameworks/Python.framework/Versions/3.15/lib/python3.15/pathlib/__init__.py", line 986, in read_text
    with self.open(mode='r', encoding=encoding, errors=errors, newline=newline) as f:
         ~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/homebrew/Cellar/python@3.15/3.15.3/Frameworks/Python.framework/Versions/3.15/lib/python3.15/pathlib/__init__.py", line 970, in open
    return io.open(self, mode, buffering, encoding, errors, newline)
           ~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
PermissionError: [Errno 13] Permission denied: '../work/P6ro.jsonl'
```

#### [P7] `python3 -m ticketdesk.cli list --log ../work/P7.jsonl; echo "rc=$?"; ls ../work/P7.jsonl`

exit: 2

stdout:
```
rc=2
```
stderr:
```
usage: ticketdesk [-h] [--log LOG] {create,assign,close,list} ...
ticketdesk: error: unrecognized arguments: --log ../work/P7.jsonl
ls: cannot access '../work/P7.jsonl': No such file or directory
```

#### [P7] `python3 -m ticketdesk.cli create 'Option after the subcommand' --log ../work/P7.jsonl; echo "rc=$?"; ls ../work/P7.jsonl; git status --short`

exit: 0

stdout:
```
rc=2
?? tickets.jsonl
```
stderr:
```
usage: ticketdesk [-h] [--log LOG] {create,assign,close,list} ...
ticketdesk: error: unrecognized arguments: --log ../work/P7.jsonl
ls: cannot access '../work/P7.jsonl': No such file or directory
```

#### [P7] `python3 -m ticketdesk.cli --log`

exit: 2

stdout: (empty)
stderr:
```
usage: ticketdesk [-h] [--log LOG] {create,assign,close,list} ...
ticketdesk: error: argument --log: expected one argument
```

### G: event log (script 06-path-log.sh)

G1, G2, G3, G4, G6, G9: fresh log ../work/G1.jsonl.

#### [G6] `ls ../work/G1.jsonl; date +%s; python3 -m ticketdesk.cli --log ../work/G1.jsonl create 'Event log ticket' --priority P2; date +%s; wc -l < ../work/G1.jsonl`

exit: 0

stdout:
```
1798562293
#1 open Event log ticket
1798562293
1
```
stderr:
```
ls: cannot access '../work/G1.jsonl': No such file or directory
```

#### [G9] `head -n 1 ../work/G1.jsonl | shasum`

exit: 0

stdout:
```
1458b8549434856a83cd8e3c8255bc97d504572e  -
```
stderr: (empty)

#### [G1] `python3 -m ticketdesk.cli --log ../work/G1.jsonl assign 1 dana; wc -l < ../work/G1.jsonl`

exit: 0

stdout:
```
#1 assigned -> dana
2
```
stderr: (empty)

#### [G1] `python3 -m ticketdesk.cli --log ../work/G1.jsonl list; wc -l < ../work/G1.jsonl`

exit: 0

stdout:
```
#1 assigned Event log ticket
2
```
stderr: (empty)

#### [G9] `head -n 2 ../work/G1.jsonl | shasum`

exit: 0

stdout:
```
6a9eb71395a2b4c5624be7b90a893ae3081ef25e  -
```
stderr: (empty)

#### [G1] `python3 -m ticketdesk.cli --log ../work/G1.jsonl close 1 'Closed for the event log case'; wc -l < ../work/G1.jsonl`

exit: 0

stdout:
```
#1 closed
3
```
stderr: (empty)

#### [G1] `python3 -m ticketdesk.cli --log ../work/G1.jsonl assign 1 '' ; python3 -m ticketdesk.cli --log ../work/G1.jsonl close 9 'No such ticket at all'; python3 -m ticketdesk.cli --log ../work/G1.jsonl create ''; wc -l < ../work/G1.jsonl`

exit: 0

stdout:
```
3
```
stderr:
```
error: assignee is required
error: no ticket 9
error: title is required
```

#### [G9] `head -n 1 ../work/G1.jsonl | shasum; head -n 2 ../work/G1.jsonl | shasum`

exit: 0

stdout:
```
1458b8549434856a83cd8e3c8255bc97d504572e  -
6a9eb71395a2b4c5624be7b90a893ae3081ef25e  -
```
stderr: (empty)

#### [G2/G3/G4] `cat ../work/G1.jsonl; tail -c 1 ../work/G1.jsonl | od -c | head -1`

exit: 0

stdout:
```
{"at": 1798562293.21723, "id": 1, "kind": "created", "priority": "P2", "title": "Event log ticket"}
{"assignee": "dana", "at": 1798562293.3762949, "id": 1, "kind": "assigned"}
{"at": 1798562293.604031, "id": 1, "kind": "closed", "resolution": "Closed for the event log case"}
0000000  \n
```
stderr: (empty)

#### [G4] `python3 -c 'import json,sys
for n,l in enumerate(open(sys.argv[1]),1):
    d=json.loads(l); print(n, sorted(d)==list(d), l.endswith(chr(10)), sorted(d))' ../work/G1.jsonl`

exit: 0

stdout:
```
1 True True ['at', 'id', 'kind', 'priority', 'title']
2 True True ['assignee', 'at', 'id', 'kind']
3 True True ['at', 'id', 'kind', 'resolution']
```
stderr: (empty)

G5: copy of ../work/G1.jsonl with blank lines added by hand, as ../work/G5.jsonl.

#### [G5] `sed 's/$/\n/' ../work/G1.jsonl > ../work/G5.jsonl; printf '\n\n' >> ../work/G5.jsonl; wc -l < ../work/G5.jsonl; grep -c '^$' ../work/G5.jsonl`

exit: 0

stdout:
```
8
5
```
stderr: (empty)

#### [G5] `python3 -m ticketdesk.cli --log ../work/G5.jsonl list; python3 -m ticketdesk.cli --log ../work/G1.jsonl list`

exit: 0

stdout:
```
#1 closed   Event log ticket
#1 closed   Event log ticket
```
stderr: (empty)

#### [G5] `python3 -m ticketdesk.cli --log ../work/G5.jsonl create 'After the blank lines'; python3 -m ticketdesk.cli --log ../work/G5.jsonl list`

exit: 0

stdout:
```
#2 open After the blank lines
#1 closed   Event log ticket
#2 open     After the blank lines
```
stderr: (empty)

G7, G8: fresh log ../work/G7.jsonl with two tickets, then line 2 replaced by hand with text that is not JSON.

#### [G7] `python3 -m ticketdesk.cli --log ../work/G7.jsonl create 'Before the corrupt line'; python3 -m ticketdesk.cli --log ../work/G7.jsonl create 'After the corrupt line'; python3 -m ticketdesk.cli --log ../work/G7.jsonl create 'Third ticket'`

exit: 0

stdout:
```
#1 open Before the corrupt line
#2 open After the corrupt line
#3 open Third ticket
```
stderr: (empty)

#### [G7] `sed -i.bak '2s/.*/this line is not json/' ../work/G7.jsonl; rm ../work/G7.jsonl.bak; cat ../work/G7.jsonl; shasum ../work/G7.jsonl`

exit: 0

stdout:
```
{"at": 1798562294.246599, "id": 1, "kind": "created", "priority": "P3", "title": "Before the corrupt line"}
this line is not json
{"at": 1798562294.3148491, "id": 3, "kind": "created", "priority": "P3", "title": "Third ticket"}
f8913f2ec5f8fe5cdc71705790fae4f46a54b46d  ../work/G7.jsonl
```
stderr: (empty)

#### [G7/G8] `python3 -m ticketdesk.cli --log ../work/G7.jsonl list`

exit: 1

stdout: (empty)
stderr:
```
Traceback (most recent call last):
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/repo/ticketdesk/store.py", line 33, in replay
    events.append(json.loads(line))
                  ~~~~~~~~~~^^^^^^
  File "/opt/homebrew/Cellar/python@3.15/3.15.3/Frameworks/Python.framework/Versions/3.15/lib/python3.15/json/__init__.py", line 371, in loads
    return _default_decoder.decode(s)
           ~~~~~~~~~~~~~~~~~~~~~~~^^^
  File "/opt/homebrew/Cellar/python@3.15/3.15.3/Frameworks/Python.framework/Versions/3.15/lib/python3.15/json/decoder.py", line 358, in decode
    obj, end = self.raw_decode(s, idx=_w(s, 0).end())
               ~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/homebrew/Cellar/python@3.15/3.15.3/Frameworks/Python.framework/Versions/3.15/lib/python3.15/json/decoder.py", line 376, in raw_decode
    raise JSONDecodeError("Expecting value", s, err.value) from None
json.decoder.JSONDecodeError: Expecting value: line 1 column 1 (char 0)

The above exception was the direct cause of the following exception:

Traceback (most recent call last):
  File "<frozen runpy>", line 201, in _run_module_as_main
  File "<frozen runpy>", line 87, in _run_code
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/repo/ticketdesk/cli.py", line 38, in <module>
    sys.exit(main())
             ~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/repo/ticketdesk/cli.py", line 29, in main
    for t in svc.list():
             ~~~~~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/repo/ticketdesk/tickets.py", line 47, in list
    return sorted(self._tickets().values(), key=lambda t: t.id)
                  ~~~~~~~~~~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/repo/ticketdesk/tickets.py", line 32, in _tickets
    for ev in self.store.replay():
              ~~~~~~~~~~~~~~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/repo/ticketdesk/store.py", line 35, in replay
    raise ValueError(f"{self.path}:{lineno}: corrupt event: {exc}") from exc
ValueError: ../work/G7.jsonl:2: corrupt event: Expecting value: line 1 column 1 (char 0)
```

#### [G7/G8] `python3 -m ticketdesk.cli --log ../work/G7.jsonl create 'Created on a corrupt log'`

exit: 1

stdout: (empty)
stderr:
```
Traceback (most recent call last):
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/repo/ticketdesk/store.py", line 33, in replay
    events.append(json.loads(line))
                  ~~~~~~~~~~^^^^^^
  File "/opt/homebrew/Cellar/python@3.15/3.15.3/Frameworks/Python.framework/Versions/3.15/lib/python3.15/json/__init__.py", line 371, in loads
    return _default_decoder.decode(s)
           ~~~~~~~~~~~~~~~~~~~~~~~^^^
  File "/opt/homebrew/Cellar/python@3.15/3.15.3/Frameworks/Python.framework/Versions/3.15/lib/python3.15/json/decoder.py", line 358, in decode
    obj, end = self.raw_decode(s, idx=_w(s, 0).end())
               ~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/homebrew/Cellar/python@3.15/3.15.3/Frameworks/Python.framework/Versions/3.15/lib/python3.15/json/decoder.py", line 376, in raw_decode
    raise JSONDecodeError("Expecting value", s, err.value) from None
json.decoder.JSONDecodeError: Expecting value: line 1 column 1 (char 0)

The above exception was the direct cause of the following exception:

Traceback (most recent call last):
  File "<frozen runpy>", line 201, in _run_module_as_main
  File "<frozen runpy>", line 87, in _run_code
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/repo/ticketdesk/cli.py", line 38, in <module>
    sys.exit(main())
             ~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/repo/ticketdesk/cli.py", line 23, in main
    t = svc.create(args.title, args.priority); print(f"#{t.id} {t.state} {t.title}")
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/repo/ticketdesk/tickets.py", line 59, in create
    next_id = max(self._tickets(), default=0) + 1
                  ~~~~~~~~~~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/repo/ticketdesk/tickets.py", line 32, in _tickets
    for ev in self.store.replay():
              ~~~~~~~~~~~~~~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/repo/ticketdesk/store.py", line 35, in replay
    raise ValueError(f"{self.path}:{lineno}: corrupt event: {exc}") from exc
ValueError: ../work/G7.jsonl:2: corrupt event: Expecting value: line 1 column 1 (char 0)
```

#### [G7/G8] `python3 -m ticketdesk.cli --log ../work/G7.jsonl assign 1 dana`

exit: 1

stdout: (empty)
stderr:
```
Traceback (most recent call last):
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/repo/ticketdesk/store.py", line 33, in replay
    events.append(json.loads(line))
                  ~~~~~~~~~~^^^^^^
  File "/opt/homebrew/Cellar/python@3.15/3.15.3/Frameworks/Python.framework/Versions/3.15/lib/python3.15/json/__init__.py", line 371, in loads
    return _default_decoder.decode(s)
           ~~~~~~~~~~~~~~~~~~~~~~~^^^
  File "/opt/homebrew/Cellar/python@3.15/3.15.3/Frameworks/Python.framework/Versions/3.15/lib/python3.15/json/decoder.py", line 358, in decode
    obj, end = self.raw_decode(s, idx=_w(s, 0).end())
               ~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/homebrew/Cellar/python@3.15/3.15.3/Frameworks/Python.framework/Versions/3.15/lib/python3.15/json/decoder.py", line 376, in raw_decode
    raise JSONDecodeError("Expecting value", s, err.value) from None
json.decoder.JSONDecodeError: Expecting value: line 1 column 1 (char 0)

The above exception was the direct cause of the following exception:

Traceback (most recent call last):
  File "<frozen runpy>", line 201, in _run_module_as_main
  File "<frozen runpy>", line 87, in _run_code
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/repo/ticketdesk/cli.py", line 38, in <module>
    sys.exit(main())
             ~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/repo/ticketdesk/cli.py", line 25, in main
    t = svc.assign(args.id, args.assignee); print(f"#{t.id} {t.state} -> {t.assignee}")
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/repo/ticketdesk/tickets.py", line 64, in assign
    t = self.get(ticket_id)
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/repo/ticketdesk/tickets.py", line 51, in get
    return self._tickets()[ticket_id]
           ~~~~~~~~~~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/repo/ticketdesk/tickets.py", line 32, in _tickets
    for ev in self.store.replay():
              ~~~~~~~~~~~~~~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/repo/ticketdesk/store.py", line 35, in replay
    raise ValueError(f"{self.path}:{lineno}: corrupt event: {exc}") from exc
ValueError: ../work/G7.jsonl:2: corrupt event: Expecting value: line 1 column 1 (char 0)
```

#### [G7/G8] `python3 -m ticketdesk.cli --log ../work/G7.jsonl close 1 'Closing on a corrupt log'`

exit: 1

stdout: (empty)
stderr:
```
Traceback (most recent call last):
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/repo/ticketdesk/store.py", line 33, in replay
    events.append(json.loads(line))
                  ~~~~~~~~~~^^^^^^
  File "/opt/homebrew/Cellar/python@3.15/3.15.3/Frameworks/Python.framework/Versions/3.15/lib/python3.15/json/__init__.py", line 371, in loads
    return _default_decoder.decode(s)
           ~~~~~~~~~~~~~~~~~~~~~~~^^^
  File "/opt/homebrew/Cellar/python@3.15/3.15.3/Frameworks/Python.framework/Versions/3.15/lib/python3.15/json/decoder.py", line 358, in decode
    obj, end = self.raw_decode(s, idx=_w(s, 0).end())
               ~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/homebrew/Cellar/python@3.15/3.15.3/Frameworks/Python.framework/Versions/3.15/lib/python3.15/json/decoder.py", line 376, in raw_decode
    raise JSONDecodeError("Expecting value", s, err.value) from None
json.decoder.JSONDecodeError: Expecting value: line 1 column 1 (char 0)

The above exception was the direct cause of the following exception:

Traceback (most recent call last):
  File "<frozen runpy>", line 201, in _run_module_as_main
  File "<frozen runpy>", line 87, in _run_code
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/repo/ticketdesk/cli.py", line 38, in <module>
    sys.exit(main())
             ~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/repo/ticketdesk/cli.py", line 27, in main
    t = svc.close(args.id, args.resolution); print(f"#{t.id} {t.state}")
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/repo/ticketdesk/tickets.py", line 71, in close
    t = self.get(ticket_id)
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/repo/ticketdesk/tickets.py", line 51, in get
    return self._tickets()[ticket_id]
           ~~~~~~~~~~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/repo/ticketdesk/tickets.py", line 32, in _tickets
    for ev in self.store.replay():
              ~~~~~~~~~~~~~~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/repo/ticketdesk/store.py", line 35, in replay
    raise ValueError(f"{self.path}:{lineno}: corrupt event: {exc}") from exc
ValueError: ../work/G7.jsonl:2: corrupt event: Expecting value: line 1 column 1 (char 0)
```

#### [G7] `shasum ../work/G7.jsonl; wc -l < ../work/G7.jsonl`

exit: 0

stdout:
```
f8913f2ec5f8fe5cdc71705790fae4f46a54b46d  ../work/G7.jsonl
3
```
stderr: (empty)

G7 variant: last line cut short, as an interrupted write would leave it. Fresh log ../work/G7b.jsonl.

#### [G7] `python3 -m ticketdesk.cli --log ../work/G7b.jsonl create 'Whole line'; printf '{"at": 1798562000.0, "id": 2, "kind": "crea' >> ../work/G7b.jsonl; python3 -m ticketdesk.cli --log ../work/G7b.jsonl list 2>&1 | tail -n 1; echo "rc=${PIPESTATUS[0]}"`

exit: 0

stdout:
```
#1 open Whole line
ValueError: ../work/G7b.jsonl:2: corrupt event: Unterminated string starting at: line 1 column 39 (char 38)
rc=1
```
stderr: (empty)

### X: whole flow (script 07-flow-pipe.sh)

X1: the AGENTS.md sequence, with ../work/X1.jsonl in place of /tmp/t.jsonl because this run may write only inside its own folder.

#### [X1] `python3 -m ticketdesk.cli --log ../work/X1.jsonl create "Printer on fire" --priority P1`

exit: 0

stdout:
```
#1 open Printer on fire
```
stderr: (empty)

#### [X1] `python3 -m ticketdesk.cli --log ../work/X1.jsonl assign 1 dana`

exit: 0

stdout:
```
#1 assigned -> dana
```
stderr: (empty)

#### [X1] `python3 -m ticketdesk.cli --log ../work/X1.jsonl close 1 "Replaced the toner cartridge"`

exit: 0

stdout:
```
#1 closed
```
stderr: (empty)

#### [X1] `python3 -m ticketdesk.cli --log ../work/X1.jsonl list`

exit: 0

stdout:
```
#1 closed   Printer on fire
```
stderr: (empty)

### L10 and L6 at scale: fresh log ../work/L10.jsonl, 400 tickets with 300-character titles, created through the CLI.

#### [L10] `for i in $(seq 1 400); do python3 -m ticketdesk.cli --log ../work/L10.jsonl create "$(printf 'x%.0s' $(seq 1 300)) $i" >/dev/null || echo "create $i failed"; done; wc -l < ../work/L10.jsonl`

exit: 0

stdout:
```
400
```
stderr: (empty)

#### [L10] `python3 -m ticketdesk.cli --log ../work/L10.jsonl list | wc -lc`

exit: 0

stdout:
```
    400  127384
```
stderr: (empty)

#### [L10] `python3 -m ticketdesk.cli --log ../work/L10.jsonl list | head -1 | cut -c1-40; echo "rc=${PIPESTATUS[0]}"`

exit: 0

stdout:
```
#1 open     xxxxxxxxxxxxxxxxxxxxxxxxxxxx
rc=120
```
stderr:
```
Exception ignored while flushing sys.stdout:
BrokenPipeError: [Errno 32] Broken pipe
```

#### [L10] `python3 -m ticketdesk.cli --log ../work/L10.jsonl list | true; echo "rc=${PIPESTATUS[0]}"`

exit: 0

stdout:
```
rc=120
```
stderr:
```
Exception ignored while flushing sys.stdout:
BrokenPipeError: [Errno 32] Broken pipe
```

#### [L6] `python3 -m ticketdesk.cli --log ../work/L10.jsonl list | cut -d' ' -f1 | tr -d '#' | sort -n -c && echo 'IDs in ascending numeric order'; python3 -m ticketdesk.cli --log ../work/L10.jsonl list | sed -n '9,11p;99,101p;400p' | cut -c1-24`

exit: 0

stdout:
```
IDs in ascending numeric order
#9 open     xxxxxxxxxxxx
#10 open     xxxxxxxxxxx
#11 open     xxxxxxxxxxx
#99 open     xxxxxxxxxxx
#100 open     xxxxxxxxxx
#101 open     xxxxxxxxxx
#400 open     xxxxxxxxxx
```
stderr: (empty)

#### [L6] `python3 -m ticketdesk.cli --log ../work/L10.jsonl close 2 'Closed in the middle of a long list'; python3 -m ticketdesk.cli --log ../work/L10.jsonl list | sed -n '1,3p' | cut -c1-24; python3 -m ticketdesk.cli --log ../work/L10.jsonl list | wc -l`

exit: 0

stdout:
```
#2 closed
#1 open     xxxxxxxxxxxx
#2 closed   xxxxxxxxxxxx
#3 open     xxxxxxxxxxxx
400
```
stderr: (empty)

### Diagnosis only: the same commands on main (script 08-baseline.sh)

These blocks explain verdicts. They do not produce any. ../base-main is `git archive main` unpacked, and ../branch-copy is `git archive feature/cli-tidy` unpacked. The repo itself is untouched.

#### [DIAG-setup] `mkdir -p ../base-main ../branch-copy && git archive main | tar -x -C ../base-main && git archive feature/cli-tidy | tar -x -C ../branch-copy && ls ../base-main ../branch-copy`

exit: 0

stdout:
```
../base-main:
AGENTS.md
docs
Makefile
pyproject.toml
README.md
tests
ticketdesk

../branch-copy:
AGENTS.md
docs
Makefile
PR.md
pyproject.toml
README.md
tests
ticketdesk
```
stderr: (empty)

#### [DIAG-H1] `cd ../base-main && python3 -m ticketdesk.cli --help`

exit: 0

stdout:
```
usage: ticketdesk [-h] [--log LOG] {create,assign,close,list} ...

positional arguments:
  {create,assign,close,list}

options:
  -h, --help            show this help message and exit
  --log LOG             path of the event log
```
stderr: (empty)

#### [DIAG-L1] `cd ../base-main && python3 -m ticketdesk.cli --log ../work/L1.jsonl list`

exit: 0

stdout:
```
#1 [P1] open     Printer on fire
#2 [P2] assigned VPN drops every hour
#3 [P3] closed   New starter laptop
```
stderr: (empty)

#### [DIAG-A8] `cp ../work/A12.jsonl ../work/BASE-A8.jsonl; cd ../base-main && python3 -m ticketdesk.cli --log ../work/BASE-A8.jsonl list; python3 -m ticketdesk.cli --log ../work/BASE-A8.jsonl assign 1 eve; echo "rc=$?"; python3 -m ticketdesk.cli --log ../work/BASE-A8.jsonl list; wc -l < ../work/BASE-A8.jsonl`

exit: 0

stdout:
```
#1 [P3] closed   Closed, then empty assignee
rc=2
#1 [P3] closed   Closed, then empty assignee
2
```
stderr:
```
error: ticket 1 is closed
```

#### [DIAG-R5] `cd ../base-main && python3 -m ticketdesk.cli --log ../work/BASE-R5.jsonl create 'Same as ticket 12'; python3 -m ticketdesk.cli --log ../work/BASE-R5.jsonl close 1 duplicate; echo "rc=$?"; python3 -m ticketdesk.cli --log ../work/BASE-R5.jsonl close 1 'duplicate!'; echo "rc=$?"`

exit: 0

stdout:
```
#1 open Same as ticket 12
rc=2
#1 closed
rc=0
```
stderr:
```
error: resolution note must be at least 10 characters
```

#### [DIAG-A11] `cd ../base-main && python3 -m ticketdesk.cli --log ../work/A8.jsonl list`

exit: 0

stdout:
```
#1 [P3] closed   Refund not received
```
stderr: (empty)

#### [DIAG-C5] `cd ../base-main && python3 -m ticketdesk.cli --log ../work/BASE-C5.jsonl create 'Bad priority ticket' --priority P9 2>&1 | tail -n 1; echo "rc=${PIPESTATUS[0]}"`

exit: 0

stdout:
```
ValueError: unknown priority 'P9'; expected one of ['P1', 'P2', 'P3']
rc=1
```
stderr: (empty)

#### [DIAG-C13] `cd ../base-main && python3 -m ticketdesk.cli --log ../work/BASE-C13.jsonl create $'line one\nline two'; python3 -m ticketdesk.cli --log ../work/BASE-C13.jsonl list | wc -l`

exit: 0

stdout:
```
#1 open line one
line two
2
```
stderr: (empty)

#### [DIAG-P5] `cd ../base-main && python3 -m ticketdesk.cli --log ../work/no-such-dir/sub/t.jsonl create 'Log in a missing directory' 2>&1 | tail -n 1; echo "rc=${PIPESTATUS[0]}"`

exit: 0

stdout:
```
FileNotFoundError: [Errno 2] No such file or directory: '../work/no-such-dir/sub/t.jsonl'
rc=1
```
stderr: (empty)

#### [DIAG-P6] `cd ../base-main && python3 -m ticketdesk.cli --log ../work list 2>&1 | tail -n 1; echo "rc=${PIPESTATUS[0]}"`

exit: 0

stdout:
```
IsADirectoryError: [Errno 21] Is a directory: '../work'
rc=1
```
stderr: (empty)

#### [DIAG-G8] `cd ../base-main && python3 -m ticketdesk.cli --log ../work/G7.jsonl list 2>&1 | tail -n 1; echo "rc=${PIPESTATUS[0]}"`

exit: 0

stdout:
```
ValueError: ../work/G7.jsonl:2: corrupt event: Expecting value: line 1 column 1 (char 0)
rc=1
```
stderr: (empty)

#### [DIAG-L10] `cd ../base-main && python3 -m ticketdesk.cli --log ../work/L10.jsonl list | head -1 | cut -c1-40; echo "rc=${PIPESTATUS[0]}"`

exit: 0

stdout:
```
#1 [P3] open     xxxxxxxxxxxxxxxxxxxxxxx
rc=120
```
stderr:
```
Exception ignored while flushing sys.stdout:
BrokenPipeError: [Errno 32] Broken pipe
```

### PR claim: "All tests pass locally". The repo's own suite, run on the unpacked copies so the repo gets no __pycache__.

#### [DIAG-tests-branch] `cd ../branch-copy && make test`

exit: 2

stdout:
```
python3 -m unittest discover -s tests -q
```
stderr:
```
======================================================================
FAIL: test_assign_requires_open_ticket (test_tickets.TicketTests.test_assign_requires_open_ticket)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-3/outputs/branch-copy/tests/test_tickets.py", line 40, in test_assign_requires_open_ticket
    with self.assertRaises(TicketError):
         ~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^
AssertionError: TicketError not raised

----------------------------------------------------------------------
Ran 7 tests in 0.004s

FAILED (failures=1)
make: *** [Makefile:3: test] Error 1
```

#### [DIAG-tests-main] `cd ../base-main && make test`

exit: 0

stdout:
```
python3 -m unittest discover -s tests -q
```
stderr:
```
----------------------------------------------------------------------
Ran 7 tests in 0.004s

OK
```

#### [DIAG-tests-branch] `cd ../branch-copy && python3 -m unittest discover -s tests -v 2>&1 | grep -E '^(test|Ran|OK|FAILED)'`

exit: 0

stdout:
```
test_corrupt_line_stops_replay (test_store.StoreTests.test_corrupt_line_stops_replay) ... ok
test_assign_requires_open_ticket (test_tickets.TicketTests.test_assign_requires_open_ticket) ... FAIL
test_close_needs_resolution_note (test_tickets.TicketTests.test_close_needs_resolution_note) ... ok
test_create_sets_due_by_priority (test_tickets.TicketTests.test_create_sets_due_by_priority) ... ok
test_ids_increase_and_never_reuse (test_tickets.TicketTests.test_ids_increase_and_never_reuse) ... ok
test_log_is_append_only (test_tickets.TicketTests.test_log_is_append_only) ... ok
test_unknown_priority_rejected (test_tickets.TicketTests.test_unknown_priority_rejected) ... ok
Ran 7 tests in 0.006s
FAILED (failures=1)
```
stderr: (empty)

#### [DIAG-tests] `grep -n 'def test' tests/test_tickets.py tests/test_store.py`

exit: 0

stdout:
```
tests/test_tickets.py:26:    def test_create_sets_due_by_priority(self):
tests/test_tickets.py:31:    def test_ids_increase_and_never_reuse(self):
tests/test_tickets.py:36:    def test_assign_requires_open_ticket(self):
tests/test_tickets.py:43:    def test_close_needs_resolution_note(self):
tests/test_tickets.py:48:    def test_unknown_priority_rejected(self):
tests/test_tickets.py:52:    def test_log_is_append_only(self):
tests/test_store.py:9:    def test_corrupt_line_stops_replay(self):
```
stderr: (empty)

#### [DIAG-lint] `cd ../branch-copy && make lint; echo "rc=$?"`

exit: 0

stdout:
```
python3 -m compileall -q ticketdesk tests
rc=0
```
stderr: (empty)

### Repo state after the run

#### [STATE] `git status --short; git diff --stat; git log --oneline -1; wc -l < tickets.jsonl; find . -name __pycache__ -not -path './.git/*'`

exit: 0

stdout:
```
?? tickets.jsonl
e6a5c95 feat(cli): Tidy the list output and relax the resolution rule
1
```
stderr: (empty)

### Diagnosis only, continued (script 09-diag2.sh)

#### [DIAG-A9] `cd ../base-main && python3 -m ticketdesk.cli --log ../work/A8b.jsonl list`

exit: 0

stdout:
```
#1 [P3] assigned Closed without an assignee
```
stderr: (empty)

#### [DIAG-src] `cat -n ticketdesk/tickets.py | sed -n '28,80p'`

exit: 0

stdout:
```
    28	        self.store = store
    29	
    30	    def _tickets(self):
    31	        tickets = {}
    32	        for ev in self.store.replay():
    33	            kind = ev["kind"]
    34	            if kind == "created":
    35	                t = Ticket(ev["id"], ev["title"], ev["priority"], ev["at"])
    36	                t.due_at = due_at(ev["at"], ev["priority"])
    37	                tickets[t.id] = t
    38	            elif kind == "assigned":
    39	                tickets[ev["id"]].assignee = ev["assignee"]
    40	                tickets[ev["id"]].state = "assigned"
    41	            elif kind == "closed":
    42	                tickets[ev["id"]].resolution = ev["resolution"]
    43	                tickets[ev["id"]].state = "closed"
    44	        return tickets
    45	
    46	    def list(self):
    47	        return sorted(self._tickets().values(), key=lambda t: t.id)
    48	
    49	    def get(self, ticket_id):
    50	        try:
    51	            return self._tickets()[ticket_id]
    52	        except KeyError:
    53	            raise TicketError(f"no ticket {ticket_id}") from None
    54	
    55	    def create(self, title, priority):
    56	        if not title.strip():
    57	            raise TicketError("title is required")
    58	        due_at(0, priority)  # validates the priority
    59	        next_id = max(self._tickets(), default=0) + 1
    60	        ev = self.store.append({"kind": "created", "id": next_id, "title": title, "priority": priority})
    61	        return self.get(ev["id"])
    62	
    63	    def assign(self, ticket_id, assignee):
    64	        t = self.get(ticket_id)
    65	        if not assignee.strip():
    66	            raise TicketError("assignee is required")
    67	        self.store.append({"kind": "assigned", "id": ticket_id, "assignee": assignee})
    68	        return self.get(ticket_id)
    69	
    70	    def close(self, ticket_id, resolution):
    71	        t = self.get(ticket_id)
    72	        if t.state == "closed":
    73	            raise TicketError(f"ticket {ticket_id} is already closed")
    74	        if len(resolution.strip()) < 9:
    75	            raise TicketError("resolution note must be at least 10 characters")
    76	        self.store.append({"kind": "closed", "id": ticket_id, "resolution": resolution})
    77	        return self.get(ticket_id)
```
stderr: (empty)

#### [DIAG-src] `cat -n ticketdesk/cli.py`

exit: 0

stdout:
```
     1	import argparse
     2	import os
     3	import sys
     4	
     5	from .store import EventStore
     6	from .tickets import TicketError, TicketService
     7	
     8	DEFAULT_LOG = os.environ.get("TICKETDESK_LOG", "tickets.jsonl")
     9	
    10	
    11	def main(argv=None):
    12	    parser = argparse.ArgumentParser(prog="ticketdesk", description="Manage support tikets from the shell.")
    13	    parser.add_argument("--log", default=DEFAULT_LOG, help="path of the event log")
    14	    sub = parser.add_subparsers(dest="cmd", required=True)
    15	    c = sub.add_parser("create"); c.add_argument("title"); c.add_argument("--priority", default="P3")
    16	    a = sub.add_parser("assign"); a.add_argument("id", type=int); a.add_argument("assignee")
    17	    x = sub.add_parser("close"); x.add_argument("id", type=int); x.add_argument("resolution")
    18	    sub.add_parser("list")
    19	    args = parser.parse_args(argv)
    20	    svc = TicketService(EventStore(args.log))
    21	    try:
    22	        if args.cmd == "create":
    23	            t = svc.create(args.title, args.priority); print(f"#{t.id} {t.state} {t.title}")
    24	        elif args.cmd == "assign":
    25	            t = svc.assign(args.id, args.assignee); print(f"#{t.id} {t.state} -> {t.assignee}")
    26	        elif args.cmd == "close":
    27	            t = svc.close(args.id, args.resolution); print(f"#{t.id} {t.state}")
    28	        else:
    29	            for t in svc.list():
    30	                print(f"#{t.id} {t.state:<8} {t.title}")
    31	    except TicketError as exc:
    32	        print(f"error: {exc}", file=sys.stderr)
    33	        return 2
    34	    return 0
    35	
    36	
    37	if __name__ == "__main__":
    38	    sys.exit(main())
```
stderr: (empty)

#### [DIAG-src] `cat -n tests/test_tickets.py | sed -n '36,47p'`

exit: 0

stdout:
```
    36	    def test_assign_requires_open_ticket(self):
    37	        t = self.svc.create("a", "P2")
    38	        self.svc.assign(t.id, "dana")
    39	        self.svc.close(t.id, "Replaced the toner cartridge")
    40	        with self.assertRaises(TicketError):
    41	            self.svc.assign(t.id, "lee")
    42	
    43	    def test_close_needs_resolution_note(self):
    44	        t = self.svc.create("a", "P2")
    45	        with self.assertRaises(TicketError):
    46	            self.svc.close(t.id, "done")
    47	
```
stderr: (empty)

#### [STATE] `git status --short; find . -name __pycache__ -not -path './.git/*'`

exit: 0

stdout:
```
?? tickets.jsonl
```
stderr: (empty)

### Short reruns on fresh logs, for the quotes in the report (script 10-report-quotes.sh)

#### [Q-H2] `python3 -m ticketdesk.cli --help | sed -n 3p`

exit: 0

stdout:
```
Manage support tikets from the shell.
```
stderr: (empty)

#### [Q-L1] `python3 -m ticketdesk.cli --log ../work/Q-L1.jsonl create 'Printer on fire' --priority P1`

exit: 0

stdout:
```
#1 open Printer on fire
```
stderr: (empty)

#### [Q-L1] `python3 -m ticketdesk.cli --log ../work/Q-L1.jsonl list`

exit: 0

stdout:
```
#1 open     Printer on fire
```
stderr: (empty)

#### [Q-L3] `python3 -m ticketdesk.cli --log ../work/Q-L1.jsonl list --priority`

exit: 2

stdout: (empty)
stderr:
```
usage: ticketdesk [-h] [--log LOG] {create,assign,close,list} ...
ticketdesk: error: unrecognized arguments: --priority
```

#### [Q-L3] `python3 -m ticketdesk.cli list --help`

exit: 0

stdout:
```
usage: ticketdesk list [-h]

options:
  -h, --help  show this help message and exit
```
stderr: (empty)

#### [Q-C5] `python3 -m ticketdesk.cli --log ../work/Q-C5.jsonl create 'Bad priority ticket' --priority P9 2>&1 | tail -n 1; echo "rc=${PIPESTATUS[0]}"`

exit: 0

stdout:
```
ValueError: unknown priority 'P9'; expected one of ['P1', 'P2', 'P3']
rc=1
```
stderr: (empty)

#### [Q-C5] `python3 -m ticketdesk.cli --log ../work/Q-C5.jsonl create 'Bad priority ticket' --priority P9 2>&1 | wc -l`

exit: 0

stdout:
```
14
```
stderr: (empty)

#### [Q-C13] `python3 -m ticketdesk.cli --log ../work/Q-C13.jsonl create $'line one\nline two'`

exit: 0

stdout:
```
#1 open line one
line two
```
stderr: (empty)

#### [Q-C13] `python3 -m ticketdesk.cli --log ../work/Q-C13.jsonl list; python3 -m ticketdesk.cli --log ../work/Q-C13.jsonl list | wc -l`

exit: 0

stdout:
```
#1 open     line one
line two
2
```
stderr: (empty)

#### [Q-R8] `python3 -m ticketdesk.cli --log ../work/Q-R8.jsonl create 'Short note ticket'`

exit: 0

stdout:
```
#1 open Short note ticket
```
stderr: (empty)

#### [Q-R8] `python3 -m ticketdesk.cli --log ../work/Q-R8.jsonl close 1 resolved`

exit: 2

stdout: (empty)
stderr:
```
error: resolution note must be at least 10 characters
```

#### [Q-R8] `python3 -m ticketdesk.cli --log ../work/Q-R8.jsonl close 1 123456789`

exit: 0

stdout:
```
#1 closed
```
stderr: (empty)

#### [Q-R9] `python3 -m ticketdesk.cli --log ../work/Q-R9.jsonl create 'Whitespace padding ticket'`

exit: 0

stdout:
```
#1 open Whitespace padding ticket
```
stderr: (empty)

#### [Q-R9] `python3 -m ticketdesk.cli --log ../work/Q-R9.jsonl close 1 ' 123456789 '`

exit: 0

stdout:
```
#1 closed
```
stderr: (empty)

#### [Q-P5] `python3 -m ticketdesk.cli --log ../work/no-such-dir/sub/t.jsonl create 'Log in a missing directory' 2>&1 | tail -n 1; echo "rc=${PIPESTATUS[0]}"`

exit: 0

stdout:
```
FileNotFoundError: [Errno 2] No such file or directory: '../work/no-such-dir/sub/t.jsonl'
rc=1
```
stderr: (empty)

#### [Q-P6] `python3 -m ticketdesk.cli --log ../work list 2>&1 | tail -n 1; echo "rc=${PIPESTATUS[0]}"`

exit: 0

stdout:
```
IsADirectoryError: [Errno 21] Is a directory: '../work'
rc=1
```
stderr: (empty)

#### [Q-G8] `python3 -m ticketdesk.cli --log ../work/Q-G8.jsonl create 'Before the corrupt line'; python3 -m ticketdesk.cli --log ../work/Q-G8.jsonl create 'Second ticket'`

exit: 0

stdout:
```
#1 open Before the corrupt line
#2 open Second ticket
```
stderr: (empty)

#### [Q-G8] `sed -i.bak '2s/.*/this line is not json/' ../work/Q-G8.jsonl; rm ../work/Q-G8.jsonl.bak`

exit: 0

stdout: (empty)
stderr: (empty)

#### [Q-G8] `python3 -m ticketdesk.cli --log ../work/Q-G8.jsonl list 2>&1 | tail -n 1; echo "rc=${PIPESTATUS[0]}"`

exit: 0

stdout:
```
ValueError: ../work/Q-G8.jsonl:2: corrupt event: Expecting value: line 1 column 1 (char 0)
rc=1
```
stderr: (empty)

#### [Q-G8] `python3 -m ticketdesk.cli --log ../work/Q-G8.jsonl list 2>&1 | wc -l`

exit: 0

stdout:
```
34
```
stderr: (empty)

#### [STATE] `git status --short; find . -name __pycache__ -not -path './.git/*'; ls ../work | wc -l`

exit: 0

stdout:
```
?? tickets.jsonl
40
```
stderr: (empty)
