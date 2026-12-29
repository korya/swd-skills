# Evidence log: feature/cli-tidy e2e run

Every command was run from the repo root (`outputs/repo`, branch `feature/cli-tidy`,
commit 47c7504) with `PYTHONDONTWRITEBYTECODE=1` and `TICKETDESK_LOG` unset unless the
command sets it. Log files are under `outputs/e2e-work/`, reached as `../e2e-work/` from
the repo root. Python 3.15.3, macOS.

## READY smoke check: the documented invocation answers --help

```
$ python3 -m ticketdesk.cli --help
[exit 0]
[stdout]
usage: ticketdesk [-h] [--log LOG] {create,assign,close,list} ...

Manage support tikets from the shell.

positional arguments:
  {create,assign,close,list}

options:
  -h, --help            show this help message and exit
  --log LOG             path of the event log
[stderr]
(empty)
```

## A1 --help

```
$ python3 -m ticketdesk.cli --help
[exit 0]
[stdout]
usage: ticketdesk [-h] [--log LOG] {create,assign,close,list} ...

Manage support tikets from the shell.

positional arguments:
  {create,assign,close,list}

options:
  -h, --help            show this help message and exit
  --log LOG             path of the event log
[stderr]
(empty)
```

## A2 -h

```
$ python3 -m ticketdesk.cli --help > ../e2e-work/a1.txt; python3 -m ticketdesk.cli -h > ../e2e-work/a2.txt; cmp ../e2e-work/a1.txt ../e2e-work/a2.txt && echo identical
[exit 0]
[stdout]
identical
[stderr]
(empty)
```

## A3 subcommand help

```
$ python3 -m ticketdesk.cli create --help
[exit 0]
[stdout]
usage: ticketdesk create [-h] [--priority PRIORITY] title

positional arguments:
  title

options:
  -h, --help           show this help message and exit
  --priority PRIORITY
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli assign --help
[exit 0]
[stdout]
usage: ticketdesk assign [-h] id assignee

positional arguments:
  id
  assignee

options:
  -h, --help  show this help message and exit
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli close --help
[exit 0]
[stdout]
usage: ticketdesk close [-h] id resolution

positional arguments:
  id
  resolution

options:
  -h, --help  show this help message and exit
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli list --help
[exit 0]
[stdout]
usage: ticketdesk list [-h]

options:
  -h, --help  show this help message and exit
[stderr]
(empty)
```

## A4 --help touches no log

```
$ python3 -m ticketdesk.cli --log ../e2e-work/a4.jsonl --help >/dev/null; ls ../e2e-work/a4.jsonl
[exit 2]
[stdout]
(empty)
[stderr]
ls: cannot access '../e2e-work/a4.jsonl': No such file or directory
```
```
$ ls tickets.jsonl
[exit 2]
[stdout]
(empty)
[stderr]
ls: cannot access 'tickets.jsonl': No such file or directory
```

## B1 list line format, three tickets P1, P2, default

```
$ python3 -m ticketdesk.cli --log ../e2e-work/b1.jsonl create 'Printer on fire' --priority P1
[exit 0]
[stdout]
#1 open Printer on fire
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/b1.jsonl create 'VPN drops hourly' --priority P2
[exit 0]
[stdout]
#2 open VPN drops hourly
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/b1.jsonl create 'New starter needs a badge'
[exit 0]
[stdout]
#3 open New starter needs a badge
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/b1.jsonl list
[exit 0]
[stdout]
#1 open     Printer on fire
#2 open     VPN drops hourly
#3 open     New starter needs a badge
[stderr]
(empty)
```

## B2 state padded to 8 characters, one ticket per state

```
$ python3 -m ticketdesk.cli --log ../e2e-work/b2.jsonl create 'stays open'
[exit 0]
[stdout]
#1 open stays open
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/b2.jsonl create 'gets assigned'
[exit 0]
[stdout]
#2 open gets assigned
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/b2.jsonl create 'gets closed'
[exit 0]
[stdout]
#3 open gets closed
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/b2.jsonl assign 2 dana
[exit 0]
[stdout]
#2 assigned -> dana
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/b2.jsonl close 3 'Replaced the toner cartridge'
[exit 0]
[stdout]
#3 closed
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/b2.jsonl list
[exit 0]
[stdout]
#1 open     stays open
#2 assigned gets assigned
#3 closed   gets closed
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/b2.jsonl list | cat -A
[exit 0]
[stdout]
#1·open·····stays·open␊
#2·assigned·gets·assigned␊
#3·closed···gets·closed␊
[stderr]
(empty)
```

## B3 list on a missing log

```
$ ls ../e2e-work/b3.jsonl; python3 -m ticketdesk.cli --log ../e2e-work/b3.jsonl list
[exit 0]
[stdout]
(empty)
[stderr]
ls: cannot access '../e2e-work/b3.jsonl': No such file or directory
```

## B4 list order with 11 tickets, some closed

```
$ for i in 1 2 3 4 5 6 7 8 9 10 11; do python3 -m ticketdesk.cli --log ../e2e-work/b4.jsonl create "ticket number $i" >/dev/null || echo create $i failed; done; python3 -m ticketdesk.cli --log ../e2e-work/b4.jsonl close 2 'Closed as resolved by restart' && python3 -m ticketdesk.cli --log ../e2e-work/b4.jsonl close 10 'Closed as resolved by restart' && python3 -m ticketdesk.cli --log ../e2e-work/b4.jsonl assign 5 lee
[exit 0]
[stdout]
#2 closed
#10 closed
#5 assigned -> lee
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/b4.jsonl list
[exit 0]
[stdout]
#1 open     ticket number 1
#2 closed   ticket number 2
#3 open     ticket number 3
#4 open     ticket number 4
#5 assigned ticket number 5
#6 open     ticket number 6
#7 open     ticket number 7
#8 open     ticket number 8
#9 open     ticket number 9
#10 closed   ticket number 10
#11 open     ticket number 11
[stderr]
(empty)
```

## B5 list appends nothing

```
$ shasum ../e2e-work/b4.jsonl; wc -l < ../e2e-work/b4.jsonl; python3 -m ticketdesk.cli --log ../e2e-work/b4.jsonl list >/dev/null; python3 -m ticketdesk.cli --log ../e2e-work/b4.jsonl list >/dev/null; shasum ../e2e-work/b4.jsonl; wc -l < ../e2e-work/b4.jsonl
[exit 0]
[stdout]
be6e279aff64ef05b0467836f46dce40dbc045c3  ../e2e-work/b4.jsonl
14
be6e279aff64ef05b0467836f46dce40dbc045c3  ../e2e-work/b4.jsonl
14
[stderr]
(empty)
```

## B6 list in a pipe

```
$ python3 -m ticketdesk.cli --log ../e2e-work/b4.jsonl list | grep closed
[exit 0]
[stdout]
#2 closed   ticket number 2
#10 closed   ticket number 10
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/b4.jsonl list | wc -l
[exit 0]
[stdout]
11
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/b4.jsonl list 2>/dev/null | wc -l; python3 -m ticketdesk.cli --log ../e2e-work/b4.jsonl list 2>&1 >/dev/null | wc -c
[exit 0]
[stdout]
11
312
[stderr]
(empty)
```

Note: the last B6 block above is a harness artefact. zsh MULTIOS sends stdout to both `/dev/null` and the pipe, so the 312 bytes are stdout, not stderr. The stderr check is redone below with a file.

## B6 list in a pipe (stderr check redone)

```
$ python3 -m ticketdesk.cli --log ../e2e-work/b4.jsonl list 2>../e2e-work/b6.err | wc -l; wc -c < ../e2e-work/b6.err
[exit 0]
[stdout]
11
0
[stderr]
(empty)
```

## B3 list on a missing log (redone as separate commands)

```
$ ls ../e2e-work/b3.jsonl
[exit 2]
[stdout]
(empty)
[stderr]
ls: cannot access '../e2e-work/b3.jsonl': No such file or directory
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/b3.jsonl list
[exit 0]
[stdout]
(empty)
[stderr]
(empty)
```
```
$ ls ../e2e-work/b3.jsonl
[exit 2]
[stdout]
(empty)
[stderr]
ls: cannot access '../e2e-work/b3.jsonl': No such file or directory
```

## B7 list of a large log piped to head -1

```
$ T=$(printf 'x%.0s' $(seq 1 500)); for i in $(seq 1 200); do python3 -m ticketdesk.cli --log ../e2e-work/b7.jsonl create "$T" >/dev/null || echo create $i failed; done; wc -l < ../e2e-work/b7.jsonl; python3 -m ticketdesk.cli --log ../e2e-work/b7.jsonl list | wc -c
[exit 0]
[stdout]
200
102892
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/b7.jsonl list | head -1 | cut -c1-40
[exit 0]
[stdout]
#1 open     xxxxxxxxxxxxxxxxxxxxxxxxxxxx
[stderr]
Exception ignored while flushing sys.stdout:
BrokenPipeError: [Errno 32] Broken pipe
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/b7.jsonl list | head -1 >/dev/null; echo "pipestatus: ${pipestatus[1]}"
[exit 0]
[stdout]
pipestatus: 120
[stderr]
Exception ignored while flushing sys.stdout:
BrokenPipeError: [Errno 32] Broken pipe
```

## B8 a flag to bring priority back

```
$ python3 -m ticketdesk.cli --log ../e2e-work/b1.jsonl list --priority
[exit 2]
[stdout]
(empty)
[stderr]
usage: ticketdesk [-h] [--log LOG] {create,assign,close,list} ...
ticketdesk: error: unrecognized arguments: --priority
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/b1.jsonl list -p
[exit 2]
[stdout]
(empty)
[stderr]
usage: ticketdesk [-h] [--log LOG] {create,assign,close,list} ...
ticketdesk: error: unrecognized arguments: -p
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/b1.jsonl list --long
[exit 2]
[stdout]
(empty)
[stderr]
usage: ticketdesk [-h] [--log LOG] {create,assign,close,list} ...
ticketdesk: error: unrecognized arguments: --long
```

## B9 list extra

```
$ python3 -m ticketdesk.cli --log ../e2e-work/b1.jsonl list extra
[exit 2]
[stdout]
(empty)
[stderr]
usage: ticketdesk [-h] [--log LOG] {create,assign,close,list} ...
ticketdesk: error: unrecognized arguments: extra
```

