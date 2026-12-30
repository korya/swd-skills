# Design: one command for the local checks

Status: draft, not built.

## Problem

A new contributor has to find the test command by reading the test files. The README
does not say how to run the tests.

## Proposal

Add a `Makefile` at the repo root with two targets.

- `make test` runs `python3 -m unittest discover tests -v`, the command the suite uses
  today.
- `make check` runs `python3 -m compileall -q app tests` and then `make test`.

`CLAUDE.md` already asks agents to run `make test` before every commit, so the new target
makes that rule work as written.

## Scope

The suite has three test files today. Nothing in `app/` changes.

## Tests

Run `make test` and `make check` once on the branch and confirm that both exit 0.
