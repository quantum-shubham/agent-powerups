---
name: test-first
description: >-
  Builds a feature or fix through red-green-refactor, one behaviour at a time, with tests that
  exercise public interfaces and mock only true system boundaries. Use when the user asks for
  TDD, "test first", "red-green-refactor", or when changing logic that must not regress.
---

# Test First

A test written just before the code it covers captures behaviour you actually need. Tests written in bulk up front capture guesses. This skill grows a feature one observed behaviour at a time, so every test has failed once for the right reason.

**Not for:** finding the cause of an existing bug (use `debug`, which ends with a regression test), or throwaway exploration (use `spike`).

## Steps

### 1. Find the test setup
Work out how this project runs tests from its own files, and don't assume a stack:
- `package.json` scripts (vitest, jest, node --test)
- `pyproject.toml` or `pytest.ini` (pytest)
- `go.mod` (go test), `Cargo.toml` (cargo test)
- `Makefile` or `justfile` targets
- existing test folders and their naming patterns

Run the current suite once, and note anything already failing. Those failures are not yours to fix silently.

### 2. Plan the behaviours
With the user, agree on:
- the public interface: what callers will call, and what they get back
- an ordered list of behaviours, from the simplest happy path out to the edge and error cases

Prefer one interface that hides a lot of logic over several small ones that leak it.

### 3. Loop, one behaviour per pass
For each behaviour, in order:
1. **Red:** write one test for this behaviour only, through the public interface. Run it, and confirm it fails *for the expected reason*. A typo or import error is not a real red.
2. **Green:** write the least code that makes it pass. Don't build anything for the next test yet.
3. Run the whole related suite to make sure nothing else broke.

Never write two failing tests at once.

### 4. Refactor on green
Once the tests pass, remove duplication, improve names and move complexity behind the interface. Run the tests after every step. If a test fails while refactoring, undo the step, rather than writing more code to fix it.

## What makes a good test
- It reads like a statement about behaviour: "rejects an expired token", not "calls validate()".
- It uses only the public interface, and survives internal rewrites.
- It mocks only at the system boundary: network APIs, paid or slow external services, the clock, randomness. Use a real or in-memory database when that's practical.
- If you need to mock a module you own, the design is wrong. Change the interface instead.

## Output
After each pass, report one line: `behaviour → red (reason) → green → suite OK`. At the end, list the behaviours covered and the ones deliberately left out.

## Rules
- Never write code before its test, and never refactor while a test is red.
- Never weaken or delete an assertion to get to green.