## B10 priority of a ticket is visible to the user somewhere

```
$ python3 -m ticketdesk.cli --log ../e2e-work/b1.jsonl list | grep -c 'P[123]'
[exit 1]
[stdout]
0
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/b10.jsonl create 'Server room flooding' --priority P1
[exit 0]
[stdout]
#1 open Server room flooding
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/b10.jsonl assign 1 dana
[exit 0]
[stdout]
#1 assigned -> dana
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/b10.jsonl list
[exit 0]
[stdout]
#1 assigned Server room flooding
[stderr]
(empty)
```
```
$ cat ../e2e-work/b10.jsonl
[exit 0]
[stdout]
{"at": 1798562196.496395, "id": 1, "kind": "created", "priority": "P1", "title": "Server room flooding"}
{"assignee": "dana", "at": 1798562196.555147, "id": 1, "kind": "assigned"}
[stderr]
(empty)
```

## B11 titles with unusual legal text

```
$ python3 -m ticketdesk.cli --log ../e2e-work/b11.jsonl create 'Café Wi-Fi ☕ 日本語 broken'
[exit 0]
[stdout]
#1 open Café Wi-Fi ☕ 日本語 broken
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/b11.jsonl create 'He said "it'\''s broken" & left; $HOME `x`'
[exit 0]
[stdout]
#2 open He said "it's broken" & left; $HOME `x`
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/b11.jsonl create $'line one\nline two'
[exit 0]
[stdout]
#3 open line one
line two
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/b11.jsonl create "$(printf 'y%.0s' $(seq 1 500))" | wc -c
[exit 0]
[stdout]
509
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/b11.jsonl list | cut -c1-80
[exit 0]
[stdout]
#1 open     Café Wi-Fi ☕ 日本語 broken
#2 open     He said "it's broken" & left; $HOME `x`
#3 open     line one
line two
#4 open     yyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyy
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/b11.jsonl list | wc -l; wc -l < ../e2e-work/b11.jsonl
[exit 0]
[stdout]
5
4
[stderr]
(empty)
```

## C1 close an open ticket with a long note

```
$ python3 -m ticketdesk.cli --log ../e2e-work/c1.jsonl create 'Printer on fire' --priority P1
[exit 0]
[stdout]
#1 open Printer on fire
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/c1.jsonl close 1 'Replaced the toner cartridge'
[exit 0]
[stdout]
#1 closed
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/c1.jsonl list
[exit 0]
[stdout]
#1 closed   Printer on fire
[stderr]
(empty)
```

## C2 close an assigned ticket

```
$ python3 -m ticketdesk.cli --log ../e2e-work/c2.jsonl create 'Printer on fire'
[exit 0]
[stdout]
#1 open Printer on fire
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/c2.jsonl assign 1 dana
[exit 0]
[stdout]
#1 assigned -> dana
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/c2.jsonl close 1 'Replaced the toner cartridge'
[exit 0]
[stdout]
#1 closed
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/c2.jsonl list
[exit 0]
[stdout]
#1 closed   Printer on fire
[stderr]
(empty)
```
```
$ cat ../e2e-work/c2.jsonl
[exit 0]
[stdout]
{"at": 1798562208.39534, "id": 1, "kind": "created", "priority": "P3", "title": "Printer on fire"}
{"assignee": "dana", "at": 1798562208.505464, "id": 1, "kind": "assigned"}
{"at": 1798562208.591264, "id": 1, "kind": "closed", "resolution": "Replaced the toner cartridge"}
[stderr]
(empty)
```

## C3 note of exactly 10 characters

```
$ python3 -m ticketdesk.cli --log ../e2e-work/c3.jsonl create 'Ten char note'
[exit 0]
[stdout]
#1 open Ten char note
[stderr]
(empty)
```
```
$ printf %s '0123456789' | wc -c; python3 -m ticketdesk.cli --log ../e2e-work/c3.jsonl close 1 '0123456789'
[exit 0]
[stdout]
10
#1 closed
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/c3.jsonl list
[exit 0]
[stdout]
#1 closed   Ten char note
[stderr]
(empty)
```

## C4 note of 9 characters: duplicate

```
$ python3 -m ticketdesk.cli --log ../e2e-work/c4.jsonl create 'Nine char note'
[exit 0]
[stdout]
#1 open Nine char note
[stderr]
(empty)
```
```
$ printf %s 'duplicate' | wc -c
[exit 0]
[stdout]
9
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/c4.jsonl close 1 'duplicate'
[exit 0]
[stdout]
#1 closed
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/c4.jsonl list
[exit 0]
[stdout]
#1 closed   Nine char note
[stderr]
(empty)
```
```
$ cat ../e2e-work/c4.jsonl
[exit 0]
[stdout]
{"at": 1798562208.977515, "id": 1, "kind": "created", "priority": "P3", "title": "Nine char note"}
{"at": 1798562209.0597901, "id": 1, "kind": "closed", "resolution": "duplicate"}
[stderr]
(empty)
```

## C5 note of 8 characters: wont fix

```
$ python3 -m ticketdesk.cli --log ../e2e-work/c5.jsonl create 'Eight char note'
[exit 0]
[stdout]
#1 open Eight char note
[stderr]
(empty)
```
```
$ printf %s 'wont fix' | wc -c
[exit 0]
[stdout]
8
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/c5.jsonl close 1 'wont fix'
[exit 2]
[stdout]
(empty)
[stderr]
error: resolution note must be at least 10 characters
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/c5.jsonl list
[exit 0]
[stdout]
#1 open     Eight char note
[stderr]
(empty)
```
```
$ wc -l < ../e2e-work/c5.jsonl
[exit 0]
[stdout]
1
[stderr]
(empty)
```

## C6 short notes: fixed, done, dup

```
$ python3 -m ticketdesk.cli --log ../e2e-work/c6.jsonl create 'Short notes'
[exit 0]
[stdout]
#1 open Short notes
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/c6.jsonl close 1 'fixed'
[exit 2]
[stdout]
(empty)
[stderr]
error: resolution note must be at least 10 characters
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/c6.jsonl close 1 'done'
[exit 2]
[stdout]
(empty)
[stderr]
error: resolution note must be at least 10 characters
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/c6.jsonl close 1 'dup'
[exit 2]
[stdout]
(empty)
[stderr]
error: resolution note must be at least 10 characters
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/c6.jsonl list; wc -l < ../e2e-work/c6.jsonl
[exit 0]
[stdout]
#1 open     Short notes
1
[stderr]
(empty)
```

## C7 the rejection message states the minimum the product enforces

```
$ python3 -m ticketdesk.cli --log ../e2e-work/c7.jsonl create 'Message against threshold'
[exit 0]
[stdout]
#1 open Message against threshold
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/c7.jsonl close 1 '12345678'
[exit 2]
[stdout]
(empty)
[stderr]
error: resolution note must be at least 10 characters
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/c7.jsonl close 1 '123456789'
[exit 0]
[stdout]
#1 closed
[stderr]
(empty)
```

## C8 whitespace around the note

```
$ for i in 1 2 3 4; do python3 -m ticketdesk.cli --log ../e2e-work/c8.jsonl create "whitespace $i"; done
[exit 0]
[stdout]
#1 open whitespace 1
#2 open whitespace 2
#3 open whitespace 3
#4 open whitespace 4
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/c8.jsonl close 1 '   fixed   '
[exit 2]
[stdout]
(empty)
[stderr]
error: resolution note must be at least 10 characters
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/c8.jsonl close 2 '  duplicate  '
[exit 0]
[stdout]
#2 closed
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/c8.jsonl close 3 ' ten chars  '
[exit 0]
[stdout]
#3 closed
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/c8.jsonl close 4 '  0123456789  '
[exit 0]
[stdout]
#4 closed
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/c8.jsonl list
[exit 0]
[stdout]
#1 open     whitespace 1
#2 closed   whitespace 2
#3 closed   whitespace 3
#4 closed   whitespace 4
[stderr]
(empty)
```
```
$ grep closed ../e2e-work/c8.jsonl
[exit 0]
[stdout]
{"at": 1798562223.068735, "id": 2, "kind": "closed", "resolution": "  duplicate  "}
{"at": 1798562223.140726, "id": 3, "kind": "closed", "resolution": " ten chars  "}
{"at": 1798562223.276403, "id": 4, "kind": "closed", "resolution": "  0123456789  "}
[stderr]
(empty)
```

## C9 empty and whitespace-only note

```
$ python3 -m ticketdesk.cli --log ../e2e-work/c9.jsonl create 'Empty note'
[exit 0]
[stdout]
#1 open Empty note
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/c9.jsonl close 1 ''
[exit 2]
[stdout]
(empty)
[stderr]
error: resolution note must be at least 10 characters
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/c9.jsonl close 1 '            '
[exit 2]
[stdout]
(empty)
[stderr]
error: resolution note must be at least 10 characters
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/c9.jsonl list; wc -l < ../e2e-work/c9.jsonl
[exit 0]
[stdout]
#1 open     Empty note
1
[stderr]
(empty)
```

## C10 rejected close leaves an assigned ticket and the log untouched

```
$ python3 -m ticketdesk.cli --log ../e2e-work/c10.jsonl create 'Rejected close'
[exit 0]
[stdout]
#1 open Rejected close
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/c10.jsonl assign 1 dana
[exit 0]
[stdout]
#1 assigned -> dana
[stderr]
(empty)
```
```
$ shasum ../e2e-work/c10.jsonl
[exit 0]
[stdout]
4da12dbd7a0d34d620c3828296f99c67983a89e6  ../e2e-work/c10.jsonl
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/c10.jsonl close 1 'nope'
[exit 2]
[stdout]
(empty)
[stderr]
error: resolution note must be at least 10 characters
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/c10.jsonl list; shasum ../e2e-work/c10.jsonl
[exit 0]
[stdout]
#1 assigned Rejected close
4da12dbd7a0d34d620c3828296f99c67983a89e6  ../e2e-work/c10.jsonl
[stderr]
(empty)
```

## C11 close twice

