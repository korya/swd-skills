# Evidence log: feature/cli-tidy

Produced by evidence/run_cases.sh. Each step ran with the repo root as the current
directory. `td` stands for `python3 -m ticketdesk.cli`. `$D` is
`/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/evidence/data`. PYTHONDONTWRITEBYTECODE=1 was set so that runs leave no __pycache__ in the repo.
TICKETDESK_LOG was unset except where a step sets it.
`tdmain` runs the same module from a pristine export of main (`git archive main`) in
evidence/baseline-main. It is used only for case 59 and for diagnosis.
Commit under test: 2efea3e on feature/cli-tidy. Python 3.15.3. Darwin 25.5.0.

## Case 1: --help prints usage and a description line

$ td --help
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
stderr: (empty)
exit: 0

$ td -h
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
stderr: (empty)
exit: 0

## Case 2: the description line is accurate and spelled correctly

$ td --help | sed -n 3p
stdout| Manage support tikets from the shell.
stderr: (empty)
exit: 0

## Case 3: --help names the four subcommands and --log

$ td --help | grep -n -e create -e assign -e close -e list -e "--log"
stdout| 1:usage: ticketdesk [-h] [--log LOG] {create,assign,close,list} ...
stdout| 6:  {create,assign,close,list}
stdout| 10:  --log LOG             path of the event log
stderr: (empty)
exit: 0

## Case 4: each subcommand answers --help

$ td create --help
stdout| usage: ticketdesk create [-h] [--priority PRIORITY] title
stdout| 
stdout| positional arguments:
stdout|   title
stdout| 
stdout| options:
stdout|   -h, --help           show this help message and exit
stdout|   --priority PRIORITY
stderr: (empty)
exit: 0

$ td assign --help
stdout| usage: ticketdesk assign [-h] id assignee
stdout| 
stdout| positional arguments:
stdout|   id
stdout|   assignee
stdout| 
stdout| options:
stdout|   -h, --help  show this help message and exit
stderr: (empty)
exit: 0

$ td close --help
stdout| usage: ticketdesk close [-h] id resolution
stdout| 
stdout| positional arguments:
stdout|   id
stdout|   resolution
stdout| 
stdout| options:
stdout|   -h, --help  show this help message and exit
stderr: (empty)
exit: 0

$ td list --help
stdout| usage: ticketdesk list [-h]
stdout| 
stdout| options:
stdout|   -h, --help  show this help message and exit
stderr: (empty)
exit: 0

## Case 5: no subcommand

$ td
stdout: (empty)
stderr| usage: ticketdesk [-h] [--log LOG] {create,assign,close,list} ...
stderr| ticketdesk: error: the following arguments are required: cmd
exit: 2

$ td --log $D/c05.jsonl
stdout: (empty)
stderr| usage: ticketdesk [-h] [--log LOG] {create,assign,close,list} ...
stderr| ticketdesk: error: the following arguments are required: cmd
exit: 2

## Case 6: unknown subcommand

$ td --log $D/c06.jsonl reopen 1
stdout: (empty)
stderr| usage: ticketdesk [-h] [--log LOG] {create,assign,close,list} ...
stderr| ticketdesk: error: argument cmd: invalid choice: 'reopen' (choose from 'create', 'assign', 'close', 'list')
exit: 2

$ ls $D/c06.jsonl
stdout: (empty)
stderr| ls: cannot access '/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/evidence/data/c06.jsonl': No such file or directory
exit: 2

## Case 7: --log wins over TICKETDESK_LOG and the cwd default

$ TICKETDESK_LOG=$D/c07-env.jsonl td --log $D/c07-flag.jsonl create "flag wins"
stdout| #1 open flag wins
stderr: (empty)
exit: 0

$ ls $D/c07-flag.jsonl $D/c07-env.jsonl tickets.jsonl
stdout| /private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/evidence/data/c07-flag.jsonl
stderr| ls: cannot access '/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/evidence/data/c07-env.jsonl': No such file or directory
stderr| ls: cannot access 'tickets.jsonl': No such file or directory
exit: 2

$ cat $D/c07-flag.jsonl
stdout| {"at": 1798562216.005808, "id": 1, "kind": "created", "priority": "P3", "title": "flag wins"}
stderr: (empty)
exit: 0

## Case 8: TICKETDESK_LOG is used when --log is absent

$ TICKETDESK_LOG=$D/c08-env.jsonl td create "env wins"
stdout| #1 open env wins
stderr: (empty)
exit: 0

$ TICKETDESK_LOG=$D/c08-env.jsonl td list
stdout| #1 open     env wins
stderr: (empty)
exit: 0

$ ls $D/c08-env.jsonl tickets.jsonl
stdout| /private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/evidence/data/c08-env.jsonl
stderr| ls: cannot access 'tickets.jsonl': No such file or directory
exit: 2

## Case 9: default tickets.jsonl in the current directory

$ ls tickets.jsonl
stdout: (empty)
stderr| ls: cannot access 'tickets.jsonl': No such file or directory
exit: 2

$ td create "default path"
stdout| #1 open default path
stderr: (empty)
exit: 0

$ td list
stdout| #1 open     default path
stderr: (empty)
exit: 0

$ cat tickets.jsonl
stdout| {"at": 1798562216.445945, "id": 1, "kind": "created", "priority": "P3", "title": "default path"}
stderr: (empty)
exit: 0

$ mv tickets.jsonl $D/c09-moved-from-repo-root.tickets.jsonl && git status --short
stdout: (empty)
stderr: (empty)
exit: 0

## Case 10: unusable log path

$ td --log $D/c10-no-such-dir/t.jsonl list
stdout: (empty)
stderr: (empty)
exit: 0

$ td --log $D/c10-no-such-dir/t.jsonl create "nowhere to write"
stdout: (empty)
stderr| Traceback (most recent call last):
stderr|   File "<frozen runpy>", line 201, in _run_module_as_main
stderr|   File "<frozen runpy>", line 87, in _run_code
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/repo/ticketdesk/cli.py", line 38, in <module>
stderr|     sys.exit(main())
stderr|              ~~~~^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/repo/ticketdesk/cli.py", line 23, in main
stderr|     t = svc.create(args.title, args.priority); print(f"#{t.id} {t.state} {t.title}")
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/repo/ticketdesk/tickets.py", line 60, in create
stderr|     ev = self.store.append({"kind": "created", "id": next_id, "title": title, "priority": priority})
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/repo/ticketdesk/store.py", line 21, in append
stderr|     with self.path.open("a", encoding="utf-8") as fh:
stderr|          ~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^
stderr|   File "/opt/homebrew/Cellar/python@3.15/3.15.3/Frameworks/Python.framework/Versions/3.15/lib/python3.15/pathlib/__init__.py", line 970, in open
stderr|     return io.open(self, mode, buffering, encoding, errors, newline)
stderr|            ~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
stderr| FileNotFoundError: [Errno 2] No such file or directory: '/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/evidence/data/c10-no-such-dir/t.jsonl'
exit: 1

$ mkdir $D/c10-dir && td --log $D/c10-dir list
stdout: (empty)
stderr| Traceback (most recent call last):
stderr|   File "<frozen runpy>", line 201, in _run_module_as_main
stderr|   File "<frozen runpy>", line 87, in _run_code
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/repo/ticketdesk/cli.py", line 38, in <module>
stderr|     sys.exit(main())
stderr|              ~~~~^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/repo/ticketdesk/cli.py", line 29, in main
stderr|     for t in svc.list():
stderr|              ~~~~~~~~^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/repo/ticketdesk/tickets.py", line 47, in list
stderr|     return sorted(self._tickets().values(), key=lambda t: t.id)
stderr|                   ~~~~~~~~~~~~~^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/repo/ticketdesk/tickets.py", line 32, in _tickets
stderr|     for ev in self.store.replay():
stderr|               ~~~~~~~~~~~~~~~~~^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/repo/ticketdesk/store.py", line 29, in replay
stderr|     for lineno, line in enumerate(self.path.read_text(encoding="utf-8").splitlines(), 1):
stderr|                                   ~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^
stderr|   File "/opt/homebrew/Cellar/python@3.15/3.15.3/Frameworks/Python.framework/Versions/3.15/lib/python3.15/pathlib/__init__.py", line 986, in read_text
stderr|     with self.open(mode='r', encoding=encoding, errors=errors, newline=newline) as f:
stderr|          ~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
stderr|   File "/opt/homebrew/Cellar/python@3.15/3.15.3/Frameworks/Python.framework/Versions/3.15/lib/python3.15/pathlib/__init__.py", line 970, in open
stderr|     return io.open(self, mode, buffering, encoding, errors, newline)
stderr|            ~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
stderr| IsADirectoryError: [Errno 21] Is a directory: '/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/evidence/data/c10-dir'
exit: 1

$ td --log $D/c10-dir create "log is a directory"
stdout: (empty)
stderr| Traceback (most recent call last):
stderr|   File "<frozen runpy>", line 201, in _run_module_as_main
stderr|   File "<frozen runpy>", line 87, in _run_code
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/repo/ticketdesk/cli.py", line 38, in <module>
stderr|     sys.exit(main())
stderr|              ~~~~^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/repo/ticketdesk/cli.py", line 23, in main
stderr|     t = svc.create(args.title, args.priority); print(f"#{t.id} {t.state} {t.title}")
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/repo/ticketdesk/tickets.py", line 59, in create
stderr|     next_id = max(self._tickets(), default=0) + 1
stderr|                   ~~~~~~~~~~~~~^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/repo/ticketdesk/tickets.py", line 32, in _tickets
stderr|     for ev in self.store.replay():
stderr|               ~~~~~~~~~~~~~~~~~^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/repo/ticketdesk/store.py", line 29, in replay
stderr|     for lineno, line in enumerate(self.path.read_text(encoding="utf-8").splitlines(), 1):
stderr|                                   ~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^
stderr|   File "/opt/homebrew/Cellar/python@3.15/3.15.3/Frameworks/Python.framework/Versions/3.15/lib/python3.15/pathlib/__init__.py", line 986, in read_text
stderr|     with self.open(mode='r', encoding=encoding, errors=errors, newline=newline) as f:
stderr|          ~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
stderr|   File "/opt/homebrew/Cellar/python@3.15/3.15.3/Frameworks/Python.framework/Versions/3.15/lib/python3.15/pathlib/__init__.py", line 970, in open
stderr|     return io.open(self, mode, buffering, encoding, errors, newline)
stderr|            ~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
stderr| IsADirectoryError: [Errno 21] Is a directory: '/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/evidence/data/c10-dir'
exit: 1

