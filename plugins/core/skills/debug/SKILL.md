---
name: debug
description: >-
  Finds the root cause of a bug by first building a fast, repeatable pass/fail signal, then
  testing ranked hypotheses against it one at a time. Use when something is broken, a test
  fails, behaviour is wrong or flaky, or the user says "debug", "why is this failing", or
  "it worked yesterday".
---

# Debug

Most debugging time is lost to guessing without a signal. This skill does the reverse: first get a command that says *broken* or *fixed* in seconds, then let evidence choose between hypotheses. Once that signal exists, the rest is bookkeeping.

**Not for:** designing new behaviour (use `brainstorm`) or a slow system with no bug (use `deep-review`, or `llm-logs` for LLM apps).

## Steps

### 1. Build the signal
Pick the cheapest option that reproduces the reported symptom. Use the first that succeeds:

1. An existing failing test, run on its own.
2. A new minimal failing test at the nearest public interface.
3. A one-line command: an HTTP call, a CLI invocation, or a REPL snippet.
4. A throwaway `repro` script that imports the broken code directly.
5. A tagged log line (`[dbg-<4 random chars>]`) plus a grep, for code you can't call directly.
6. For "it used to work": bisect between a known-bad and a known-good commit. Bisect checks out old commits, so first make sure `git status --short` is empty (or run it in a separate `git worktree`). Then run `git bisect start <bad> <good>`, `git bisect run <signal-command>`, note the first bad commit, and **always** finish with `git bisect reset` to return to the original branch, even if the run failed.
7. For flaky bugs: loop the signal N times, or feed it random inputs until it fails, and record the failure rate.

Done when: running one command shows the failure, and you have checked that the output matches what the user reported, not a nearby, different failure.

### 2. Rank hypotheses
Before you change anything, write 3–5 falsifiable hypotheses. Each one needs:
- **Claim:** what is wrong, specifically.
- **Prediction:** what you would observe if the claim is true.
- **Kill test:** the cheapest observation that would rule it out.

Order them by *likelihood × cheapness to test*. If the user is around, show them the list. It costs nothing, and they often know which one it is.

### 3. Test one variable at a time
For the top hypothesis, add the smallest probe that tests its prediction: a tagged log, an assert, or a breakpoint. Write down what you expect, run the signal, and compare the result with your expectation. Update the ranking, then go again. Never change two things between runs.

### 4. Fix at the root
1. If the signal from step 1 is already a failing test at a public interface, it is your regression test. Otherwise write one first, and watch it fail for the right reason.
2. Make the smallest change that fixes the cause, not the symptom. If the faulty logic is shared, fix it once where it lives, after checking every caller.
3. Run the regression test, then the original signal, then the surrounding test suite.

If there is no clean place to put a regression test, that is an architecture finding. Note it for the `deepen` skill.

### 5. Clean up and close
- Remove every `[dbg-…]` probe. Grep for the tag, and confirm that zero matches remain.
- Delete throwaway repro scripts, unless they are worth keeping as tests.
- Answer in one line: *what would have caught this earlier?* That could be a missing test, missing validation at a boundary, or a misleading name or doc. Fix it if it's small; otherwise list it.

## Output

```
Root cause: <one sentence, with file and function>
Signal:     <the command that proves it>   before: FAIL   after: PASS
Fix:        <what changed and why it is the cause, not a symptom>
Guard:      <regression test name>
Prevention: <what would have caught it earlier>
```

## Rules
- No fix without a signal. If you truly can't build one, say so, and say what evidence you are relying on instead.
- Hypotheses are written down before probes are added. Probes are removed before you finish.
- Don't suppress errors, loosen assertions, or add retries to make a symptom disappear.