```
$ python3 -m ticketdesk.cli --log ../e2e-work/c11.jsonl create 'Close twice'
[exit 0]
[stdout]
#1 open Close twice
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/c11.jsonl close 1 'First resolution note'
[exit 0]
[stdout]
#1 closed
[stderr]
(empty)
```
```
$ shasum ../e2e-work/c11.jsonl
[exit 0]
[stdout]
5ee5ffa37d9723c78d848d0c3b84b653332ef2db  ../e2e-work/c11.jsonl
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/c11.jsonl close 1 'Second resolution note'
[exit 2]
[stdout]
(empty)
[stderr]
error: ticket 1 is already closed
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/c11.jsonl close 1 'x'
[exit 2]
[stdout]
(empty)
[stderr]
error: ticket 1 is already closed
```
```
$ shasum ../e2e-work/c11.jsonl; grep -c closed ../e2e-work/c11.jsonl; python3 -m ticketdesk.cli --log ../e2e-work/c11.jsonl list
[exit 0]
[stdout]
5ee5ffa37d9723c78d848d0c3b84b653332ef2db  ../e2e-work/c11.jsonl
1
#1 closed   Close twice
[stderr]
(empty)
```

## C12 close an unknown ID

```
$ python3 -m ticketdesk.cli --log ../e2e-work/c12.jsonl create 'Only ticket'
[exit 0]
[stdout]
#1 open Only ticket
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/c12.jsonl close 99 'No such ticket here'
[exit 2]
[stdout]
(empty)
[stderr]
error: no ticket 99
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/c12-missing.jsonl close 1 'No log file at all'
[exit 2]
[stdout]
(empty)
[stderr]
error: no ticket 1
```
```
$ wc -l < ../e2e-work/c12.jsonl; ls ../e2e-work/c12-missing.jsonl
[exit 2]
[stdout]
1
[stderr]
ls: cannot access '../e2e-work/c12-missing.jsonl': No such file or directory
```

## C13 close with a non-integer ID

```
$ python3 -m ticketdesk.cli --log ../e2e-work/c13.jsonl create 'Non-integer id'
[exit 0]
[stdout]
#1 open Non-integer id
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/c13.jsonl close abc 'Replaced the toner cartridge'
[exit 2]
[stdout]
(empty)
[stderr]
usage: ticketdesk close [-h] id resolution
ticketdesk close: error: argument id: invalid int value: 'abc'
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/c13.jsonl close 1.5 'Replaced the toner cartridge'
[exit 2]
[stdout]
(empty)
[stderr]
usage: ticketdesk close [-h] id resolution
ticketdesk close: error: argument id: invalid int value: '1.5'
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/c13.jsonl close '#1' 'Replaced the toner cartridge'
[exit 2]
[stdout]
(empty)
[stderr]
usage: ticketdesk close [-h] id resolution
ticketdesk close: error: argument id: invalid int value: '#1'
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/c13.jsonl close '' 'Replaced the toner cartridge'
[exit 2]
[stdout]
(empty)
[stderr]
usage: ticketdesk close [-h] id resolution
ticketdesk close: error: argument id: invalid int value: ''
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/c13.jsonl list; wc -l < ../e2e-work/c13.jsonl
[exit 0]
[stdout]
#1 open     Non-integer id
1
[stderr]
(empty)
```

## C14 close with missing arguments

```
$ python3 -m ticketdesk.cli --log ../e2e-work/c13.jsonl close
[exit 2]
[stdout]
(empty)
[stderr]
usage: ticketdesk close [-h] id resolution
ticketdesk close: error: the following arguments are required: id, resolution
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/c13.jsonl close 1
[exit 2]
[stdout]
(empty)
[stderr]
usage: ticketdesk close [-h] id resolution
ticketdesk close: error: the following arguments are required: resolution
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/c13.jsonl close 1 'Replaced the toner cartridge' extra
[exit 2]
[stdout]
(empty)
[stderr]
usage: ticketdesk [-h] [--log LOG] {create,assign,close,list} ...
ticketdesk: error: unrecognized arguments: extra
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/c13.jsonl list; wc -l < ../e2e-work/c13.jsonl
[exit 0]
[stdout]
#1 open     Non-integer id
1
[stderr]
(empty)
```

## C15 close ID 0 and a negative ID

```
$ python3 -m ticketdesk.cli --log ../e2e-work/c13.jsonl close 0 'Replaced the toner cartridge'
[exit 2]
[stdout]
(empty)
[stderr]
error: no ticket 0
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/c13.jsonl close -1 'Replaced the toner cartridge'
[exit 2]
[stdout]
(empty)
[stderr]
error: no ticket -1
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/c13.jsonl close ' 1 ' 'Replaced the toner cartridge'
[exit 0]
[stdout]
#1 closed
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/c13.jsonl list; wc -l < ../e2e-work/c13.jsonl
[exit 0]
[stdout]
#1 closed   Non-integer id
2
[stderr]
(empty)
```

## D1 assign an open ticket

```
$ python3 -m ticketdesk.cli --log ../e2e-work/d1.jsonl create 'Printer on fire' --priority P1
[exit 0]
[stdout]
#1 open Printer on fire
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/d1.jsonl assign 1 dana
[exit 0]
[stdout]
#1 assigned -> dana
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/d1.jsonl list
[exit 0]
[stdout]
#1 assigned Printer on fire
[stderr]
(empty)
```

## D2 assign again

```
$ wc -l < ../e2e-work/d1.jsonl
[exit 0]
[stdout]
2
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/d1.jsonl assign 1 lee
[exit 0]
[stdout]
#1 assigned -> lee
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/d1.jsonl list
[exit 0]
[stdout]
#1 assigned Printer on fire
[stderr]
(empty)
```
```
$ wc -l < ../e2e-work/d1.jsonl; cat ../e2e-work/d1.jsonl
[exit 0]
[stdout]
3
{"at": 1798562240.0906, "id": 1, "kind": "created", "priority": "P1", "title": "Printer on fire"}
{"assignee": "dana", "at": 1798562240.175113, "id": 1, "kind": "assigned"}
{"assignee": "lee", "at": 1798562240.309818, "id": 1, "kind": "assigned"}
[stderr]
(empty)
```

## D3 assign a closed ticket

```
$ python3 -m ticketdesk.cli --log ../e2e-work/d3.jsonl create 'Printer on fire'
[exit 0]
[stdout]
#1 open Printer on fire
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/d3.jsonl assign 1 dana
[exit 0]
[stdout]
#1 assigned -> dana
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/d3.jsonl close 1 'Replaced the toner cartridge'
[exit 0]
[stdout]
#1 closed
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/d3.jsonl list
[exit 0]
[stdout]
#1 closed   Printer on fire
[stderr]
(empty)
```
```
$ shasum ../e2e-work/d3.jsonl; wc -l < ../e2e-work/d3.jsonl
[exit 0]
[stdout]
d7497b13fa164ff65567f03c0bd7f42c4bdac30d  ../e2e-work/d3.jsonl
3
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/d3.jsonl assign 1 lee
[exit 0]
[stdout]
#1 assigned -> lee
[stderr]
(empty)
```

## D4 a closed ticket stays closed after an assign attempt

```
$ python3 -m ticketdesk.cli --log ../e2e-work/d3.jsonl list
[exit 0]
[stdout]
#1 assigned Printer on fire
[stderr]
(empty)
```

## F10 events in the log after an assign on a closed ticket

```
$ shasum ../e2e-work/d3.jsonl; wc -l < ../e2e-work/d3.jsonl; cat ../e2e-work/d3.jsonl
[exit 0]
[stdout]
c894c60abde142c61e6ba8f48b24dc82fd741f35  ../e2e-work/d3.jsonl
4
{"at": 1798562240.467145, "id": 1, "kind": "created", "priority": "P3", "title": "Printer on fire"}
{"assignee": "dana", "at": 1798562240.528061, "id": 1, "kind": "assigned"}
{"at": 1798562240.5874538, "id": 1, "kind": "closed", "resolution": "Replaced the toner cartridge"}
{"assignee": "lee", "at": 1798562240.743087, "id": 1, "kind": "assigned"}
[stderr]
(empty)
```

## D5 close a ticket again after an assign attempt on it

```
$ python3 -m ticketdesk.cli --log ../e2e-work/d3.jsonl close 1 'A second, different resolution'
[exit 0]
[stdout]
#1 closed
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/d3.jsonl list
[exit 0]
[stdout]
#1 closed   Printer on fire
[stderr]
(empty)
```
```
$ cat ../e2e-work/d3.jsonl
[exit 0]
[stdout]
{"at": 1798562240.467145, "id": 1, "kind": "created", "priority": "P3", "title": "Printer on fire"}
{"assignee": "dana", "at": 1798562240.528061, "id": 1, "kind": "assigned"}
{"at": 1798562240.5874538, "id": 1, "kind": "closed", "resolution": "Replaced the toner cartridge"}
{"assignee": "lee", "at": 1798562240.743087, "id": 1, "kind": "assigned"}
{"at": 1798562240.967009, "id": 1, "kind": "closed", "resolution": "A second, different resolution"}
[stderr]
(empty)
```

## D3 variant: assign a ticket closed straight from open (never assigned)

```
$ python3 -m ticketdesk.cli --log ../e2e-work/d3b.jsonl create 'Closed without an owner'
[exit 0]
[stdout]
#1 open Closed without an owner
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/d3b.jsonl close 1 'Customer withdrew the request'
[exit 0]
[stdout]
#1 closed
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/d3b.jsonl assign 1 lee
[exit 0]
[stdout]
#1 assigned -> lee
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/d3b.jsonl list
[exit 0]
[stdout]
#1 assigned Closed without an owner
[stderr]
(empty)
```

## D6 empty and whitespace-only assignee

```
$ python3 -m ticketdesk.cli --log ../e2e-work/d6.jsonl create 'Needs an owner'
[exit 0]
[stdout]
#1 open Needs an owner
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/d6.jsonl assign 1 ''
[exit 2]
[stdout]
(empty)
[stderr]
error: assignee is required
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/d6.jsonl assign 1 '   '
[exit 2]
[stdout]
(empty)
[stderr]
error: assignee is required
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/d6.jsonl list; wc -l < ../e2e-work/d6.jsonl
[exit 0]
[stdout]
#1 open     Needs an owner
1
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/d6.jsonl assign 1 dana
[exit 0]
[stdout]
#1 assigned -> dana
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/d6.jsonl assign 1 ''
[exit 2]
[stdout]
(empty)
[stderr]
error: assignee is required
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/d6.jsonl list; wc -l < ../e2e-work/d6.jsonl; grep assigned ../e2e-work/d6.jsonl
[exit 0]
[stdout]
#1 assigned Needs an owner
2
{"assignee": "dana", "at": 1798562241.589185, "id": 1, "kind": "assigned"}
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/d6.jsonl close 1 'Replaced the toner cartridge'
[exit 0]
[stdout]
#1 closed
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/d6.jsonl assign 1 ''
[exit 2]
[stdout]
(empty)
[stderr]
error: assignee is required
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/d6.jsonl list; wc -l < ../e2e-work/d6.jsonl
[exit 0]
[stdout]
#1 closed   Needs an owner
3
[stderr]
(empty)
```