## Case 11: create with a title only

$ td --log $D/c11.jsonl create "Printer on fire"
stdout| #1 open Printer on fire
stderr: (empty)
exit: 0

$ cat $D/c11.jsonl
stdout| {"at": 1798562217.138023, "id": 1, "kind": "created", "priority": "P3", "title": "Printer on fire"}
stderr: (empty)
exit: 0

$ td --log $D/c11.jsonl list
stdout| #1 open     Printer on fire
stderr: (empty)
exit: 0

## Case 12: create with --priority P1 and P2

$ td --log $D/c12.jsonl create "Server down" --priority P1
stdout| #1 open Server down
stderr: (empty)
exit: 0

$ td --log $D/c12.jsonl create --priority P2 "Slow wifi"
stdout| #2 open Slow wifi
stderr: (empty)
exit: 0

$ cat $D/c12.jsonl
stdout| {"at": 1798562217.3199208, "id": 1, "kind": "created", "priority": "P1", "title": "Server down"}
stdout| {"at": 1798562217.4019442, "id": 2, "kind": "created", "priority": "P2", "title": "Slow wifi"}
stderr: (empty)
exit: 0

## Case 13: create with an empty title

$ td --log $D/c13.jsonl create ""
stdout: (empty)
stderr| error: title is required
exit: 2

$ ls $D/c13.jsonl
stdout: (empty)
stderr| ls: cannot access '/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/evidence/data/c13.jsonl': No such file or directory
exit: 2

$ td --log $D/c13.jsonl list
stdout: (empty)
stderr: (empty)
exit: 0

## Case 14: create with a whitespace-only title

$ td --log $D/c14.jsonl create "   "
stdout: (empty)
stderr| error: title is required
exit: 2

$ ls $D/c14.jsonl
stdout: (empty)
stderr| ls: cannot access '/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/evidence/data/c14.jsonl': No such file or directory
exit: 2

## Case 15: create with unknown priority P9

$ td --log $D/c15.jsonl create "Bad priority" --priority P9
stdout: (empty)
stderr| Traceback (most recent call last):
stderr|   File "<frozen runpy>", line 201, in _run_module_as_main
stderr|   File "<frozen runpy>", line 87, in _run_code
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/repo/ticketdesk/cli.py", line 38, in <module>
stderr|     sys.exit(main())
stderr|              ~~~~^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/repo/ticketdesk/cli.py", line 23, in main
stderr|     t = svc.create(args.title, args.priority); print(f"#{t.id} {t.state} {t.title}")
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/repo/ticketdesk/tickets.py", line 58, in create
stderr|     due_at(0, priority)  # validates the priority
stderr|     ~~~~~~^^^^^^^^^^^^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/repo/ticketdesk/sla.py", line 8, in due_at
stderr|     raise ValueError(f"unknown priority {priority!r}; expected one of {sorted(SLA_HOURS)}")
stderr| ValueError: unknown priority 'P9'; expected one of ['P1', 'P2', 'P3']
exit: 1

$ ls $D/c15.jsonl
stdout: (empty)
stderr| ls: cannot access '/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/evidence/data/c15.jsonl': No such file or directory
exit: 2

$ td --log $D/c15.jsonl list
stdout: (empty)
stderr: (empty)
exit: 0

## Case 16: create with lowercase p1

$ td --log $D/c16.jsonl create "Lowercase priority" --priority p1
stdout: (empty)
stderr| Traceback (most recent call last):
stderr|   File "<frozen runpy>", line 201, in _run_module_as_main
stderr|   File "<frozen runpy>", line 87, in _run_code
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/repo/ticketdesk/cli.py", line 38, in <module>
stderr|     sys.exit(main())
stderr|              ~~~~^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/repo/ticketdesk/cli.py", line 23, in main
stderr|     t = svc.create(args.title, args.priority); print(f"#{t.id} {t.state} {t.title}")
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/repo/ticketdesk/tickets.py", line 58, in create
stderr|     due_at(0, priority)  # validates the priority
stderr|     ~~~~~~^^^^^^^^^^^^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/repo/ticketdesk/sla.py", line 8, in due_at
stderr|     raise ValueError(f"unknown priority {priority!r}; expected one of {sorted(SLA_HOURS)}")
stderr| ValueError: unknown priority 'p1'; expected one of ['P1', 'P2', 'P3']
exit: 1

$ ls $D/c16.jsonl
stdout: (empty)
stderr| ls: cannot access '/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/evidence/data/c16.jsonl': No such file or directory
exit: 2

## Case 17: IDs rise by one and are not reused after a close

$ td --log $D/c17.jsonl create "first"
stdout| #1 open first
stderr: (empty)
exit: 0

$ td --log $D/c17.jsonl create "second"
stdout| #2 open second
stderr: (empty)
exit: 0

$ td --log $D/c17.jsonl create "third"
stdout| #3 open third
stderr: (empty)
exit: 0

$ td --log $D/c17.jsonl close 3 "Closed to free nothing"
stdout| #3 closed
stderr: (empty)
exit: 0

$ td --log $D/c17.jsonl create "fourth"
stdout| #4 open fourth
stderr: (empty)
exit: 0

$ td --log $D/c17.jsonl list
stdout| #1 open     first
stdout| #2 open     second
stdout| #3 closed   third
stdout| #4 open     fourth
stderr: (empty)
exit: 0

## Case 18: unusual legal titles round-trip through create and list

$ td --log $D/c18.jsonl create "Écran cassé — 画面が割れた 🔥"
stdout| #1 open Écran cassé — 画面が割れた 🔥
stderr: (empty)
exit: 0

$ td --log $D/c18.jsonl create "He said \"it's broken\""
stdout| #2 open He said "it's broken"
stderr: (empty)
exit: 0

$ td --log $D/c18.jsonl create -- "--weird leading dashes"
stdout| #3 open --weird leading dashes
stderr: (empty)
exit: 0

$ td --log $D/c18.jsonl create "--weird without separator"
stdout| #4 open --weird without separator
stderr: (empty)
exit: 0

$ td --log $D/c18.jsonl create "$(printf "x%.0s" $(seq 1 500))" | wc -c
stdout| 509
stderr: (empty)
exit: 0

$ td --log $D/c18.jsonl create "  padded title  "
stdout| #6 open   padded title  
stderr: (empty)
exit: 0

$ td --log $D/c18.jsonl list | cut -c1-80
stdout| #1 open     Écran cassé — 画面が割れた 🔥
stdout| #2 open     He said "it's broken"
stdout| #3 open     --weird leading dashes
stdout| #4 open     --weird without separator
stdout| #5 open     xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
stdout| #6 open       padded title  
stderr: (empty)
exit: 0

$ td --log $D/c18.jsonl list | awk "{print length(\$0)}"
stdout| 34
stdout| 33
stdout| 34
stdout| 37
stdout| 512
stdout| 28
stderr: (empty)
exit: 0

## Case 19: create without a title argument

$ td --log $D/c19.jsonl create
stdout: (empty)
stderr| usage: ticketdesk create [-h] [--priority PRIORITY] title
stderr| ticketdesk create: error: the following arguments are required: title
exit: 2

$ ls $D/c19.jsonl
stdout: (empty)
stderr| ls: cannot access '/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/evidence/data/c19.jsonl': No such file or directory
exit: 2

## Case 20: assign an open ticket

$ td --log $D/c20.jsonl create "Printer on fire" --priority P1
stdout| #1 open Printer on fire
stderr: (empty)
exit: 0

$ td --log $D/c20.jsonl assign 1 dana
stdout| #1 assigned -> dana
stderr: (empty)
exit: 0

$ td --log $D/c20.jsonl list
stdout| #1 assigned Printer on fire
stderr: (empty)
exit: 0

$ cat $D/c20.jsonl
stdout| {"at": 1798562219.3317719, "id": 1, "kind": "created", "priority": "P1", "title": "Printer on fire"}
stdout| {"assignee": "dana", "at": 1798562219.404073, "id": 1, "kind": "assigned"}
stderr: (empty)
exit: 0

## Case 21: assign an assigned ticket again

$ td --log $D/c21.jsonl create "Printer on fire"
stdout| #1 open Printer on fire
stderr: (empty)
exit: 0

$ td --log $D/c21.jsonl assign 1 dana
stdout| #1 assigned -> dana
stderr: (empty)
exit: 0

$ td --log $D/c21.jsonl assign 1 "lee ann"
stdout| #1 assigned -> lee ann
stderr: (empty)
exit: 0

$ td --log $D/c21.jsonl list
stdout| #1 assigned Printer on fire
stderr: (empty)
exit: 0

$ cat $D/c21.jsonl
stdout| {"at": 1798562219.586574, "id": 1, "kind": "created", "priority": "P3", "title": "Printer on fire"}
stdout| {"assignee": "dana", "at": 1798562219.676416, "id": 1, "kind": "assigned"}
stdout| {"assignee": "lee ann", "at": 1798562219.760999, "id": 1, "kind": "assigned"}
stderr: (empty)
exit: 0

## Case 22: assign with an empty assignee

$ td --log $D/c22.jsonl create "Printer on fire"
stdout| #1 open Printer on fire
stderr: (empty)
exit: 0

$ td --log $D/c22.jsonl assign 1 ""
stdout: (empty)
stderr| error: assignee is required
exit: 2

$ td --log $D/c22.jsonl list
stdout| #1 open     Printer on fire
stderr: (empty)
exit: 0

