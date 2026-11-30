---
name: spike
description: >-
  Builds deliberately throwaway code to answer one design question fast, either a pure logic
  core with a tiny terminal driver or several structurally different UI variants behind a
  switcher, then records the answer. Use when the user says "prototype", "spike", "mock this up",
  "try it out", or is unsure whether a model or layout will work.
---

# Spike

A spike is an experiment, not an early draft of the product. It exists to answer one question, and it is finished when that question is answered. Its shape follows from the question being asked.

**Not for:** production features (use `test-first`), or comparing options on paper (use `brainstorm`).

## Steps

### 1. Write the question down
Put it in one sentence at the top of the spike's main file, for example: "Can an order be partially refunded without breaking the inventory count?" If you can't phrase it as a question, it isn't a spike.

### 2. Choose the branch
- **Logic:** the question is about state, rules or data flow. Go to step 3a.
- **UI:** the question is about layout, hierarchy or interaction. Go to step 3b.

If it's unclear, match whatever kind of code the question is about.

### 3a. Logic spike
1. Put the logic in a small, pure module: plain data in, plain data out, such as a reducer, a state machine or pure functions. This part might be kept later.
2. Wrap it in a throwaway terminal driver. It reads a keypress or a command, applies the action, clears the screen and prints the full state. Show the available keys at the bottom.
3. Keep state in memory only, with no database and no network.

### 3b. UI spike
1. Build 3 variants by default, and at most 5. They must differ in *structure* (layout, information order, navigation), not just in colour or copy.
2. Put them on one route, behind a `?variant=` switcher with previous and next controls. The arrow keys should also switch variants, except while a text field has focus.
3. Use the project's existing components and styles, and embed the spike in a real page when possible, since real context exposes real problems.
4. Keep the switcher out of production builds.

### 4. Make it runnable with one command
Use the project's existing task runner, then print the command for the user.

### 5. Answer, then dispose
Once the user has tried the spike:
1. Record the answer in one or two lines. Put it in the decision log or the spec if one exists; otherwise write it to a short `NOTES.md`, or give it to the user for their commit message. This skill never commits.
2. Delete the spike, or move the pure logic module into production code and rewrite everything else properly.

## Rules
- Name spike files so they're obviously temporary, for example `spike_*`, or a `spikes/` folder.
- Don't write tests, abstractions or polish for a spike.
- Never promote a spike to production unchanged.