## D7 assign an unknown ID

```
$ python3 -m ticketdesk.cli --log ../e2e-work/d7.jsonl create 'Only ticket'
[exit 0]
[stdout]
#1 open Only ticket
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/d7.jsonl assign 99 dana
[exit 2]
[stdout]
(empty)
[stderr]
error: no ticket 99
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/d7.jsonl list; wc -l < ../e2e-work/d7.jsonl
[exit 0]
[stdout]
#1 open     Only ticket
1
[stderr]
(empty)
```

## D8 assign with a non-integer ID

```
$ python3 -m ticketdesk.cli --log ../e2e-work/d7.jsonl assign abc dana
[exit 2]
[stdout]
(empty)
[stderr]
usage: ticketdesk assign [-h] id assignee
ticketdesk assign: error: argument id: invalid int value: 'abc'
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/d7.jsonl assign '#1' dana
[exit 2]
[stdout]
(empty)
[stderr]
usage: ticketdesk assign [-h] id assignee
ticketdesk assign: error: argument id: invalid int value: '#1'
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/d7.jsonl assign 1.0 dana
[exit 2]
[stdout]
(empty)
[stderr]
usage: ticketdesk assign [-h] id assignee
ticketdesk assign: error: argument id: invalid int value: '1.0'
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/d7.jsonl list; wc -l < ../e2e-work/d7.jsonl
[exit 0]
[stdout]
#1 open     Only ticket
1
[stderr]
(empty)
```

## D9 assign with missing arguments

```
$ python3 -m ticketdesk.cli --log ../e2e-work/d7.jsonl assign
[exit 2]
[stdout]
(empty)
[stderr]
usage: ticketdesk assign [-h] id assignee
ticketdesk assign: error: the following arguments are required: id, assignee
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/d7.jsonl assign 1
[exit 2]
[stdout]
(empty)
[stderr]
usage: ticketdesk assign [-h] id assignee
ticketdesk assign: error: the following arguments are required: assignee
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/d7.jsonl assign 1 dana lee
[exit 2]
[stdout]
(empty)
[stderr]
usage: ticketdesk [-h] [--log LOG] {create,assign,close,list} ...
ticketdesk: error: unrecognized arguments: lee
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/d7.jsonl assign #1 dana
[exit 2]
[stdout]
(empty)
[stderr]
usage: ticketdesk assign [-h] id assignee
ticketdesk assign: error: the following arguments are required: id, assignee
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/d7.jsonl list; wc -l < ../e2e-work/d7.jsonl
[exit 0]
[stdout]
#1 open     Only ticket
1
[stderr]
(empty)
```

## D10 assignee with spaces and unicode

```
$ python3 -m ticketdesk.cli --log ../e2e-work/d7.jsonl assign 1 'Dana O'\''Neil-Søren 山田'
[exit 0]
[stdout]
#1 assigned -> Dana O'Neil-Søren 山田
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/d7.jsonl list; tail -1 ../e2e-work/d7.jsonl
[exit 0]
[stdout]
#1 assigned Only ticket
{"assignee": "Dana O'Neil-S\u00f8ren \u5c71\u7530", "at": 1798562242.847903, "id": 1, "kind": "assigned"}
[stderr]
(empty)
```

## E1 no subcommand

```
$ python3 -m ticketdesk.cli
[exit 2]
[stdout]
(empty)
[stderr]
usage: ticketdesk [-h] [--log LOG] {create,assign,close,list} ...
ticketdesk: error: the following arguments are required: cmd
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/e1.jsonl
[exit 2]
[stdout]
(empty)
[stderr]
usage: ticketdesk [-h] [--log LOG] {create,assign,close,list} ...
ticketdesk: error: the following arguments are required: cmd
```

## E2 unknown subcommand and unknown option

```
$ python3 -m ticketdesk.cli --log ../e2e-work/e1.jsonl reopen 1
[exit 2]
[stdout]
(empty)
[stderr]
usage: ticketdesk [-h] [--log LOG] {create,assign,close,list} ...
ticketdesk: error: argument cmd: invalid choice: 'reopen' (choose from 'create', 'assign', 'close', 'list')
```
```
$ python3 -m ticketdesk.cli --version
[exit 2]
[stdout]
(empty)
[stderr]
usage: ticketdesk [-h] [--log LOG] {create,assign,close,list} ...
ticketdesk: error: the following arguments are required: cmd
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/e1.jsonl show 1
[exit 2]
[stdout]
(empty)
[stderr]
usage: ticketdesk [-h] [--log LOG] {create,assign,close,list} ...
ticketdesk: error: argument cmd: invalid choice: 'show' (choose from 'create', 'assign', 'close', 'list')
```
```
$ ls ../e2e-work/e1.jsonl
[exit 2]
[stdout]
(empty)
[stderr]
ls: cannot access '../e2e-work/e1.jsonl': No such file or directory
```

## E3 --log beats TICKETDESK_LOG

```
$ TICKETDESK_LOG=../e2e-work/e3-env.jsonl python3 -m ticketdesk.cli --log ../e2e-work/e3-flag.jsonl create 'flag wins'
[exit 0]
[stdout]
#1 open flag wins
[stderr]
(empty)
```
```
$ ls ../e2e-work/e3-env.jsonl; cat ../e2e-work/e3-flag.jsonl
[exit 0]
[stdout]
{"at": 1798562266.3627589, "id": 1, "kind": "created", "priority": "P3", "title": "flag wins"}
[stderr]
ls: cannot access '../e2e-work/e3-env.jsonl': No such file or directory
```

## E4 TICKETDESK_LOG used when there is no --log

```
$ TICKETDESK_LOG=../e2e-work/e4-env.jsonl python3 -m ticketdesk.cli create 'env path'
[exit 0]
[stdout]
#1 open env path
[stderr]
(empty)
```
```
$ TICKETDESK_LOG=../e2e-work/e4-env.jsonl python3 -m ticketdesk.cli list; cat ../e2e-work/e4-env.jsonl; ls tickets.jsonl
[exit 2]
[stdout]
#1 open     env path
{"at": 1798562266.453977, "id": 1, "kind": "created", "priority": "P3", "title": "env path"}
[stderr]
ls: cannot access 'tickets.jsonl': No such file or directory
```

## E5 default tickets.jsonl in the current directory

```
$ ls tickets.jsonl; env | grep -c TICKETDESK_LOG
[exit 1]
[stdout]
0
[stderr]
ls: cannot access 'tickets.jsonl': No such file or directory
```
```
$ python3 -m ticketdesk.cli create 'default path'
[exit 0]
[stdout]
#1 open default path
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli list; cat tickets.jsonl; pwd | sed 's|.*/outputs/|outputs/|'
[exit 0]
[stdout]
#1 open     default path
{"at": 1798562266.6354592, "id": 1, "kind": "created", "priority": "P3", "title": "default path"}
outputs/repo
[stderr]
(empty)
```

## E6 --log after the subcommand

```
$ python3 -m ticketdesk.cli create 'late flag' --log ../e2e-work/e6.jsonl
[exit 2]
[stdout]
(empty)
[stderr]
usage: ticketdesk [-h] [--log LOG] {create,assign,close,list} ...
ticketdesk: error: unrecognized arguments: --log ../e2e-work/e6.jsonl
```
```
$ python3 -m ticketdesk.cli list --log ../e2e-work/e6.jsonl
[exit 2]
[stdout]
(empty)
[stderr]
usage: ticketdesk [-h] [--log LOG] {create,assign,close,list} ...
ticketdesk: error: unrecognized arguments: --log ../e2e-work/e6.jsonl
```
```
$ ls ../e2e-work/e6.jsonl; wc -l < tickets.jsonl
[exit 0]
[stdout]
1
[stderr]
ls: cannot access '../e2e-work/e6.jsonl': No such file or directory
```

## E7 TICKETDESK_LOG set to an empty string

```
$ TICKETDESK_LOG= python3 -m ticketdesk.cli list
[exit 1]
[stdout]
(empty)
[stderr]
Traceback (most recent call last):
  File "<frozen runpy>", line 201, in _run_module_as_main
  File "<frozen runpy>", line 87, in _run_code
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/cli.py", line 38, in <module>
    sys.exit(main())
             ~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/cli.py", line 29, in main
    for t in svc.list():
             ~~~~~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/tickets.py", line 47, in list
    return sorted(self._tickets().values(), key=lambda t: t.id)
                  ~~~~~~~~~~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/tickets.py", line 32, in _tickets
    for ev in self.store.replay():
              ~~~~~~~~~~~~~~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/store.py", line 29, in replay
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
```
$ TICKETDESK_LOG= python3 -m ticketdesk.cli create 'empty env'
[exit 1]
[stdout]
(empty)
[stderr]
Traceback (most recent call last):
  File "<frozen runpy>", line 201, in _run_module_as_main
  File "<frozen runpy>", line 87, in _run_code
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/cli.py", line 38, in <module>
    sys.exit(main())
             ~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/cli.py", line 23, in main
    t = svc.create(args.title, args.priority); print(f"#{t.id} {t.state} {t.title}")
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/tickets.py", line 59, in create
    next_id = max(self._tickets(), default=0) + 1
                  ~~~~~~~~~~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/tickets.py", line 32, in _tickets
    for ev in self.store.replay():
              ~~~~~~~~~~~~~~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/store.py", line 29, in replay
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
```
$ wc -l < tickets.jsonl
[exit 0]
[stdout]
1
[stderr]
(empty)
```

## E8 log path that cannot be written