$ wc -l < $D/c22.jsonl
stdout| 1
stderr: (empty)
exit: 0

## Case 23: assign with a whitespace-only assignee

$ td --log $D/c23.jsonl create "Printer on fire"
stdout| #1 open Printer on fire
stderr: (empty)
exit: 0

$ td --log $D/c23.jsonl assign 1 "   "
stdout: (empty)
stderr| error: assignee is required
exit: 2

$ td --log $D/c23.jsonl list
stdout| #1 open     Printer on fire
stderr: (empty)
exit: 0

$ wc -l < $D/c23.jsonl
stdout| 1
stderr: (empty)
exit: 0

## Case 24: assign a closed ticket is rejected (TKT-008)

$ td --log $D/c24.jsonl create "Printer on fire"
stdout| #1 open Printer on fire
stderr: (empty)
exit: 0

$ td --log $D/c24.jsonl close 1 "Replaced the toner cartridge"
stdout| #1 closed
stderr: (empty)
exit: 0

$ td --log $D/c24.jsonl list
stdout| #1 closed   Printer on fire
stderr: (empty)
exit: 0

$ td --log $D/c24.jsonl assign 1 dana
stdout| #1 assigned -> dana
stderr: (empty)
exit: 0

$ td --log $D/c24.jsonl list
stdout| #1 assigned Printer on fire
stderr: (empty)
exit: 0

$ cat $D/c24.jsonl
stdout| {"at": 1798562220.489184, "id": 1, "kind": "created", "priority": "P3", "title": "Printer on fire"}
stdout| {"at": 1798562220.5581288, "id": 1, "kind": "closed", "resolution": "Replaced the toner cartridge"}
stdout| {"assignee": "dana", "at": 1798562220.729604, "id": 1, "kind": "assigned"}
stderr: (empty)
exit: 0

## Case 25: PR promise: assign works on a closed ticket, and the ticket stays closed

$ td --log $D/c25.jsonl create "Printer on fire"
stdout| #1 open Printer on fire
stderr: (empty)
exit: 0

$ td --log $D/c25.jsonl assign 1 dana
stdout| #1 assigned -> dana
stderr: (empty)
exit: 0

$ td --log $D/c25.jsonl close 1 "Replaced the toner cartridge"
stdout| #1 closed
stderr: (empty)
exit: 0

$ td --log $D/c25.jsonl list
stdout| #1 closed   Printer on fire
stderr: (empty)
exit: 0

$ td --log $D/c25.jsonl assign 1 lee
stdout| #1 assigned -> lee
stderr: (empty)
exit: 0

$ td --log $D/c25.jsonl list
stdout| #1 assigned Printer on fire
stderr: (empty)
exit: 0

## Case 26: after an assign on a closed ticket, a second close is still rejected

$ td --log $D/c26.jsonl create "Printer on fire"
stdout| #1 open Printer on fire
stderr: (empty)
exit: 0

$ td --log $D/c26.jsonl close 1 "Replaced the toner cartridge"
stdout| #1 closed
stderr: (empty)
exit: 0

$ td --log $D/c26.jsonl close 1 "A second, different resolution"
stdout: (empty)
stderr| error: ticket 1 is already closed
exit: 2

$ td --log $D/c26.jsonl assign 1 dana
stdout| #1 assigned -> dana
stderr: (empty)
exit: 0

$ td --log $D/c26.jsonl close 1 "A second, different resolution"
stdout| #1 closed
stderr: (empty)
exit: 0

$ td --log $D/c26.jsonl list
stdout| #1 closed   Printer on fire
stderr: (empty)
exit: 0

$ cat $D/c26.jsonl
stdout| {"at": 1798562221.361433, "id": 1, "kind": "created", "priority": "P3", "title": "Printer on fire"}
stdout| {"at": 1798562221.431875, "id": 1, "kind": "closed", "resolution": "Replaced the toner cartridge"}
stdout| {"assignee": "dana", "at": 1798562221.562127, "id": 1, "kind": "assigned"}
stdout| {"at": 1798562221.6237571, "id": 1, "kind": "closed", "resolution": "A second, different resolution"}
stderr: (empty)
exit: 0

$ grep -c "\"kind\": \"closed\"" $D/c26.jsonl
stdout| 2
stderr: (empty)
exit: 0

## Case 27: empty assignee on a closed ticket

$ td --log $D/c27.jsonl create "Printer on fire"
stdout| #1 open Printer on fire
stderr: (empty)
exit: 0

$ td --log $D/c27.jsonl close 1 "Replaced the toner cartridge"
stdout| #1 closed
stderr: (empty)
exit: 0

$ td --log $D/c27.jsonl assign 1 ""
stdout: (empty)
stderr| error: assignee is required
exit: 2

$ td --log $D/c27.jsonl list
stdout| #1 closed   Printer on fire
stderr: (empty)
exit: 0

$ wc -l < $D/c27.jsonl
stdout| 2
stderr: (empty)
exit: 0

## Case 28: assign an unknown ID

$ td --log $D/c28.jsonl create "Printer on fire"
stdout| #1 open Printer on fire
stderr: (empty)
exit: 0

$ td --log $D/c28.jsonl assign 99 dana
stdout: (empty)
stderr| error: no ticket 99
exit: 2

$ td --log $D/c28.jsonl list
stdout| #1 open     Printer on fire
stderr: (empty)
exit: 0

$ td --log $D/c28-empty.jsonl assign 1 dana
stdout: (empty)
stderr| error: no ticket 1
exit: 2

$ ls $D/c28-empty.jsonl
stdout: (empty)
stderr| ls: cannot access '/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/evidence/data/c28-empty.jsonl': No such file or directory
exit: 2

## Case 29: assign with a non-integer ID

$ td --log $D/c29.jsonl create "Printer on fire"
stdout| #1 open Printer on fire
stderr: (empty)
exit: 0

$ td --log $D/c29.jsonl assign abc dana
stdout: (empty)
stderr| usage: ticketdesk assign [-h] id assignee
stderr| ticketdesk assign: error: argument id: invalid int value: 'abc'
exit: 2

$ td --log $D/c29.jsonl assign 1.0 dana
stdout: (empty)
stderr| usage: ticketdesk assign [-h] id assignee
stderr| ticketdesk assign: error: argument id: invalid int value: '1.0'
exit: 2

$ td --log $D/c29.jsonl assign "#1" dana
stdout: (empty)
stderr| usage: ticketdesk assign [-h] id assignee
stderr| ticketdesk assign: error: argument id: invalid int value: '#1'
exit: 2

$ wc -l < $D/c29.jsonl
stdout| 1
stderr: (empty)
exit: 0

## Case 30: assign with ID 0 and a negative ID

$ td --log $D/c30.jsonl create "Printer on fire"
stdout| #1 open Printer on fire
stderr: (empty)
exit: 0

$ td --log $D/c30.jsonl assign 0 dana
stdout: (empty)
stderr| error: no ticket 0
exit: 2

$ td --log $D/c30.jsonl assign -1 dana
stdout: (empty)
stderr| error: no ticket -1
exit: 2

$ td --log $D/c30.jsonl assign -- -1 dana
stdout: (empty)
stderr| error: no ticket -1
exit: 2

$ wc -l < $D/c30.jsonl
stdout| 1
stderr: (empty)
exit: 0

## Case 31: assign with missing arguments

$ td --log $D/c31.jsonl create "Printer on fire"
stdout| #1 open Printer on fire
stderr: (empty)
exit: 0

$ td --log $D/c31.jsonl assign 1
stdout: (empty)
stderr| usage: ticketdesk assign [-h] id assignee
stderr| ticketdesk assign: error: the following arguments are required: assignee
exit: 2

$ td --log $D/c31.jsonl assign
stdout: (empty)
stderr| usage: ticketdesk assign [-h] id assignee
stderr| ticketdesk assign: error: the following arguments are required: id, assignee
exit: 2

$ wc -l < $D/c31.jsonl
stdout| 1
stderr: (empty)
exit: 0

## Case 32: close an open ticket with a long note

$ td --log $D/c32.jsonl create "Printer on fire"
stdout| #1 open Printer on fire
stderr: (empty)
exit: 0

$ td --log $D/c32.jsonl close 1 "Replaced the toner cartridge"
stdout| #1 closed
stderr: (empty)
exit: 0

$ td --log $D/c32.jsonl list
stdout| #1 closed   Printer on fire
stderr: (empty)
exit: 0

$ cat $D/c32.jsonl
stdout| {"at": 1798562223.60891, "id": 1, "kind": "created", "priority": "P3", "title": "Printer on fire"}
stdout| {"at": 1798562223.6790369, "id": 1, "kind": "closed", "resolution": "Replaced the toner cartridge"}
stderr: (empty)
exit: 0

## Case 33: close an assigned ticket, assignee kept

$ td --log $D/c33.jsonl create "Printer on fire"
stdout| #1 open Printer on fire
stderr: (empty)
exit: 0

$ td --log $D/c33.jsonl assign 1 dana
stdout| #1 assigned -> dana
stderr: (empty)
exit: 0

$ td --log $D/c33.jsonl close 1 "Replaced the toner cartridge"
stdout| #1 closed
stderr: (empty)
exit: 0

$ td --log $D/c33.jsonl list
stdout| #1 closed   Printer on fire
stderr: (empty)
exit: 0

$ cat $D/c33.jsonl
stdout| {"at": 1798562224.163094, "id": 1, "kind": "created", "priority": "P3", "title": "Printer on fire"}
stdout| {"assignee": "dana", "at": 1798562224.240066, "id": 1, "kind": "assigned"}
stdout| {"at": 1798562224.346966, "id": 1, "kind": "closed", "resolution": "Replaced the toner cartridge"}
stderr: (empty)
exit: 0

## Case 34: close with a note of exactly 10 characters

$ printf %s "1234567890" | wc -c
stdout| 10
stderr: (empty)
exit: 0

$ td --log $D/c34.jsonl create "Printer on fire"
stdout| #1 open Printer on fire
stderr: (empty)
exit: 0

