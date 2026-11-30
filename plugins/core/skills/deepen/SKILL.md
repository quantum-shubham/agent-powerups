---
name: deepen
description: >-
  Finds places where many thin, chatty modules should become fewer deep ones (more behaviour
  behind a smaller interface) and works through the redesign with the user. Use when the user
  asks to improve architecture, find refactoring opportunities, make code easier to test, or
  says the codebase is "hard to change".
---

# Deepen

Code is easy to change when each important idea lives behind one small, stable interface. This skill looks for the opposite: concepts spread across thin pass-through layers. It proposes merging them into deeper modules that can be tested at their edge.

**Not for:** finding a specific bug (use `debug`), or reviewing a diff (use `deep-review`).

## Vocabulary
Use these meanings consistently throughout:
- **Module:** any unit with an inside and an outside, such as a function, class, file, package or service.
- **Interface:** everything a caller has to know to use a module correctly: its inputs, outputs, errors, ordering rules and configuration.
- **Depth:** how much a module does compared with how much its interface asks of the caller. Deep means a lot of behaviour behind little interface. Shallow means the interface is nearly as complex as the code behind it.
- **Seam:** a place where behaviour can be swapped without editing the code around it.
- **Adapter:** one concrete implementation that plugs into a seam.

Two tests apply everywhere:
- **Deletion test:** imagine inlining the module into its callers. If nothing gets harder, it was a pass-through. If the same complexity would reappear in several callers, it was doing real work.
- **Two-adapter test:** a seam with only one implementation is speculative. Add one only when two implementations are actually needed, and production plus tests counts as two.

## Steps

### 1. Explore
Read any glossary and decision docs first. Then trace two or three real features from their entry point down. Note where:
- understanding one concept means jumping across many small files
- interfaces are almost as big as the code behind them
- helpers were pulled out only to be tested, while the bugs live in how they are called
- modules reach into each other's internals
- code can't be tested without mocking things you own

### 2. Present candidates
For each candidate, give a numbered entry with:
- **Files:** the modules involved
- **Friction:** what is hard today, with a concrete example
- **Proposal:** what would merge or move, in plain words
- **Payoff:** what gets simpler for callers, for maintainers, and for tests

If a candidate contradicts a recorded decision, say so. Don't design interfaces yet. Ask which candidate the user wants to explore.

### 3. Design together
For the chosen candidate, work through these points one question at a time:
- what the deep module owns
- what its interface is
- where its seams are, and which dependencies sit behind them

Classify each dependency:
- **pure in-process code:** needs no seam
- **local stand-in available**, such as an in-memory database: test with the stand-in
- **your own remote service:** needs a seam with two adapters
- **a third-party service:** needs a seam, mocked in tests

If the user wants alternatives and your environment supports sub-agents, ask several of them in parallel to sketch the interface under different constraints, such as the smallest interface, the most common caller, or the easiest to test. Then compare the sketches and recommend one.

### 4. Plan the tests
Tests move to the new interface. Old tests of the internal shallow pieces get deleted, not kept alongside the new ones. A test should survive any rewrite of the module's internals.

## Output
A numbered list of candidates, then a design note for the chosen one. The note covers the interface, what it hides, the seams and their adapters, the test plan, and the migration steps in order.

## Rules
- Never refactor before the user picks a candidate.
- When a candidate is rejected for a lasting reason, offer to record that reason, so the candidate isn't proposed again.