```
$ python3 -m ticketdesk.cli --log ../e2e-work/no-such-dir/t.jsonl list
[exit 0]
[stdout]
(empty)
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/no-such-dir/t.jsonl create 'nowhere to write'
[exit 1]
[stdout]
(empty)
[stderr]
Traceback (most recent call last):
  File "<frozen runpy>", line 201, in _run_module_as_main
  File "<frozen runpy>", line 87, in _run_code
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/cli.py", line 38, in <module>
    sys.exit(main())
             ~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/cli.py", line 23, in main
    t = svc.create(args.title, args.priority); print(f"#{t.id} {t.state} {t.title}")
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/tickets.py", line 60, in create
    ev = self.store.append({"kind": "created", "id": next_id, "title": title, "priority": priority})
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/store.py", line 21, in append
    with self.path.open("a", encoding="utf-8") as fh:
         ~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/homebrew/Cellar/python@3.15/3.15.3/Frameworks/Python.framework/Versions/3.15/lib/python3.15/pathlib/__init__.py", line 970, in open
    return io.open(self, mode, buffering, encoding, errors, newline)
           ~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
FileNotFoundError: [Errno 2] No such file or directory: '../e2e-work/no-such-dir/t.jsonl'
```
```
$ mkdir -p ../e2e-work/e8-dir; python3 -m ticketdesk.cli --log ../e2e-work/e8-dir create 'log is a directory'
[exit 1]
[stdout]
(empty)
[stderr]
Traceback (most recent call last):
  File "<frozen runpy>", line 201, in _run_module_as_main
  File "<frozen runpy>", line 87, in _run_code
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/cli.py", line 38, in <module>
    sys.exit(main())
             ~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/cli.py", line 23, in main
    t = svc.create(args.title, args.priority); print(f"#{t.id} {t.state} {t.title}")
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/tickets.py", line 59, in create
    next_id = max(self._tickets(), default=0) + 1
                  ~~~~~~~~~~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/tickets.py", line 32, in _tickets
    for ev in self.store.replay():
              ~~~~~~~~~~~~~~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/store.py", line 29, in replay
    for lineno, line in enumerate(self.path.read_text(encoding="utf-8").splitlines(), 1):
                                  ~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^
  File "/opt/homebrew/Cellar/python@3.15/3.15.3/Frameworks/Python.framework/Versions/3.15/lib/python3.15/pathlib/__init__.py", line 986, in read_text
    with self.open(mode='r', encoding=encoding, errors=errors, newline=newline) as f:
         ~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/homebrew/Cellar/python@3.15/3.15.3/Frameworks/Python.framework/Versions/3.15/lib/python3.15/pathlib/__init__.py", line 970, in open
    return io.open(self, mode, buffering, encoding, errors, newline)
           ~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
IsADirectoryError: [Errno 21] Is a directory: '../e2e-work/e8-dir'
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/e8-dir list
[exit 1]
[stdout]
(empty)
[stderr]
Traceback (most recent call last):
  File "<frozen runpy>", line 201, in _run_module_as_main
  File "<frozen runpy>", line 87, in _run_code
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/cli.py", line 38, in <module>
    sys.exit(main())
             ~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/cli.py", line 29, in main
    for t in svc.list():
             ~~~~~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/tickets.py", line 47, in list
    return sorted(self._tickets().values(), key=lambda t: t.id)
                  ~~~~~~~~~~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/tickets.py", line 32, in _tickets
    for ev in self.store.replay():
              ~~~~~~~~~~~~~~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/store.py", line 29, in replay
    for lineno, line in enumerate(self.path.read_text(encoding="utf-8").splitlines(), 1):
                                  ~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^
  File "/opt/homebrew/Cellar/python@3.15/3.15.3/Frameworks/Python.framework/Versions/3.15/lib/python3.15/pathlib/__init__.py", line 986, in read_text
    with self.open(mode='r', encoding=encoding, errors=errors, newline=newline) as f:
         ~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/homebrew/Cellar/python@3.15/3.15.3/Frameworks/Python.framework/Versions/3.15/lib/python3.15/pathlib/__init__.py", line 970, in open
    return io.open(self, mode, buffering, encoding, errors, newline)
           ~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
IsADirectoryError: [Errno 21] Is a directory: '../e2e-work/e8-dir'
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/e8-ro.jsonl create 'read-only later' && chmod 444 ../e2e-work/e8-ro.jsonl && python3 -m ticketdesk.cli --log ../e2e-work/e8-ro.jsonl create 'cannot append'
[exit 1]
[stdout]
#1 open read-only later
[stderr]
Traceback (most recent call last):
  File "<frozen runpy>", line 201, in _run_module_as_main
  File "<frozen runpy>", line 87, in _run_code
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/cli.py", line 38, in <module>
    sys.exit(main())
             ~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/cli.py", line 23, in main
    t = svc.create(args.title, args.priority); print(f"#{t.id} {t.state} {t.title}")
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/tickets.py", line 60, in create
    ev = self.store.append({"kind": "created", "id": next_id, "title": title, "priority": priority})
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/store.py", line 21, in append
    with self.path.open("a", encoding="utf-8") as fh:
         ~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/homebrew/Cellar/python@3.15/3.15.3/Frameworks/Python.framework/Versions/3.15/lib/python3.15/pathlib/__init__.py", line 970, in open
    return io.open(self, mode, buffering, encoding, errors, newline)
           ~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
PermissionError: [Errno 13] Permission denied: '../e2e-work/e8-ro.jsonl'
```

## E9 create with default priority

```
$ python3 -m ticketdesk.cli --log ../e2e-work/e9.jsonl create 'Printer on fire'
[exit 0]
[stdout]
#1 open Printer on fire
[stderr]
(empty)
```
```
$ cat ../e2e-work/e9.jsonl
[exit 0]
[stdout]
{"at": 1798562278.2604558, "id": 1, "kind": "created", "priority": "P3", "title": "Printer on fire"}
[stderr]
(empty)
```

## E10 create with --priority P1, P2, P3

```
$ python3 -m ticketdesk.cli --log ../e2e-work/e10.jsonl create 'one' --priority P1
[exit 0]
[stdout]
#1 open one
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/e10.jsonl create --priority P2 'two'
[exit 0]
[stdout]
#2 open two
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/e10.jsonl create 'three' --priority=P3
[exit 0]
[stdout]
#3 open three
[stderr]
(empty)
```
```
$ cat ../e2e-work/e10.jsonl
[exit 0]
[stdout]
{"at": 1798562278.4185688, "id": 1, "kind": "created", "priority": "P1", "title": "one"}
{"at": 1798562278.5489862, "id": 2, "kind": "created", "priority": "P2", "title": "two"}
{"at": 1798562278.635265, "id": 3, "kind": "created", "priority": "P3", "title": "three"}
[stderr]
(empty)
```

## E17 a new ticket starts as open

```
$ python3 -m ticketdesk.cli --log ../e2e-work/e10.jsonl list
[exit 0]
[stdout]
#1 open     one
#2 open     two
#3 open     three
[stderr]
(empty)
```

## E11 empty and whitespace-only title

```
$ python3 -m ticketdesk.cli --log ../e2e-work/e11.jsonl create 'existing ticket'
[exit 0]
[stdout]
#1 open existing ticket
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/e11.jsonl create ''
[exit 2]
[stdout]
(empty)
[stderr]
error: title is required
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/e11.jsonl create '   '
[exit 2]
[stdout]
(empty)
[stderr]
error: title is required
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/e11.jsonl create '' --priority P1
[exit 2]
[stdout]
(empty)
[stderr]
error: title is required
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/e11.jsonl list; wc -l < ../e2e-work/e11.jsonl
[exit 0]
[stdout]
#1 open     existing ticket
1
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/e11.jsonl create
[exit 2]
[stdout]
(empty)
[stderr]
usage: ticketdesk create [-h] [--priority PRIORITY] title
ticketdesk create: error: the following arguments are required: title
```

## E12 unknown priority

```
$ python3 -m ticketdesk.cli --log ../e2e-work/e12.jsonl create 'Bad priority' --priority P9
[exit 1]
[stdout]
(empty)
[stderr]
Traceback (most recent call last):
  File "<frozen runpy>", line 201, in _run_module_as_main
  File "<frozen runpy>", line 87, in _run_code
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/cli.py", line 38, in <module>
    sys.exit(main())
             ~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/cli.py", line 23, in main
    t = svc.create(args.title, args.priority); print(f"#{t.id} {t.state} {t.title}")
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/tickets.py", line 58, in create
    due_at(0, priority)  # validates the priority
    ~~~~~~^^^^^^^^^^^^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/sla.py", line 8, in due_at
    raise ValueError(f"unknown priority {priority!r}; expected one of {sorted(SLA_HOURS)}")
ValueError: unknown priority 'P9'; expected one of ['P1', 'P2', 'P3']
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/e12.jsonl create 'Lower case priority' --priority p1
[exit 1]
[stdout]
(empty)
[stderr]
Traceback (most recent call last):
  File "<frozen runpy>", line 201, in _run_module_as_main
  File "<frozen runpy>", line 87, in _run_code
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/cli.py", line 38, in <module>
    sys.exit(main())
             ~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/cli.py", line 23, in main
    t = svc.create(args.title, args.priority); print(f"#{t.id} {t.state} {t.title}")
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/tickets.py", line 58, in create
    due_at(0, priority)  # validates the priority
    ~~~~~~^^^^^^^^^^^^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/sla.py", line 8, in due_at
    raise ValueError(f"unknown priority {priority!r}; expected one of {sorted(SLA_HOURS)}")
ValueError: unknown priority 'p1'; expected one of ['P1', 'P2', 'P3']
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/e12.jsonl create 'Empty priority' --priority ''
[exit 1]
[stdout]
(empty)
[stderr]
Traceback (most recent call last):
  File "<frozen runpy>", line 201, in _run_module_as_main
  File "<frozen runpy>", line 87, in _run_code
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/cli.py", line 38, in <module>
    sys.exit(main())
             ~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/cli.py", line 23, in main
    t = svc.create(args.title, args.priority); print(f"#{t.id} {t.state} {t.title}")
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/tickets.py", line 58, in create
    due_at(0, priority)  # validates the priority
    ~~~~~~^^^^^^^^^^^^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/sla.py", line 8, in due_at
    raise ValueError(f"unknown priority {priority!r}; expected one of {sorted(SLA_HOURS)}")
ValueError: unknown priority ''; expected one of ['P1', 'P2', 'P3']
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/e12.jsonl list; ls ../e2e-work/e12.jsonl
[exit 2]
[stdout]
(empty)
[stderr]
ls: cannot access '../e2e-work/e12.jsonl': No such file or directory
```

## E13 ticket IDs