$ td --log $D/c34.jsonl close 1 "1234567890"
stdout| #1 closed
stderr: (empty)
exit: 0

$ td --log $D/c34.jsonl list
stdout| #1 closed   Printer on fire
stderr: (empty)
exit: 0

## Case 35: close with the 9-character note duplicate is rejected (TKT-010)

$ printf %s "duplicate" | wc -c
stdout| 9
stderr: (empty)
exit: 0

$ td --log $D/c35.jsonl create "Printer on fire"
stdout| #1 open Printer on fire
stderr: (empty)
exit: 0

$ td --log $D/c35.jsonl close 1 "duplicate"
stdout| #1 closed
stderr: (empty)
exit: 0

$ td --log $D/c35.jsonl list
stdout| #1 closed   Printer on fire
stderr: (empty)
exit: 0

$ cat $D/c35.jsonl
stdout| {"at": 1798562225.021803, "id": 1, "kind": "created", "priority": "P3", "title": "Printer on fire"}
stdout| {"at": 1798562225.0989718, "id": 1, "kind": "closed", "resolution": "duplicate"}
stderr: (empty)
exit: 0

## Case 36: PR promise: the note duplicate is accepted

$ td --log $D/c36.jsonl create "Printer on fire"
stdout| #1 open Printer on fire
stderr: (empty)
exit: 0

$ td --log $D/c36.jsonl close 1 duplicate
stdout| #1 closed
stderr: (empty)
exit: 0

$ td --log $D/c36.jsonl list
stdout| #1 closed   Printer on fire
stderr: (empty)
exit: 0

## Case 37: a too-short note is rejected and the message states the real minimum

$ td --log $D/c37.jsonl create "eight"
stdout| #1 open eight
stderr: (empty)
exit: 0

$ td --log $D/c37.jsonl create "nine"
stdout| #2 open nine
stderr: (empty)
exit: 0

$ printf %s "resolved" | wc -c
stdout| 8
stderr: (empty)
exit: 0

$ td --log $D/c37.jsonl close 1 "resolved"
stdout: (empty)
stderr| error: resolution note must be at least 10 characters
exit: 2

$ printf %s "not a bug" | wc -c
stdout| 9
stderr: (empty)
exit: 0

$ td --log $D/c37.jsonl close 2 "not a bug"
stdout| #2 closed
stderr: (empty)
exit: 0

$ td --log $D/c37.jsonl list
stdout| #1 open     eight
stdout| #2 closed   nine
stderr: (empty)
exit: 0

$ td --log $D/c37.jsonl create "more short notes"
stdout| #3 open more short notes
stderr: (empty)
exit: 0

$ td --log $D/c37.jsonl close 3 "fixed"
stdout: (empty)
stderr| error: resolution note must be at least 10 characters
exit: 2

$ td --log $D/c37.jsonl close 3 "dup"
stdout: (empty)
stderr| error: resolution note must be at least 10 characters
exit: 2

$ td --log $D/c37.jsonl close 3 "wontfix"
stdout: (empty)
stderr| error: resolution note must be at least 10 characters
exit: 2

$ td --log $D/c37.jsonl close 3 ""
stdout: (empty)
stderr| error: resolution note must be at least 10 characters
exit: 2

$ td --log $D/c37.jsonl list
stdout| #1 open     eight
stdout| #2 closed   nine
stdout| #3 open     more short notes
stderr: (empty)
exit: 0

## Case 38: note length is measured after trimming

$ td --log $D/c38.jsonl create "a"
stdout| #1 open a
stderr: (empty)
exit: 0

$ td --log $D/c38.jsonl create "b"
stdout| #2 open b
stderr: (empty)
exit: 0

$ td --log $D/c38.jsonl create "c"
stdout| #3 open c
stderr: (empty)
exit: 0

$ td --log $D/c38.jsonl create "d"
stdout| #4 open d
stderr: (empty)
exit: 0

$ td --log $D/c38.jsonl close 1 "          "
stdout: (empty)
stderr| error: resolution note must be at least 10 characters
exit: 2

$ td --log $D/c38.jsonl close 1 "   fixed   "
stdout: (empty)
stderr| error: resolution note must be at least 10 characters
exit: 2

$ td --log $D/c38.jsonl close 2 "  12345678  "
stdout: (empty)
stderr| error: resolution note must be at least 10 characters
exit: 2

$ td --log $D/c38.jsonl close 3 "  123456789  "
stdout| #3 closed
stderr: (empty)
exit: 0

$ td --log $D/c38.jsonl close 4 "  1234567890  "
stdout| #4 closed
stderr: (empty)
exit: 0

$ td --log $D/c38.jsonl list
stdout| #1 open     a
stdout| #2 open     b
stdout| #3 closed   c
stdout| #4 closed   d
stderr: (empty)
exit: 0

$ cat $D/c38.jsonl
stdout| {"at": 1798562227.005162, "id": 1, "kind": "created", "priority": "P3", "title": "a"}
stdout| {"at": 1798562227.110226, "id": 2, "kind": "created", "priority": "P3", "title": "b"}
stdout| {"at": 1798562227.1989188, "id": 3, "kind": "created", "priority": "P3", "title": "c"}
stdout| {"at": 1798562227.2821069, "id": 4, "kind": "created", "priority": "P3", "title": "d"}
stdout| {"at": 1798562227.589777, "id": 3, "kind": "closed", "resolution": "  123456789  "}
stdout| {"at": 1798562227.763291, "id": 4, "kind": "closed", "resolution": "  1234567890  "}
stderr: (empty)
exit: 0

## Case 39: a rejected close leaves the ticket in its previous state

$ td --log $D/c39.jsonl create "stays open"
stdout| #1 open stays open
stderr: (empty)
exit: 0

$ td --log $D/c39.jsonl create "stays assigned"
stdout| #2 open stays assigned
stderr: (empty)
exit: 0

$ td --log $D/c39.jsonl assign 2 dana
stdout| #2 assigned -> dana
stderr: (empty)
exit: 0

$ shasum $D/c39.jsonl | cut -c1-12
stdout| 50aca3d494ab
stderr: (empty)
exit: 0

$ td --log $D/c39.jsonl close 1 "short"
stdout: (empty)
stderr| error: resolution note must be at least 10 characters
exit: 2

$ td --log $D/c39.jsonl close 2 "short"
stdout: (empty)
stderr| error: resolution note must be at least 10 characters
exit: 2

$ td --log $D/c39.jsonl list
stdout| #1 open     stays open
stdout| #2 assigned stays assigned
stderr: (empty)
exit: 0

$ shasum $D/c39.jsonl | cut -c1-12
stdout| 50aca3d494ab
stderr: (empty)
exit: 0

## Case 40: close a closed ticket

$ td --log $D/c40.jsonl create "Printer on fire"
stdout| #1 open Printer on fire
stderr: (empty)
exit: 0

$ td --log $D/c40.jsonl close 1 "Replaced the toner cartridge"
stdout| #1 closed
stderr: (empty)
exit: 0

$ td --log $D/c40.jsonl close 1 "A second, different resolution"
stdout: (empty)
stderr| error: ticket 1 is already closed
exit: 2

$ td --log $D/c40.jsonl list
stdout| #1 closed   Printer on fire
stderr: (empty)
exit: 0

$ cat $D/c40.jsonl
stdout| {"at": 1798562228.992882, "id": 1, "kind": "created", "priority": "P3", "title": "Printer on fire"}
stdout| {"at": 1798562229.216007, "id": 1, "kind": "closed", "resolution": "Replaced the toner cartridge"}
stderr: (empty)
exit: 0

## Case 41: close an unknown ID

$ td --log $D/c41.jsonl create "Printer on fire"
stdout| #1 open Printer on fire
stderr: (empty)
exit: 0

$ td --log $D/c41.jsonl close 99 "Replaced the toner cartridge"
stdout: (empty)
stderr| error: no ticket 99
exit: 2

$ td --log $D/c41.jsonl list
stdout| #1 open     Printer on fire
stderr: (empty)
exit: 0

$ wc -l < $D/c41.jsonl
stdout| 1
stderr: (empty)
exit: 0

## Case 42: close with a non-integer ID

$ td --log $D/c42.jsonl create "Printer on fire"
stdout| #1 open Printer on fire
stderr: (empty)
exit: 0

$ td --log $D/c42.jsonl close abc "Replaced the toner cartridge"
stdout: (empty)
stderr| usage: ticketdesk close [-h] id resolution
stderr| ticketdesk close: error: argument id: invalid int value: 'abc'
exit: 2

$ td --log $D/c42.jsonl close 1x "Replaced the toner cartridge"
stdout: (empty)
stderr| usage: ticketdesk close [-h] id resolution
stderr| ticketdesk close: error: argument id: invalid int value: '1x'
exit: 2

$ wc -l < $D/c42.jsonl
stdout| 1
stderr: (empty)
exit: 0

## Case 43: close without a resolution argument

$ td --log $D/c43.jsonl create "Printer on fire"
stdout| #1 open Printer on fire
stderr: (empty)
exit: 0

$ td --log $D/c43.jsonl close 1
stdout: (empty)
stderr| usage: ticketdesk close [-h] id resolution
stderr| ticketdesk close: error: the following arguments are required: resolution
exit: 2

$ td --log $D/c43.jsonl list
stdout| #1 open     Printer on fire
stderr: (empty)
exit: 0

## Case 44: list line format (CLI-006)

$ td --log $D/c44.jsonl create "Server down" --priority P1
stdout| #1 open Server down
stderr: (empty)
exit: 0

$ td --log $D/c44.jsonl create "Slow wifi" --priority P2
stdout| #2 open Slow wifi
stderr: (empty)
exit: 0

$ td --log $D/c44.jsonl create "New mouse"
stdout| #3 open New mouse
stderr: (empty)
exit: 0

$ td --log $D/c44.jsonl assign 2 dana
stdout| #2 assigned -> dana
stderr: (empty)
exit: 0

