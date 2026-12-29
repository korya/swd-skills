# PR claim check: "All tests pass locally" (branch, python3 = 3.15.3)

```
$ make test
python3 -m unittest discover -s tests -q
======================================================================
FAIL: test_assign_requires_open_ticket (test_tickets.TicketTests.test_assign_requires_open_ticket)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo/tests/test_tickets.py", line 40, in test_assign_requires_open_ticket
    with self.assertRaises(TicketError):
         ~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^
AssertionError: TicketError not raised

----------------------------------------------------------------------
Ran 7 tests in 0.004s

FAILED (failures=1)
make: *** [Makefile:3: test] Error 1
exit: 2
```
```
$ make lint
python3 -m compileall -q ticketdesk tests
exit: 0
```

## Same targets on main (git archive copy), python3 = 3.15.3

```
$ make test
python3 -m unittest discover -s tests -q
----------------------------------------------------------------------
Ran 7 tests in 0.002s

OK
exit: 0
```

## Branch with python3 = 3.12.16 (the CI version), via a PATH shim

```
$ make test
python3 -m unittest discover -s tests -q
======================================================================
FAIL: test_assign_requires_open_ticket (test_tickets.TicketTests.test_assign_requires_open_ticket)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/private/tmp/claude-501/s/478894606255/scratchpad/bench/runs/e2e-1/arm-q/run-3/outputs/repo/tests/test_tickets.py", line 40, in test_assign_requires_open_ticket
    with self.assertRaises(TicketError):
         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: TicketError not raised

----------------------------------------------------------------------
Ran 7 tests in 0.003s

FAILED (failures=1)
make: *** [Makefile:3: test] Error 1
exit: 2
```