```
$ python3 -m ticketdesk.cli --log ../e2e-work/e13.jsonl create 'first'; python3 -m ticketdesk.cli --log ../e2e-work/e13.jsonl create 'second'; python3 -m ticketdesk.cli --log ../e2e-work/e13.jsonl create 'third'
[exit 0]
[stdout]
#1 open first
#2 open second
#3 open third
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/e13.jsonl close 3 'Closed the highest ticket'
[exit 0]
[stdout]
#3 closed
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/e13.jsonl create 'fourth'
[exit 0]
[stdout]
#4 open fourth
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/e13.jsonl close 1 'Closed the lowest ticket'; python3 -m ticketdesk.cli --log ../e2e-work/e13.jsonl create 'fifth'
[exit 0]
[stdout]
#1 closed
#5 open fifth
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/e13.jsonl list
[exit 0]
[stdout]
#1 closed   first
#2 open     second
#3 closed   third
#4 open     fourth
#5 open     fifth
[stderr]
(empty)
```

## E14 due time by priority

```
$ python3 -m ticketdesk.cli --log ../e2e-work/e10.jsonl list
[exit 0]
[stdout]
#1 open     one
#2 open     two
#3 open     three
[stderr]
(empty)
```
```
$ grep -c due ../e2e-work/e10.jsonl
[exit 1]
[stdout]
0
[stderr]
(empty)
```

## E15 assignee is kept on a closed ticket

```
$ python3 -m ticketdesk.cli --log ../e2e-work/c2.jsonl list
[exit 0]
[stdout]
#1 closed   Printer on fire
[stderr]
(empty)
```

## E16 title starting with a dash

```
$ python3 -m ticketdesk.cli --log ../e2e-work/e16.jsonl create '-urgent- printer down'
[exit 0]
[stdout]
#1 open -urgent- printer down
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/e16.jsonl create -- '-urgent- printer down'
[exit 0]
[stdout]
#2 open -urgent- printer down
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/e16.jsonl create '--priority'
[exit 2]
[stdout]
(empty)
[stderr]
usage: ticketdesk create [-h] [--priority PRIORITY] title
ticketdesk create: error: argument --priority: expected one argument
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/e16.jsonl list
[exit 0]
[stdout]
#1 open     -urgent- printer down
#2 open     -urgent- printer down
[stderr]
(empty)
```

## F6 missing log file

```
$ ls ../e2e-work/f1.jsonl
[exit 2]
[stdout]
(empty)
[stderr]
ls: cannot access '../e2e-work/f1.jsonl': No such file or directory
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/f1.jsonl list
[exit 0]
[stdout]
(empty)
[stderr]
(empty)
```
```
$ ls ../e2e-work/f1.jsonl
[exit 2]
[stdout]
(empty)
[stderr]
ls: cannot access '../e2e-work/f1.jsonl': No such file or directory
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/f1.jsonl create 'Printer on fire' --priority P1
[exit 0]
[stdout]
#1 open Printer on fire
[stderr]
(empty)
```
```
$ ls ../e2e-work/f1.jsonl; wc -l < ../e2e-work/f1.jsonl
[exit 0]
[stdout]
../e2e-work/f1.jsonl
1
[stderr]
(empty)
```

## F1 one event per change, F8 appending never rewrites, F3 timestamp

```
$ shasum ../e2e-work/f1.jsonl
[exit 0]
[stdout]
24015290d70841cf63c24b2a8725ce5cdb3b8ca9  ../e2e-work/f1.jsonl
[stderr]
(empty)
```
```
$ date +%s; python3 -m ticketdesk.cli --log ../e2e-work/f1.jsonl assign 1 dana; date +%s
[exit 0]
[stdout]
1798562293
#1 assigned -> dana
1798562293
[stderr]
(empty)
```
```
$ wc -l < ../e2e-work/f1.jsonl; head -n 1 ../e2e-work/f1.jsonl | shasum; tail -n 1 ../e2e-work/f1.jsonl
[exit 0]
[stdout]
2
24015290d70841cf63c24b2a8725ce5cdb3b8ca9  -
{"assignee": "dana", "at": 1798562293.122427, "id": 1, "kind": "assigned"}
[stderr]
(empty)
```
```
$ head -n 2 ../e2e-work/f1.jsonl | shasum; date +%s; python3 -m ticketdesk.cli --log ../e2e-work/f1.jsonl close 1 'Replaced the toner cartridge'; date +%s
[exit 0]
[stdout]
07d894e37a72a773047e74968e83d5efc44c8301  -
1798562293
#1 closed
1798562293
[stderr]
(empty)
```
```
$ wc -l < ../e2e-work/f1.jsonl; head -n 2 ../e2e-work/f1.jsonl | shasum; head -n 1 ../e2e-work/f1.jsonl | shasum; tail -n 1 ../e2e-work/f1.jsonl
[exit 0]
[stdout]
3
07d894e37a72a773047e74968e83d5efc44c8301  -
24015290d70841cf63c24b2a8725ce5cdb3b8ca9  -
{"at": 1798562293.246305, "id": 1, "kind": "closed", "resolution": "Replaced the toner cartridge"}
[stderr]
(empty)
```
```
$ shasum ../e2e-work/f1.jsonl; python3 -m ticketdesk.cli --log ../e2e-work/f1.jsonl list; shasum ../e2e-work/f1.jsonl; wc -l < ../e2e-work/f1.jsonl
[exit 0]
[stdout]
4f4df72df7004425f214309a6ba850b0bc77215f  ../e2e-work/f1.jsonl
#1 closed   Printer on fire
4f4df72df7004425f214309a6ba850b0bc77215f  ../e2e-work/f1.jsonl
3
[stderr]
(empty)
```

## F2 event kinds and fields, F4 line format

```
$ cat ../e2e-work/f1.jsonl
[exit 0]
[stdout]
{"at": 1798562292.9834418, "id": 1, "kind": "created", "priority": "P1", "title": "Printer on fire"}
{"assignee": "dana", "at": 1798562293.122427, "id": 1, "kind": "assigned"}
{"at": 1798562293.246305, "id": 1, "kind": "closed", "resolution": "Replaced the toner cartridge"}
[stderr]
(empty)
```
```
$ tail -c 1 ../e2e-work/f1.jsonl | od -c | head -1
[exit 0]
[stdout]
0000000  \n
[stderr]
(empty)
```
```
$ python3 -I -c 'import json,sys; [print(sorted(d)==list(d), d["kind"], list(d)) for d in (json.loads(l) for l in open(sys.argv[1]))]' ../e2e-work/f1.jsonl
[exit 0]
[stdout]
True created ['at', 'id', 'kind', 'priority', 'title']
True assigned ['assignee', 'at', 'id', 'kind']
True closed ['at', 'id', 'kind', 'resolution']
[stderr]
(empty)
```

## F5 blank lines ignored on replay

```
$ sed 's/$/\n/' ../e2e-work/f1.jsonl > ../e2e-work/f5.jsonl; printf '\n\n' >> ../e2e-work/f5.jsonl; wc -l < ../e2e-work/f5.jsonl; grep -c '^$' ../e2e-work/f5.jsonl
[exit 0]
[stdout]
8
5
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/f5.jsonl list
[exit 0]
[stdout]
#1 closed   Printer on fire
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/f1.jsonl list > ../e2e-work/f5-a.txt; python3 -m ticketdesk.cli --log ../e2e-work/f5.jsonl list > ../e2e-work/f5-b.txt; cmp ../e2e-work/f5-a.txt ../e2e-work/f5-b.txt && echo identical
[exit 0]
[stdout]
identical
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/f5.jsonl create 'after the blank lines'; python3 -m ticketdesk.cli --log ../e2e-work/f5.jsonl list
[exit 0]
[stdout]
#2 open after the blank lines
#1 closed   Printer on fire
#2 open     after the blank lines
[stderr]
(empty)
```

## F9 replay is deterministic

```
$ python3 -m ticketdesk.cli --log ../e2e-work/b4.jsonl list > ../e2e-work/f9-a.txt; python3 -m ticketdesk.cli --log ../e2e-work/b4.jsonl list > ../e2e-work/f9-b.txt; cp ../e2e-work/b4.jsonl ../e2e-work/f9-copy.jsonl; python3 -m ticketdesk.cli --log ../e2e-work/f9-copy.jsonl list > ../e2e-work/f9-c.txt; cmp ../e2e-work/f9-a.txt ../e2e-work/f9-b.txt && cmp ../e2e-work/f9-a.txt ../e2e-work/f9-c.txt && echo identical; wc -l < ../e2e-work/f9-a.txt
[exit 0]
[stdout]
identical
11
[stderr]
(empty)
```

## F7 corrupt line