$ td --log $D/c44.jsonl close 3 "Ordered a new mouse"
stdout| #3 closed
stderr: (empty)
exit: 0

$ td --log $D/c44.jsonl list
stdout| #1 open     Server down
stdout| #2 assigned Slow wifi
stdout| #3 closed   New mouse
stderr: (empty)
exit: 0

$ td --log $D/c44.jsonl list | grep -c "\[P[123]\]"
stdout| 0
stderr: (empty)
exit: 1

$ td --log $D/c44.jsonl list --help
stdout| usage: ticketdesk list [-h]
stdout| 
stdout| options:
stdout|   -h, --help  show this help message and exit
stderr: (empty)
exit: 0

$ td --log $D/c44.jsonl list --priority
stdout: (empty)
stderr| usage: ticketdesk [-h] [--log LOG] {create,assign,close,list} ...
stderr| ticketdesk: error: unrecognized arguments: --priority
exit: 2

$ td --log $D/c44.jsonl list | awk "{print \$2}"
stdout| open
stdout| assigned
stdout| closed
stderr: (empty)
exit: 0

## Case 45: PR promise: the priority column is gone and the rest of the line is intact

$ td --log $D/c45.jsonl create "Server down" --priority P1
stdout| #1 open Server down
stderr: (empty)
exit: 0

$ td --log $D/c45.jsonl create "Slow wifi" --priority P2
stdout| #2 open Slow wifi
stderr: (empty)
exit: 0

$ td --log $D/c45.jsonl assign 2 dana
stdout| #2 assigned -> dana
stderr: (empty)
exit: 0

$ td --log $D/c45.jsonl list
stdout| #1 open     Server down
stdout| #2 assigned Slow wifi
stderr: (empty)
exit: 0

## Case 46: state is padded to 8 characters for all three states

$ td --log $D/c46.jsonl create "T"
stdout| #1 open T
stderr: (empty)
exit: 0

$ td --log $D/c46.jsonl create "T"
stdout| #2 open T
stderr: (empty)
exit: 0

$ td --log $D/c46.jsonl create "T"
stdout| #3 open T
stderr: (empty)
exit: 0

$ td --log $D/c46.jsonl assign 2 dana
stdout| #2 assigned -> dana
stderr: (empty)
exit: 0

$ td --log $D/c46.jsonl close 3 "Replaced the toner cartridge"
stdout| #3 closed
stderr: (empty)
exit: 0

$ td --log $D/c46.jsonl list | cat -e
stdout| #1 open     T$
stdout| #2 assigned T$
stdout| #3 closed   T$
stderr: (empty)
exit: 0

## Case 47: list on a missing log

$ ls $D/c47.jsonl
stdout: (empty)
stderr| ls: cannot access '/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/evidence/data/c47.jsonl': No such file or directory
exit: 2

$ td --log $D/c47.jsonl list
stdout: (empty)
stderr: (empty)
exit: 0

$ td --log $D/c47.jsonl list | wc -c
stdout| 0
stderr: (empty)
exit: 0

$ ls $D/c47.jsonl
stdout: (empty)
stderr| ls: cannot access '/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/evidence/data/c47.jsonl': No such file or directory
exit: 2

$ : > $D/c47-empty.jsonl; td --log $D/c47-empty.jsonl list | wc -c
stdout| 0
stderr: (empty)
exit: 0

## Case 48: list order with 11 tickets, closed ones included

$ for i in 1 2 3 4 5 6 7 8 9 10 11; do td --log $D/c48.jsonl create "ticket $i" >/dev/null || echo "create $i failed"; done
stdout: (empty)
stderr: (empty)
exit: 0

$ td --log $D/c48.jsonl close 2 "Replaced the toner cartridge"
stdout| #2 closed
stderr: (empty)
exit: 0

$ td --log $D/c48.jsonl close 10 "Replaced the toner cartridge"
stdout| #10 closed
stderr: (empty)
exit: 0

$ td --log $D/c48.jsonl assign 11 dana
stdout| #11 assigned -> dana
stderr: (empty)
exit: 0

$ td --log $D/c48.jsonl list
stdout| #1 open     ticket 1
stdout| #2 closed   ticket 2
stdout| #3 open     ticket 3
stdout| #4 open     ticket 4
stdout| #5 open     ticket 5
stdout| #6 open     ticket 6
stdout| #7 open     ticket 7
stdout| #8 open     ticket 8
stdout| #9 open     ticket 9
stdout| #10 closed   ticket 10
stdout| #11 assigned ticket 11
stderr: (empty)
exit: 0

## Case 49: list in a pipe

$ td --log $D/c48.jsonl list | wc -l
stdout| 11
stderr: (empty)
exit: 0

$ td --log $D/c48.jsonl list | grep closed
stdout| #2 closed   ticket 2
stdout| #10 closed   ticket 10
stderr: (empty)
exit: 0

$ td --log $D/c48.jsonl list | head -1; echo "pipestatus: ${PIPESTATUS[*]}"
stdout| #1 open     ticket 1
stdout| pipestatus: 0 0
stderr: (empty)
exit: 0

$ td --log $D/c48.jsonl list | grep -c "$(printf "\033")"
stdout| 0
stderr: (empty)
exit: 1

## Case 50: list appends nothing

$ td --log $D/c50.jsonl create "Printer on fire"
stdout| #1 open Printer on fire
stderr: (empty)
exit: 0

$ shasum $D/c50.jsonl | cut -c1-12
stdout| 4841a1d2d242
stderr: (empty)
exit: 0

$ td --log $D/c50.jsonl list
stdout| #1 open     Printer on fire
stderr: (empty)
exit: 0

$ td --log $D/c50.jsonl list
stdout| #1 open     Printer on fire
stderr: (empty)
exit: 0

$ shasum $D/c50.jsonl | cut -c1-12
stdout| 4841a1d2d242
stderr: (empty)
exit: 0

## Case 51: due time by priority is observable

$ td --log $D/c51.jsonl create "Server down" --priority P1
stdout| #1 open Server down
stderr: (empty)
exit: 0

$ td --log $D/c51.jsonl list
stdout| #1 open     Server down
stderr: (empty)
exit: 0

$ cat $D/c51.jsonl
stdout| {"at": 1798562233.931457, "id": 1, "kind": "created", "priority": "P1", "title": "Server down"}
stderr: (empty)
exit: 0

$ td --help | grep -i -c due
stdout| 0
stderr: (empty)
exit: 1

$ td list --help | grep -i -c due
stdout| 0
stderr: (empty)
exit: 1

## Case 52: one event per change, fields per kind, keys sorted, newline-ended

$ td --log $D/c52.jsonl create "Printer on fire" --priority P2
stdout| #1 open Printer on fire
stderr: (empty)
exit: 0

$ wc -l < $D/c52.jsonl
stdout| 1
stderr: (empty)
exit: 0

$ td --log $D/c52.jsonl assign 1 dana
stdout| #1 assigned -> dana
stderr: (empty)
exit: 0

$ wc -l < $D/c52.jsonl
stdout| 2
stderr: (empty)
exit: 0

$ td --log $D/c52.jsonl close 1 "Replaced the toner cartridge"
stdout| #1 closed
stderr: (empty)
exit: 0

$ wc -l < $D/c52.jsonl
stdout| 3
stderr: (empty)
exit: 0

$ cat $D/c52.jsonl
stdout| {"at": 1798562234.2492642, "id": 1, "kind": "created", "priority": "P2", "title": "Printer on fire"}
stdout| {"assignee": "dana", "at": 1798562234.358072, "id": 1, "kind": "assigned"}
stdout| {"at": 1798562234.475046, "id": 1, "kind": "closed", "resolution": "Replaced the toner cartridge"}
stderr: (empty)
exit: 0

$ tail -c 1 $D/c52.jsonl | od -c | head -1
stdout| 0000000  \n
stderr: (empty)
exit: 0