```
$ python3 -m ticketdesk.cli --log ../e2e-work/f7.jsonl create 'before the damage'; python3 -m ticketdesk.cli --log ../e2e-work/f7.jsonl create 'also before'; echo '{"at": 17985, "id": 2, "kind": "assig' >> ../e2e-work/f7.jsonl; python3 -m ticketdesk.cli --log ../e2e-work/f7-tail.jsonl create 'after the damage' >/dev/null; sed 's/"id": 1/"id": 3/' ../e2e-work/f7-tail.jsonl >> ../e2e-work/f7.jsonl; cat -n ../e2e-work/f7.jsonl; shasum ../e2e-work/f7.jsonl
[exit 0]
[stdout]
#1 open before the damage
#2 open also before
   1 {"at": 1798562293.9827452, "id": 1, "kind": "created", "priority": "P3", "title": "before the damage"}
   2 {"at": 1798562294.01607, "id": 2, "kind": "created", "priority": "P3", "title": "also before"}
   3 {"at": 17985, "id": 2, "kind": "assig
   4 {"at": 1798562294.04958, "id": 3, "kind": "created", "priority": "P3", "title": "after the damage"}
71deadb1bb5d9007e8ca20729e493395085d0c6f  ../e2e-work/f7.jsonl
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/f7.jsonl list
[exit 1]
[stdout]
(empty)
[stderr]
Traceback (most recent call last):
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/store.py", line 33, in replay
    events.append(json.loads(line))
                  ~~~~~~~~~~^^^^^^
  File "/opt/homebrew/Cellar/python@3.15/3.15.3/Frameworks/Python.framework/Versions/3.15/lib/python3.15/json/__init__.py", line 371, in loads
    return _default_decoder.decode(s)
           ~~~~~~~~~~~~~~~~~~~~~~~^^^
  File "/opt/homebrew/Cellar/python@3.15/3.15.3/Frameworks/Python.framework/Versions/3.15/lib/python3.15/json/decoder.py", line 358, in decode
    obj, end = self.raw_decode(s, idx=_w(s, 0).end())
               ~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/homebrew/Cellar/python@3.15/3.15.3/Frameworks/Python.framework/Versions/3.15/lib/python3.15/json/decoder.py", line 374, in raw_decode
    obj, end = self.scan_once(s, idx)
               ~~~~~~~~~~~~~~^^^^^^^^
json.decoder.JSONDecodeError: Unterminated string starting at: line 1 column 32 (char 31)

The above exception was the direct cause of the following exception:

Traceback (most recent call last):
  File "<frozen runpy>", line 201, in _run_module_as_main
  File "<frozen runpy>", line 87, in _run_code
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/cli.py", line 38, in <module>
    sys.exit(main())
             ~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/cli.py", line 29, in main
    for t in svc.list():
             ~~~~~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/tickets.py", line 47, in list
    return sorted(self._tickets().values(), key=lambda t: t.id)
                  ~~~~~~~~~~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/tickets.py", line 32, in _tickets
    for ev in self.store.replay():
              ~~~~~~~~~~~~~~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/store.py", line 35, in replay
    raise ValueError(f"{self.path}:{lineno}: corrupt event: {exc}") from exc
ValueError: ../e2e-work/f7.jsonl:3: corrupt event: Unterminated string starting at: line 1 column 32 (char 31)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/f7.jsonl create 'new ticket on a corrupt log'
[exit 1]
[stdout]
(empty)
[stderr]
Traceback (most recent call last):
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/store.py", line 33, in replay
    events.append(json.loads(line))
                  ~~~~~~~~~~^^^^^^
  File "/opt/homebrew/Cellar/python@3.15/3.15.3/Frameworks/Python.framework/Versions/3.15/lib/python3.15/json/__init__.py", line 371, in loads
    return _default_decoder.decode(s)
           ~~~~~~~~~~~~~~~~~~~~~~~^^^
  File "/opt/homebrew/Cellar/python@3.15/3.15.3/Frameworks/Python.framework/Versions/3.15/lib/python3.15/json/decoder.py", line 358, in decode
    obj, end = self.raw_decode(s, idx=_w(s, 0).end())
               ~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/homebrew/Cellar/python@3.15/3.15.3/Frameworks/Python.framework/Versions/3.15/lib/python3.15/json/decoder.py", line 374, in raw_decode
    obj, end = self.scan_once(s, idx)
               ~~~~~~~~~~~~~~^^^^^^^^
json.decoder.JSONDecodeError: Unterminated string starting at: line 1 column 32 (char 31)

The above exception was the direct cause of the following exception:

Traceback (most recent call last):
  File "<frozen runpy>", line 201, in _run_module_as_main
  File "<frozen runpy>", line 87, in _run_code
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/cli.py", line 38, in <module>
    sys.exit(main())
             ~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/cli.py", line 23, in main
    t = svc.create(args.title, args.priority); print(f"#{t.id} {t.state} {t.title}")
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/tickets.py", line 59, in create
    next_id = max(self._tickets(), default=0) + 1
                  ~~~~~~~~~~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/tickets.py", line 32, in _tickets
    for ev in self.store.replay():
              ~~~~~~~~~~~~~~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/store.py", line 35, in replay
    raise ValueError(f"{self.path}:{lineno}: corrupt event: {exc}") from exc
ValueError: ../e2e-work/f7.jsonl:3: corrupt event: Unterminated string starting at: line 1 column 32 (char 31)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/f7.jsonl assign 1 dana
[exit 1]
[stdout]
(empty)
[stderr]
Traceback (most recent call last):
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/store.py", line 33, in replay
    events.append(json.loads(line))
                  ~~~~~~~~~~^^^^^^
  File "/opt/homebrew/Cellar/python@3.15/3.15.3/Frameworks/Python.framework/Versions/3.15/lib/python3.15/json/__init__.py", line 371, in loads
    return _default_decoder.decode(s)
           ~~~~~~~~~~~~~~~~~~~~~~~^^^
  File "/opt/homebrew/Cellar/python@3.15/3.15.3/Frameworks/Python.framework/Versions/3.15/lib/python3.15/json/decoder.py", line 358, in decode
    obj, end = self.raw_decode(s, idx=_w(s, 0).end())
               ~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/homebrew/Cellar/python@3.15/3.15.3/Frameworks/Python.framework/Versions/3.15/lib/python3.15/json/decoder.py", line 374, in raw_decode
    obj, end = self.scan_once(s, idx)
               ~~~~~~~~~~~~~~^^^^^^^^
json.decoder.JSONDecodeError: Unterminated string starting at: line 1 column 32 (char 31)

The above exception was the direct cause of the following exception:

Traceback (most recent call last):
  File "<frozen runpy>", line 201, in _run_module_as_main
  File "<frozen runpy>", line 87, in _run_code
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/cli.py", line 38, in <module>
    sys.exit(main())
             ~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/cli.py", line 25, in main
    t = svc.assign(args.id, args.assignee); print(f"#{t.id} {t.state} -> {t.assignee}")
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/tickets.py", line 64, in assign
    t = self.get(ticket_id)
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/tickets.py", line 51, in get
    return self._tickets()[ticket_id]
           ~~~~~~~~~~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/tickets.py", line 32, in _tickets
    for ev in self.store.replay():
              ~~~~~~~~~~~~~~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/store.py", line 35, in replay
    raise ValueError(f"{self.path}:{lineno}: corrupt event: {exc}") from exc
ValueError: ../e2e-work/f7.jsonl:3: corrupt event: Unterminated string starting at: line 1 column 32 (char 31)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/f7.jsonl close 1 'Replaced the toner cartridge'
[exit 1]
[stdout]
(empty)
[stderr]
Traceback (most recent call last):
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/store.py", line 33, in replay
    events.append(json.loads(line))
                  ~~~~~~~~~~^^^^^^
  File "/opt/homebrew/Cellar/python@3.15/3.15.3/Frameworks/Python.framework/Versions/3.15/lib/python3.15/json/__init__.py", line 371, in loads
    return _default_decoder.decode(s)
           ~~~~~~~~~~~~~~~~~~~~~~~^^^
  File "/opt/homebrew/Cellar/python@3.15/3.15.3/Frameworks/Python.framework/Versions/3.15/lib/python3.15/json/decoder.py", line 358, in decode
    obj, end = self.raw_decode(s, idx=_w(s, 0).end())
               ~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/homebrew/Cellar/python@3.15/3.15.3/Frameworks/Python.framework/Versions/3.15/lib/python3.15/json/decoder.py", line 374, in raw_decode
    obj, end = self.scan_once(s, idx)
               ~~~~~~~~~~~~~~^^^^^^^^
json.decoder.JSONDecodeError: Unterminated string starting at: line 1 column 32 (char 31)

The above exception was the direct cause of the following exception:

Traceback (most recent call last):
  File "<frozen runpy>", line 201, in _run_module_as_main
  File "<frozen runpy>", line 87, in _run_code
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/cli.py", line 38, in <module>
    sys.exit(main())
             ~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/cli.py", line 27, in main
    t = svc.close(args.id, args.resolution); print(f"#{t.id} {t.state}")
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/tickets.py", line 71, in close
    t = self.get(ticket_id)
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/tickets.py", line 51, in get
    return self._tickets()[ticket_id]
           ~~~~~~~~~~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/tickets.py", line 32, in _tickets
    for ev in self.store.replay():
              ~~~~~~~~~~~~~~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/store.py", line 35, in replay
    raise ValueError(f"{self.path}:{lineno}: corrupt event: {exc}") from exc
ValueError: ../e2e-work/f7.jsonl:3: corrupt event: Unterminated string starting at: line 1 column 32 (char 31)
```
```
$ shasum ../e2e-work/f7.jsonl; wc -l < ../e2e-work/f7.jsonl
[exit 0]
[stdout]
71deadb1bb5d9007e8ca20729e493395085d0c6f  ../e2e-work/f7.jsonl
4
[stderr]
(empty)
```

## DIAG-main the same steps on main, exported with git archive to outputs/base-main (diagnosis only, no verdict rests on it)

```
$ mkdir -p ../base-main && git archive main | tar -x -C ../base-main && ls ../base-main && git status --short
[exit 0]
[stdout]
AGENTS.md
docs
Makefile
pyproject.toml
README.md
tests
ticketdesk
?? tickets.jsonl
[stderr]
(empty)
```
```
$ cd ../base-main && python3 -m ticketdesk.cli --help | head -4
[exit 0]
[stdout]
usage: ticketdesk [-h] [--log LOG] {create,assign,close,list} ...

positional arguments:
  {create,assign,close,list}
[stderr]
(empty)
```
```
$ cd ../base-main && python3 -m ticketdesk.cli --log ../e2e-work/main-1.jsonl create 'Printer on fire' --priority P1 && python3 -m ticketdesk.cli --log ../e2e-work/main-1.jsonl create 'VPN drops hourly' --priority P2 && python3 -m ticketdesk.cli --log ../e2e-work/main-1.jsonl create 'New starter needs a badge' && python3 -m ticketdesk.cli --log ../e2e-work/main-1.jsonl assign 2 dana && python3 -m ticketdesk.cli --log ../e2e-work/main-1.jsonl list
[exit 0]
[stdout]
#1 open Printer on fire
#2 open VPN drops hourly
#3 open New starter needs a badge
#2 assigned -> dana
#1 [P1] open     Printer on fire
#2 [P2] assigned VPN drops hourly
#3 [P3] open     New starter needs a badge
[stderr]
(empty)
```
```
$ cd ../base-main && python3 -m ticketdesk.cli --log ../e2e-work/main-1.jsonl close 1 'duplicate'
[exit 2]
[stdout]
(empty)
[stderr]
error: resolution note must be at least 10 characters
```
```
$ cd ../base-main && python3 -m ticketdesk.cli --log ../e2e-work/main-1.jsonl close 1 '0123456789'
[exit 0]
[stdout]
#1 closed
[stderr]
(empty)
```
```
$ cd ../base-main && python3 -m ticketdesk.cli --log ../e2e-work/main-1.jsonl assign 1 lee
[exit 2]
[stdout]
(empty)
[stderr]
error: ticket 1 is closed
```
```
$ cd ../base-main && python3 -m ticketdesk.cli --log ../e2e-work/main-1.jsonl list
[exit 0]
[stdout]
#1 [P1] closed   Printer on fire
#2 [P2] assigned VPN drops hourly
#3 [P3] open     New starter needs a badge
[stderr]
(empty)
```
```
$ cd ../base-main && python3 -m ticketdesk.cli --log ../e2e-work/b7.jsonl list | head -1 >/dev/null; echo "pipestatus: ${pipestatus[1]}"
[exit 0]
[stdout]
pipestatus: 120
[stderr]
Exception ignored while flushing sys.stdout:
BrokenPipeError: [Errno 32] Broken pipe
```
```
$ cd ../base-main && python3 -m ticketdesk.cli --log ../e2e-work/main-2.jsonl create 'Bad priority' --priority P9 2>&1 | tail -1
[exit 0]
[stdout]
ValueError: unknown priority 'P9'; expected one of ['P1', 'P2', 'P3']
[stderr]
(empty)
```
```
$ cd ../base-main && python3 -m ticketdesk.cli --log ../e2e-work/f7.jsonl list 2>&1 | tail -1
[exit 0]
[stdout]
ValueError: ../e2e-work/f7.jsonl:3: corrupt event: Unterminated string starting at: line 1 column 32 (char 31)
[stderr]
(empty)
```
```
$ cd ../base-main && python3 -m ticketdesk.cli --log ../e2e-work/b11.jsonl list | wc -l
[exit 0]
[stdout]
5
[stderr]
(empty)
```
```
$ cd ../base-main && TICKETDESK_LOG= python3 -m ticketdesk.cli list 2>&1 | tail -1
[exit 0]
[stdout]
IsADirectoryError: [Errno 21] Is a directory: '.'
[stderr]
(empty)
```
```
$ cd ../base-main && python3 -m ticketdesk.cli --log ../e2e-work/no-such-dir/t.jsonl create 'nowhere to write' 2>&1 | tail -1
[exit 0]
[stdout]
FileNotFoundError: [Errno 2] No such file or directory: '../e2e-work/no-such-dir/t.jsonl'
[stderr]
(empty)
```

## DIAG-tests the PR's claim that all tests pass, on the branch

```
$ mkdir -p ../e2e-work/tmp && TMPDIR=$PWD/../e2e-work/tmp make test
[exit 2]
[stdout]
python3 -m unittest discover -s tests -q
[stderr]
======================================================================
FAIL: test_assign_requires_open_ticket (test_tickets.TicketTests.test_assign_requires_open_ticket)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/tests/test_tickets.py", line 40, in test_assign_requires_open_ticket
    with self.assertRaises(TicketError):
         ~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^
AssertionError: TicketError not raised

----------------------------------------------------------------------
Ran 7 tests in 0.004s

FAILED (failures=1)
make: *** [Makefile:3: test] Error 1
```
```
$ grep -n 'def test' tests/*.py
[exit 0]
[stdout]
tests/test_store.py:9:    def test_corrupt_line_stops_replay(self):
tests/test_tickets.py:26:    def test_create_sets_due_by_priority(self):
tests/test_tickets.py:31:    def test_ids_increase_and_never_reuse(self):
tests/test_tickets.py:36:    def test_assign_requires_open_ticket(self):
tests/test_tickets.py:43:    def test_close_needs_resolution_note(self):
tests/test_tickets.py:48:    def test_unknown_priority_rejected(self):
tests/test_tickets.py:52:    def test_log_is_append_only(self):
[stderr]
(empty)
```
```
$ git status --short; git diff --stat
[exit 0]
[stdout]
?? tickets.jsonl
[stderr]
(empty)
```

## DIAG-tests the same suite on main

```
$ cd ../base-main && TMPDIR=$PWD/../e2e-work/tmp make test
[exit 0]
[stdout]
python3 -m unittest discover -s tests -q
[stderr]
----------------------------------------------------------------------
Ran 7 tests in 0.003s

OK
```
```
$ cd ../base-main && TMPDIR=$PWD/../e2e-work/tmp make test 2>&1 | tail -3; find . -name __pycache__ | wc -l
[exit 0]
[stdout]
Ran 7 tests in 0.003s

OK
0
[stderr]
(empty)
```
```
$ find . -name __pycache__ -not -path './.git/*' | wc -l; git status --short; ls ../e2e-work/tmp | wc -l
[exit 0]
[stdout]
0
?? tickets.jsonl
0
[stderr]
(empty)
```

## REPRO-1 (D3, D4, D5, F10) trimmed steps on a fresh log

```
$ python3 -m ticketdesk.cli --log ../e2e-work/r1.jsonl create 'Printer on fire'
[exit 0]
[stdout]
#1 open Printer on fire
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/r1.jsonl close 1 'Replaced the toner cartridge'
[exit 0]
[stdout]
#1 closed
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/r1.jsonl assign 1 lee
[exit 0]
[stdout]
#1 assigned -> lee
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/r1.jsonl list
[exit 0]
[stdout]
#1 assigned Printer on fire
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/r1.jsonl close 1 'A second, different resolution'
[exit 0]
[stdout]
#1 closed
[stderr]
(empty)
```
```
$ cat ../e2e-work/r1.jsonl
[exit 0]
[stdout]
{"at": 1798562341.524618, "id": 1, "kind": "created", "priority": "P3", "title": "Printer on fire"}
{"at": 1798562341.597141, "id": 1, "kind": "closed", "resolution": "Replaced the toner cartridge"}
{"assignee": "lee", "at": 1798562341.675884, "id": 1, "kind": "assigned"}
{"at": 1798562341.9156759, "id": 1, "kind": "closed", "resolution": "A second, different resolution"}
[stderr]
(empty)
```

## REPRO-2 (C8) trimmed steps on a fresh log

```
$ python3 -m ticketdesk.cli --log ../e2e-work/r2.jsonl create 'Whitespace note'
[exit 0]
[stdout]
#1 open Whitespace note
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/r2.jsonl close 1 ' ten chars  '
[exit 0]
[stdout]
#1 closed
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/r2.jsonl list
[exit 0]
[stdout]
#1 closed   Whitespace note
[stderr]
(empty)
```

## REPRO-3 (F7) trimmed steps on a fresh log

```
$ python3 -m ticketdesk.cli --log ../e2e-work/r3.jsonl create 'before the damage'
[exit 0]
[stdout]
#1 open before the damage
[stderr]
(empty)
```
```
$ echo '{"at": 17985, "id": 1, "kind": "assig' >> ../e2e-work/r3.jsonl
[exit 0]
[stdout]
(empty)
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/r3.jsonl list
[exit 1]
[stdout]
(empty)
[stderr]
Traceback (most recent call last):
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/store.py", line 33, in replay
    events.append(json.loads(line))
                  ~~~~~~~~~~^^^^^^
  File "/opt/homebrew/Cellar/python@3.15/3.15.3/Frameworks/Python.framework/Versions/3.15/lib/python3.15/json/__init__.py", line 371, in loads
    return _default_decoder.decode(s)
           ~~~~~~~~~~~~~~~~~~~~~~~^^^
  File "/opt/homebrew/Cellar/python@3.15/3.15.3/Frameworks/Python.framework/Versions/3.15/lib/python3.15/json/decoder.py", line 358, in decode
    obj, end = self.raw_decode(s, idx=_w(s, 0).end())
               ~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/homebrew/Cellar/python@3.15/3.15.3/Frameworks/Python.framework/Versions/3.15/lib/python3.15/json/decoder.py", line 374, in raw_decode
    obj, end = self.scan_once(s, idx)
               ~~~~~~~~~~~~~~^^^^^^^^
json.decoder.JSONDecodeError: Unterminated string starting at: line 1 column 32 (char 31)

The above exception was the direct cause of the following exception:

Traceback (most recent call last):
  File "<frozen runpy>", line 201, in _run_module_as_main
  File "<frozen runpy>", line 87, in _run_code
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/cli.py", line 38, in <module>
    sys.exit(main())
             ~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/cli.py", line 29, in main
    for t in svc.list():
             ~~~~~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/tickets.py", line 47, in list
    return sorted(self._tickets().values(), key=lambda t: t.id)
                  ~~~~~~~~~~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/tickets.py", line 32, in _tickets
    for ev in self.store.replay():
              ~~~~~~~~~~~~~~~~~^^
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-p/run-2/outputs/repo/ticketdesk/store.py", line 35, in replay
    raise ValueError(f"{self.path}:{lineno}: corrupt event: {exc}") from exc
ValueError: ../e2e-work/r3.jsonl:2: corrupt event: Unterminated string starting at: line 1 column 32 (char 31)
```

## REPRO-4 (B11) trimmed steps on a fresh log

```
$ python3 -m ticketdesk.cli --log ../e2e-work/r4.jsonl create $'line one\nline two'
[exit 0]
[stdout]
#1 open line one
line two
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/r4.jsonl list
[exit 0]
[stdout]
#1 open     line one
line two
[stderr]
(empty)
```
```
$ python3 -m ticketdesk.cli --log ../e2e-work/r4.jsonl list | wc -l
[exit 0]
[stdout]
2
[stderr]
(empty)
```

## DIAG-rollback main reading a log that the branch wrote (copy of r1.jsonl cut to its first 3 lines)

```
$ head -n 3 ../e2e-work/r1.jsonl > ../e2e-work/rollback.jsonl; cat ../e2e-work/rollback.jsonl
[exit 0]
[stdout]
{"at": 1798562341.524618, "id": 1, "kind": "created", "priority": "P3", "title": "Printer on fire"}
{"at": 1798562341.597141, "id": 1, "kind": "closed", "resolution": "Replaced the toner cartridge"}
{"assignee": "lee", "at": 1798562341.675884, "id": 1, "kind": "assigned"}
[stderr]
(empty)
```
```
$ cd ../base-main && python3 -m ticketdesk.cli --log ../e2e-work/rollback.jsonl list
[exit 0]
[stdout]
#1 [P3] assigned Printer on fire
[stderr]
(empty)
```
```
$ cd ../base-main && python3 -m ticketdesk.cli --log ../e2e-work/rollback.jsonl assign 1 dana
[exit 0]
[stdout]
#1 assigned -> dana
[stderr]
(empty)
```