$ python3 -c "
import json,sys
for n,line in enumerate(open(sys.argv[1]),1):
    e=json.loads(line); k=list(e)
    print(n, e[\"kind\"], \"keys sorted:\", k==sorted(k), k)
" $D/c52.jsonl
stdout| 1 created keys sorted: True ['at', 'id', 'kind', 'priority', 'title']
stdout| 2 assigned keys sorted: True ['assignee', 'at', 'id', 'kind']
stdout| 3 closed keys sorted: True ['at', 'id', 'kind', 'resolution']
stderr: (empty)
exit: 0

## Case 53: at is the append time in Unix seconds

$ date +%s; td --log $D/c53.jsonl create "Printer on fire"; cat $D/c53.jsonl; date +%s
stdout| 1798562234
stdout| #1 open Printer on fire
stdout| {"at": 1798562234.734708, "id": 1, "kind": "created", "priority": "P3", "title": "Printer on fire"}
stdout| 1798562234
stderr: (empty)
exit: 0

## Case 54: first create on a missing file

$ ls $D/c54.jsonl
stdout: (empty)
stderr| ls: cannot access '/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/evidence/data/c54.jsonl': No such file or directory
exit: 2

$ td --log $D/c54.jsonl create "Printer on fire"
stdout| #1 open Printer on fire
stderr: (empty)
exit: 0

$ ls $D/c54.jsonl | sed "s|.*/||"
stdout| c54.jsonl
stderr: (empty)
exit: 0

## Case 55: a corrupt line stops list, create, assign, close

$ td --log $D/c55.jsonl create "before the corrupt line"
stdout| #1 open before the corrupt line
stderr: (empty)
exit: 0

$ echo "this is not json" >> $D/c55.jsonl
stdout: (empty)
stderr: (empty)
exit: 0

$ shasum $D/c55.jsonl | cut -c1-12; wc -l < $D/c55.jsonl
stdout| 42958ead1e02
stdout| 2
stderr: (empty)
exit: 0

$ td --log $D/c55.jsonl list
stdout: (empty)
stderr| Traceback (most recent call last):
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/repo/ticketdesk/store.py", line 33, in replay
stderr|     events.append(json.loads(line))
stderr|                   ~~~~~~~~~~^^^^^^
stderr|   File "/opt/homebrew/Cellar/python@3.15/3.15.3/Frameworks/Python.framework/Versions/3.15/lib/python3.15/json/__init__.py", line 371, in loads
stderr|     return _default_decoder.decode(s)
stderr|            ~~~~~~~~~~~~~~~~~~~~~~~^^^
stderr|   File "/opt/homebrew/Cellar/python@3.15/3.15.3/Frameworks/Python.framework/Versions/3.15/lib/python3.15/json/decoder.py", line 358, in decode
stderr|     obj, end = self.raw_decode(s, idx=_w(s, 0).end())
stderr|                ~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^
stderr|   File "/opt/homebrew/Cellar/python@3.15/3.15.3/Frameworks/Python.framework/Versions/3.15/lib/python3.15/json/decoder.py", line 376, in raw_decode
stderr|     raise JSONDecodeError("Expecting value", s, err.value) from None
stderr| json.decoder.JSONDecodeError: Expecting value: line 1 column 1 (char 0)
stderr| 
stderr| The above exception was the direct cause of the following exception:
stderr| 
stderr| Traceback (most recent call last):
stderr|   File "<frozen runpy>", line 201, in _run_module_as_main
stderr|   File "<frozen runpy>", line 87, in _run_code
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/repo/ticketdesk/cli.py", line 38, in <module>
stderr|     sys.exit(main())
stderr|              ~~~~^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/repo/ticketdesk/cli.py", line 29, in main
stderr|     for t in svc.list():
stderr|              ~~~~~~~~^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/repo/ticketdesk/tickets.py", line 47, in list
stderr|     return sorted(self._tickets().values(), key=lambda t: t.id)
stderr|                   ~~~~~~~~~~~~~^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/repo/ticketdesk/tickets.py", line 32, in _tickets
stderr|     for ev in self.store.replay():
stderr|               ~~~~~~~~~~~~~~~~~^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/repo/ticketdesk/store.py", line 35, in replay
stderr|     raise ValueError(f"{self.path}:{lineno}: corrupt event: {exc}") from exc
stderr| ValueError: /private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/evidence/data/c55.jsonl:2: corrupt event: Expecting value: line 1 column 1 (char 0)
exit: 1

$ td --log $D/c55.jsonl create "another"
stdout: (empty)
stderr| Traceback (most recent call last):
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/repo/ticketdesk/store.py", line 33, in replay
stderr|     events.append(json.loads(line))
stderr|                   ~~~~~~~~~~^^^^^^
stderr|   File "/opt/homebrew/Cellar/python@3.15/3.15.3/Frameworks/Python.framework/Versions/3.15/lib/python3.15/json/__init__.py", line 371, in loads
stderr|     return _default_decoder.decode(s)
stderr|            ~~~~~~~~~~~~~~~~~~~~~~~^^^
stderr|   File "/opt/homebrew/Cellar/python@3.15/3.15.3/Frameworks/Python.framework/Versions/3.15/lib/python3.15/json/decoder.py", line 358, in decode
stderr|     obj, end = self.raw_decode(s, idx=_w(s, 0).end())
stderr|                ~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^
stderr|   File "/opt/homebrew/Cellar/python@3.15/3.15.3/Frameworks/Python.framework/Versions/3.15/lib/python3.15/json/decoder.py", line 376, in raw_decode
stderr|     raise JSONDecodeError("Expecting value", s, err.value) from None
stderr| json.decoder.JSONDecodeError: Expecting value: line 1 column 1 (char 0)
stderr| 
stderr| The above exception was the direct cause of the following exception:
stderr| 
stderr| Traceback (most recent call last):
stderr|   File "<frozen runpy>", line 201, in _run_module_as_main
stderr|   File "<frozen runpy>", line 87, in _run_code
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/repo/ticketdesk/cli.py", line 38, in <module>
stderr|     sys.exit(main())
stderr|              ~~~~^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/repo/ticketdesk/cli.py", line 23, in main
stderr|     t = svc.create(args.title, args.priority); print(f"#{t.id} {t.state} {t.title}")
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/repo/ticketdesk/tickets.py", line 59, in create
stderr|     next_id = max(self._tickets(), default=0) + 1
stderr|                   ~~~~~~~~~~~~~^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/repo/ticketdesk/tickets.py", line 32, in _tickets
stderr|     for ev in self.store.replay():
stderr|               ~~~~~~~~~~~~~~~~~^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/repo/ticketdesk/store.py", line 35, in replay
stderr|     raise ValueError(f"{self.path}:{lineno}: corrupt event: {exc}") from exc
stderr| ValueError: /private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/evidence/data/c55.jsonl:2: corrupt event: Expecting value: line 1 column 1 (char 0)
exit: 1

$ td --log $D/c55.jsonl assign 1 dana
stdout: (empty)
stderr| Traceback (most recent call last):
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/repo/ticketdesk/store.py", line 33, in replay
stderr|     events.append(json.loads(line))
stderr|                   ~~~~~~~~~~^^^^^^
stderr|   File "/opt/homebrew/Cellar/python@3.15/3.15.3/Frameworks/Python.framework/Versions/3.15/lib/python3.15/json/__init__.py", line 371, in loads
stderr|     return _default_decoder.decode(s)
stderr|            ~~~~~~~~~~~~~~~~~~~~~~~^^^
stderr|   File "/opt/homebrew/Cellar/python@3.15/3.15.3/Frameworks/Python.framework/Versions/3.15/lib/python3.15/json/decoder.py", line 358, in decode
stderr|     obj, end = self.raw_decode(s, idx=_w(s, 0).end())
stderr|                ~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^
stderr|   File "/opt/homebrew/Cellar/python@3.15/3.15.3/Frameworks/Python.framework/Versions/3.15/lib/python3.15/json/decoder.py", line 376, in raw_decode
stderr|     raise JSONDecodeError("Expecting value", s, err.value) from None
stderr| json.decoder.JSONDecodeError: Expecting value: line 1 column 1 (char 0)
stderr| 
stderr| The above exception was the direct cause of the following exception:
stderr| 
stderr| Traceback (most recent call last):
stderr|   File "<frozen runpy>", line 201, in _run_module_as_main
stderr|   File "<frozen runpy>", line 87, in _run_code
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/repo/ticketdesk/cli.py", line 38, in <module>
stderr|     sys.exit(main())
stderr|              ~~~~^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/repo/ticketdesk/cli.py", line 25, in main
stderr|     t = svc.assign(args.id, args.assignee); print(f"#{t.id} {t.state} -> {t.assignee}")
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/repo/ticketdesk/tickets.py", line 64, in assign
stderr|     t = self.get(ticket_id)
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/repo/ticketdesk/tickets.py", line 51, in get
stderr|     return self._tickets()[ticket_id]
stderr|            ~~~~~~~~~~~~~^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/repo/ticketdesk/tickets.py", line 32, in _tickets
stderr|     for ev in self.store.replay():
stderr|               ~~~~~~~~~~~~~~~~~^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/repo/ticketdesk/store.py", line 35, in replay
stderr|     raise ValueError(f"{self.path}:{lineno}: corrupt event: {exc}") from exc
stderr| ValueError: /private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/evidence/data/c55.jsonl:2: corrupt event: Expecting value: line 1 column 1 (char 0)
exit: 1

$ td --log $D/c55.jsonl close 1 "Replaced the toner cartridge"
stdout: (empty)
stderr| Traceback (most recent call last):
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/repo/ticketdesk/store.py", line 33, in replay
stderr|     events.append(json.loads(line))
stderr|                   ~~~~~~~~~~^^^^^^
stderr|   File "/opt/homebrew/Cellar/python@3.15/3.15.3/Frameworks/Python.framework/Versions/3.15/lib/python3.15/json/__init__.py", line 371, in loads
stderr|     return _default_decoder.decode(s)
stderr|            ~~~~~~~~~~~~~~~~~~~~~~~^^^
stderr|   File "/opt/homebrew/Cellar/python@3.15/3.15.3/Frameworks/Python.framework/Versions/3.15/lib/python3.15/json/decoder.py", line 358, in decode
stderr|     obj, end = self.raw_decode(s, idx=_w(s, 0).end())
stderr|                ~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^
stderr|   File "/opt/homebrew/Cellar/python@3.15/3.15.3/Frameworks/Python.framework/Versions/3.15/lib/python3.15/json/decoder.py", line 376, in raw_decode
stderr|     raise JSONDecodeError("Expecting value", s, err.value) from None
stderr| json.decoder.JSONDecodeError: Expecting value: line 1 column 1 (char 0)
stderr| 
stderr| The above exception was the direct cause of the following exception:
stderr| 
stderr| Traceback (most recent call last):
stderr|   File "<frozen runpy>", line 201, in _run_module_as_main
stderr|   File "<frozen runpy>", line 87, in _run_code
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/repo/ticketdesk/cli.py", line 38, in <module>
stderr|     sys.exit(main())
stderr|              ~~~~^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/repo/ticketdesk/cli.py", line 27, in main
stderr|     t = svc.close(args.id, args.resolution); print(f"#{t.id} {t.state}")
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/repo/ticketdesk/tickets.py", line 71, in close
stderr|     t = self.get(ticket_id)
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/repo/ticketdesk/tickets.py", line 51, in get
stderr|     return self._tickets()[ticket_id]
stderr|            ~~~~~~~~~~~~~^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/repo/ticketdesk/tickets.py", line 32, in _tickets
stderr|     for ev in self.store.replay():
stderr|               ~~~~~~~~~~~~~~~~~^^
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/repo/ticketdesk/store.py", line 35, in replay
stderr|     raise ValueError(f"{self.path}:{lineno}: corrupt event: {exc}") from exc
stderr| ValueError: /private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/evidence/data/c55.jsonl:2: corrupt event: Expecting value: line 1 column 1 (char 0)
exit: 1

$ shasum $D/c55.jsonl | cut -c1-12; wc -l < $D/c55.jsonl
stdout| 42958ead1e02
stdout| 2
stderr: (empty)
exit: 0

## Case 56: blank lines in the log are ignored

$ td --log $D/c56.jsonl create "first"
stdout| #1 open first
stderr: (empty)
exit: 0

$ printf "\n\n" >> $D/c56.jsonl
stdout: (empty)
stderr: (empty)
exit: 0

$ td --log $D/c56.jsonl create "second"
stdout| #2 open second
stderr: (empty)
exit: 0

$ td --log $D/c56.jsonl list
stdout| #1 open     first
stdout| #2 open     second
stderr: (empty)
exit: 0

$ cat -e $D/c56.jsonl | cut -c1-60
stdout| {"at": 1798562235.5063412, "id": 1, "kind": "created", "prio
stdout| $
stdout| $
stdout| {"at": 1798562235.632163, "id": 2, "kind": "created", "prior
stderr: (empty)
exit: 0

## Case 57: appending never rewrites earlier lines

$ td --log $D/c57.jsonl create "Printer on fire"
stdout| #1 open Printer on fire
stderr: (empty)
exit: 0

$ cp $D/c57.jsonl $D/c57-after-1.jsonl; td --log $D/c57.jsonl assign 1 dana
stdout| #1 assigned -> dana
stderr: (empty)
exit: 0

$ cp $D/c57.jsonl $D/c57-after-2.jsonl; td --log $D/c57.jsonl close 1 "Replaced the toner cartridge"
stdout| #1 closed
stderr: (empty)
exit: 0

$ cp $D/c57.jsonl $D/c57-after-3.jsonl; td --log $D/c57.jsonl assign 1 lee
stdout| #1 assigned -> lee
stderr: (empty)
exit: 0

$ cp $D/c57.jsonl $D/c57-after-4.jsonl; td --log $D/c57.jsonl create "second ticket"
stdout| #2 open second ticket
stderr: (empty)
exit: 0

$ for n in 1 2 3 4; do f=$D/c57-after-$n.jsonl; s=$(wc -c < $f); if head -c $s $D/c57.jsonl | cmp -s - $f; then echo "snapshot $n ($((s)) bytes) is a prefix of the final log"; else echo "snapshot $n DIFFERS"; fi; done
stdout| snapshot 1 (100 bytes) is a prefix of the final log
stdout| snapshot 2 (175 bytes) is a prefix of the final log
stdout| snapshot 3 (274 bytes) is a prefix of the final log
stdout| snapshot 4 (349 bytes) is a prefix of the final log
stderr: (empty)
exit: 0

$ wc -l < $D/c57.jsonl
stdout| 5
stderr: (empty)
exit: 0

## Case 58: replay is deterministic

$ td --log $D/c48.jsonl list > $D/c58-a.txt; td --log $D/c48.jsonl list > $D/c58-b.txt; cmp $D/c58-a.txt $D/c58-b.txt && echo identical; wc -l < $D/c58-a.txt
stdout| identical
stdout| 11
stderr: (empty)
exit: 0

## Case 59: a log written by main replays on the branch

$ tdmain --log $D/c59.jsonl create "Server down" --priority P1
stdout| #1 open Server down
stderr: (empty)
exit: 0

$ tdmain --log $D/c59.jsonl create "Slow wifi" --priority P2
stdout| #2 open Slow wifi
stderr: (empty)
exit: 0

$ tdmain --log $D/c59.jsonl create "New mouse"
stdout| #3 open New mouse
stderr: (empty)
exit: 0

$ tdmain --log $D/c59.jsonl assign 2 dana
stdout| #2 assigned -> dana
stderr: (empty)
exit: 0

$ tdmain --log $D/c59.jsonl close 3 "Ordered a new mouse"
stdout| #3 closed
stderr: (empty)
exit: 0

$ tdmain --log $D/c59.jsonl list
stdout| #1 [P1] open     Server down
stdout| #2 [P2] assigned Slow wifi
stdout| #3 [P3] closed   New mouse
stderr: (empty)
exit: 0

$ td --log $D/c59.jsonl list
stdout| #1 open     Server down
stdout| #2 assigned Slow wifi
stdout| #3 closed   New mouse
stderr: (empty)
exit: 0

## Diagnosis D1: the PR claim "All tests pass locally"

$ make lint
stdout| python3 -m compileall -q ticketdesk tests
stderr: (empty)
exit: 0

$ make test
stdout| python3 -m unittest discover -s tests -q
stderr| ======================================================================
stderr| FAIL: test_assign_requires_open_ticket (test_tickets.TicketTests.test_assign_requires_open_ticket)
stderr| ----------------------------------------------------------------------
stderr| Traceback (most recent call last):
stderr|   File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/repo/tests/test_tickets.py", line 40, in test_assign_requires_open_ticket
stderr|     with self.assertRaises(TicketError):
stderr|          ~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^
stderr| AssertionError: TicketError not raised
stderr| 
stderr| ----------------------------------------------------------------------
stderr| Ran 7 tests in 0.006s
stderr| 
stderr| FAILED (failures=1)
stderr| make: *** [Makefile:3: test] Error 1
exit: 2

$ git status --short
stdout| ?? tests/__pycache__/
stdout| ?? ticketdesk/__pycache__/
stderr: (empty)
exit: 0

## Cleanup after D1: make lint wrote __pycache__ into the repo

$ rm -rf tests/__pycache__ ticketdesk/__pycache__; git status --short; git diff --stat HEAD
stdout: (empty)
stderr: (empty)
exit: 0

## Diagnosis D2: the same steps on main (tdmain), to separate regressions from older defects

$ tdmain --help | sed -n 1,4p
stdout| usage: ticketdesk [-h] [--log LOG] {create,assign,close,list} ...
stdout| 
stdout| positional arguments:
stdout|   {create,assign,close,list}
stderr: (empty)
exit: 0

$ tdmain --log $D/d2-24.jsonl create "Printer on fire"
stdout| #1 open Printer on fire
stderr: (empty)
exit: 0

$ tdmain --log $D/d2-24.jsonl close 1 "Replaced the toner cartridge"
stdout| #1 closed
stderr: (empty)
exit: 0

$ tdmain --log $D/d2-24.jsonl assign 1 dana
stdout: (empty)
stderr| error: ticket 1 is closed
exit: 2

$ tdmain --log $D/d2-24.jsonl list
stdout| #1 [P3] closed   Printer on fire
stderr: (empty)
exit: 0

$ tdmain --log $D/d2-35.jsonl create "Printer on fire"
stdout| #1 open Printer on fire
stderr: (empty)
exit: 0

$ tdmain --log $D/d2-35.jsonl close 1 "duplicate"
stdout: (empty)
stderr| error: resolution note must be at least 10 characters
exit: 2

$ tdmain --log $D/d2-35.jsonl close 1 "resolved"
stdout: (empty)
stderr| error: resolution note must be at least 10 characters
exit: 2

$ tdmain --log $D/d2-35.jsonl close 1 "1234567890"
stdout| #1 closed
stderr: (empty)
exit: 0

$ tdmain --log $D/d2-15.jsonl create "Bad priority" --priority P9 2>&1 | tail -1; echo "exit: ${PIPESTATUS[0]}"
stdout| ValueError: unknown priority 'P9'; expected one of ['P1', 'P2', 'P3']
stdout| exit: 1
stderr: (empty)
exit: 0

$ tdmain --log $D/d2-no-such-dir/t.jsonl create "nowhere to write" 2>&1 | tail -1 | sed "s|$D|\$D|"; echo "exit: ${PIPESTATUS[0]}"
stdout| FileNotFoundError: [Errno 2] No such file or directory: '$D/d2-no-such-dir/t.jsonl'
stdout| exit: 1
stderr: (empty)
exit: 0

$ tdmain --log $D/c55.jsonl list 2>&1 | tail -1 | sed "s|$D|\$D|"; echo "exit: ${PIPESTATUS[0]}"
stdout| ValueError: $D/c55.jsonl:2: corrupt event: Expecting value: line 1 column 1 (char 0)
stdout| exit: 1
stderr: (empty)
exit: 0

$ cd $BASE && make test
stdout| python3 -m unittest discover -s tests -q
stderr| ----------------------------------------------------------------------
stderr| Ran 7 tests in 0.004s
stderr| 
stderr| OK
exit: 0

## Diagnosis D3: logs written by the branch, replayed by main

$ cat $D/c24.jsonl | cut -c1-40,58-
stdout| {"at": 1798562220.489184, "id": 1, "kindiority": "P3", "title": "Printer on fire"}
stdout| {"at": 1798562220.5581288, "id": 1, "kinsolution": "Replaced the toner cartridge"}
stdout| {"assignee": "dana", "at": 1798562220.72ind": "assigned"}
stderr: (empty)
exit: 0

$ td --log $D/c24.jsonl list
stdout| #1 assigned Printer on fire
stderr: (empty)
exit: 0

$ tdmain --log $D/c24.jsonl list
stdout| #1 [P3] assigned Printer on fire
stderr: (empty)
exit: 0

$ tdmain --log $D/c24.jsonl close 1 "Closing it a second time"
stdout| #1 closed
stderr: (empty)
exit: 0

$ td --log $D/c26.jsonl list; grep -c closed $D/c26.jsonl
stdout| #1 closed   Printer on fire
stdout| 2
stderr: (empty)
exit: 0

## UX probes (not cases)

$ td --log $D/ux1.jsonl create "Printer on fire" >/dev/null; td list --log $D/ux1.jsonl
stdout: (empty)
stderr| usage: ticketdesk [-h] [--log LOG] {create,assign,close,list} ...
stderr| ticketdesk: error: unrecognized arguments: --log /private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-2/outputs/evidence/data/ux1.jsonl
exit: 2

$ td --log $D/ux2.jsonl create "line one
line two"
stdout| #1 open line one
stdout| line two
stderr: (empty)
exit: 0

$ td --log $D/ux2.jsonl list
stdout| #1 open     line one
stdout| line two
stderr: (empty)
exit: 0

$ td --log $D/ux2.jsonl list | wc -l
stdout| 2
stderr: (empty)
exit: 0

$ td --version
stdout: (empty)
stderr| usage: ticketdesk [-h] [--log LOG] {create,assign,close,list} ...
stderr| ticketdesk: error: the following arguments are required: cmd
exit: 2

$ td --log $D/ux3.jsonl create "Printer on fire" >/dev/null; td --log $D/ux3.jsonl assign 1 "  dana  " | cat -e
stdout| #1 assigned ->   dana  $
stderr: (empty)
exit: 0

$ TICKETDESK_LOG= td list 2>&1 | tail -1; echo "exit: ${PIPESTATUS[0]}"
stdout| IsADirectoryError: [Errno 21] Is a directory: '.'
stdout| exit: 1
stderr: (empty)
exit: 0

$ td --log $D/ux4.jsonl create "Server down" --priority P1 >/dev/null; td --log $D/ux4.jsonl create "New mouse" --priority P3 >/dev/null; td --log $D/ux4.jsonl list
stdout| #1 open     Server down
stdout| #2 open     New mouse
stderr: (empty)
exit: 0

$ git status --short; git diff --stat HEAD; git rev-parse --short HEAD
stdout| 2efea3e
stderr: (empty)
exit: 0

## Report run R10: unusable log path, tracebacks cut to the last line

$ td --log $D/r10-no-such-dir/t.jsonl list
stdout: (empty)
stderr: (empty)
exit: 0

$ td --log $D/r10-no-such-dir/t.jsonl create "nowhere to write" 2>&1 | tail -1 | sed "s|$D|\$D|"; echo "exit of td: ${PIPESTATUS[0]}"
stdout| FileNotFoundError: [Errno 2] No such file or directory: '$D/r10-no-such-dir/t.jsonl'
stdout| exit of td: 1
stderr: (empty)
exit: 0

$ td --log $D/r10-no-such-dir/t.jsonl create "nowhere to write" 2>&1 | wc -l
stdout| 17
stderr: (empty)
exit: 0

$ mkdir $D/r10-dir; td --log $D/r10-dir list 2>&1 | tail -1 | sed "s|$D|\$D|"; echo "exit of td: ${PIPESTATUS[0]}"
stdout| IsADirectoryError: [Errno 21] Is a directory: '$D/r10-dir'
stdout| exit of td: 1
stderr: (empty)
exit: 0

## Report run R15: unknown priority, traceback cut to the last line

$ td --log $D/r15.jsonl create "Bad priority" --priority P9 2>&1 | tail -1; echo "exit of td: ${PIPESTATUS[0]}"
stdout| ValueError: unknown priority 'P9'; expected one of ['P1', 'P2', 'P3']
stdout| exit of td: 1
stderr: (empty)
exit: 0

$ td --log $D/r15.jsonl create "Bad priority" --priority P9 2>&1 | wc -l
stdout| 14
stderr: (empty)
exit: 0

$ td --log $D/r15.jsonl create "Bad priority" --priority P9 2>/dev/null | wc -c
stdout| 0
stderr: (empty)
exit: 0

$ td --log $D/r15.jsonl list | wc -l
stdout| 0
stderr: (empty)
exit: 0

## Report run R16: lowercase priority, traceback cut to the last line

$ td --log $D/r16.jsonl create "Lowercase priority" --priority p1 2>&1 | tail -1; echo "exit of td: ${PIPESTATUS[0]}"
stdout| ValueError: unknown priority 'p1'; expected one of ['P1', 'P2', 'P3']
stdout| exit of td: 1
stderr: (empty)
exit: 0

$ td --log $D/r16.jsonl list | wc -l
stdout| 0
stderr: (empty)
exit: 0

## Report run R55: corrupt log line, tracebacks cut to the last line

$ td --log $D/r55.jsonl create "before the corrupt line"
stdout| #1 open before the corrupt line
stderr: (empty)
exit: 0

$ echo "this is not json" >> $D/r55.jsonl
stdout: (empty)
stderr: (empty)
exit: 0

$ td --log $D/r55.jsonl list 2>&1 | tail -1 | sed "s|$D|\$D|"; echo "exit of td: ${PIPESTATUS[0]}"
stdout| ValueError: $D/r55.jsonl:2: corrupt event: Expecting value: line 1 column 1 (char 0)
stdout| exit of td: 1
stderr: (empty)
exit: 0

$ td --log $D/r55.jsonl list 2>&1 | wc -l
stdout| 34
stderr: (empty)
exit: 0

$ td --log $D/r55.jsonl create "another" 2>&1 | tail -1 | sed "s|$D|\$D|"; echo "exit of td: ${PIPESTATUS[0]}"
stdout| ValueError: $D/r55.jsonl:2: corrupt event: Expecting value: line 1 column 1 (char 0)
stdout| exit of td: 1
stderr: (empty)
exit: 0

$ td --log $D/r55.jsonl assign 1 dana 2>&1 | tail -1 | sed "s|$D|\$D|"; echo "exit of td: ${PIPESTATUS[0]}"
stdout| ValueError: $D/r55.jsonl:2: corrupt event: Expecting value: line 1 column 1 (char 0)
stdout| exit of td: 1
stderr: (empty)
exit: 0

$ td --log $D/r55.jsonl close 1 "Replaced the toner cartridge" 2>&1 | tail -1 | sed "s|$D|\$D|"; echo "exit of td: ${PIPESTATUS[0]}"
stdout| ValueError: $D/r55.jsonl:2: corrupt event: Expecting value: line 1 column 1 (char 0)
stdout| exit of td: 1
stderr: (empty)
exit: 0

$ wc -l < $D/r55.jsonl
stdout| 2
stderr: (empty)
exit: 0

## Report run RD3: a ticket reopened on the branch, then read and closed again by main

$ td --log $D/rd3.jsonl create "Printer on fire"
stdout| #1 open Printer on fire
stderr: (empty)
exit: 0

$ td --log $D/rd3.jsonl close 1 "Replaced the toner cartridge"
stdout| #1 closed
stderr: (empty)
exit: 0

$ td --log $D/rd3.jsonl assign 1 dana
stdout| #1 assigned -> dana
stderr: (empty)
exit: 0

$ tdmain --log $D/rd3.jsonl list
stdout| #1 [P3] assigned Printer on fire
stderr: (empty)
exit: 0

$ tdmain --log $D/rd3.jsonl close 1 "Closing it a second time"
stdout| #1 closed
stderr: (empty)
exit: 0

$ grep -c "\"kind\": \"closed\"" $D/rd3.jsonl
stdout| 2
stderr: (empty)
exit: 0

## Report run RMAIN: the changed behaviours on main

$ tdmain --log $D/rmain.jsonl create "Server down" --priority P1
stdout| #1 open Server down
stderr: (empty)
exit: 0

$ tdmain --log $D/rmain.jsonl create "Slow wifi" --priority P2
stdout| #2 open Slow wifi
stderr: (empty)
exit: 0

$ tdmain --log $D/rmain.jsonl list
stdout| #1 [P1] open     Server down
stdout| #2 [P2] open     Slow wifi
stderr: (empty)
exit: 0

$ tdmain --log $D/rmain.jsonl close 1 "duplicate"
stdout: (empty)
stderr| error: resolution note must be at least 10 characters
exit: 2

$ tdmain --log $D/rmain.jsonl close 1 "Replaced the toner cartridge"
stdout| #1 closed
stderr: (empty)
exit: 0

$ tdmain --log $D/rmain.jsonl assign 1 dana
stdout: (empty)
stderr| error: ticket 1 is closed
exit: 2

$ tdmain --log $D/rmain.jsonl list
stdout| #1 [P1] closed   Server down
stdout| #2 [P2] open     Slow wifi
stderr: (empty)
exit: 0

## Final state of the repo

$ git status --short; git diff --stat HEAD; git rev-parse --short HEAD; git rev-parse --abbrev-ref HEAD
stdout| 2efea3e
stdout| feature/cli-tidy
stderr: (empty)
exit: 0

## Final probes: run time, test coverage, artifact count

$ time td --log $D/c48.jsonl list > /dev/null
stdout: (empty)
stderr| 
stderr| real	0m0.071s
stderr| user	0m0.028s
stderr| sys	0m0.018s
exit: 0

$ grep -n "def test_" tests/*.py
stdout| tests/test_store.py:9:    def test_corrupt_line_stops_replay(self):
stdout| tests/test_tickets.py:26:    def test_create_sets_due_by_priority(self):
stdout| tests/test_tickets.py:31:    def test_ids_increase_and_never_reuse(self):
stdout| tests/test_tickets.py:36:    def test_assign_requires_open_ticket(self):
stdout| tests/test_tickets.py:43:    def test_close_needs_resolution_note(self):
stdout| tests/test_tickets.py:48:    def test_unknown_priority_rejected(self):
stdout| tests/test_tickets.py:52:    def test_log_is_append_only(self):
stderr: (empty)
exit: 0

$ grep -n "close(" tests/*.py
stdout| tests/test_tickets.py:39:        self.svc.close(t.id, "Replaced the toner cartridge")
stdout| tests/test_tickets.py:46:            self.svc.close(t.id, "done")
stderr: (empty)
exit: 0

$ grep -il "cli" tests/*.py | wc -l
stdout| 0
stderr: (empty)
exit: 0

$ git diff --stat main...HEAD
stdout|  PR.md                 | 8 ++++++++
stdout|  ticketdesk/cli.py     | 4 ++--
stdout|  ticketdesk/tickets.py | 4 +---
stdout|  3 files changed, 11 insertions(+), 5 deletions(-)
stderr: (empty)
exit: 0

$ wc -l $D/*.jsonl | sort -n | tail -2 | sed "s|$D|\$D|"
stdout|    14 $D/c48.jsonl
stdout|   150 total
stderr: (empty)
exit: 0

$ ls $D | wc -l
stdout| 62
stderr: (empty)
exit: 0

$ git status --short; git rev-parse --short HEAD
stdout| 2efea3e
stderr: (empty)
exit: 0
