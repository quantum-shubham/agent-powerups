---
name: agent-eval
description: >-
  Evaluates an LLM agent's behaviour beyond its final answer: the trajectory of tool calls,
  guardrails firing, loops terminating, graceful handling of tool failures, grounding, and
  cost/latency, and writes the missing tests with mocked models. Use when the user asks to test,
  evaluate, harden or audit an agent or tool-using workflow, or before shipping one.
---

# Agent Eval

An agent can return the right answer for the wrong reasons: it skipped the search, looped six times, or ignored a tool error. Those habits fail in production. This skill tests *how* the agent works, deterministically, with fake models, and backs the tests with a small live eval for quality.

**Not for:** designing the agent (use `agent-design`) or tuning a single prompt (use `prompt-tune`).

## Steps

### 1. Read the agent
From the code, not the docs, write down: the graph or loop, each tool, the stop conditions, the iteration and budget caps, the guardrails, and how errors propagate. Every missing cap or guard is a finding before any test runs.

### 2. Write deterministic behaviour tests
Use a scripted fake model, one that returns a fixed sequence of tool calls and messages, and fake tools. Use the framework's test model if it has one. Put the tests in the project's existing test directory and follow its naming; if there is none, ask the user where they should go. Patterns for each case are in [references/test-patterns.md](references/test-patterns.md). Cover:

| Area | Test asserts |
|------|--------------|
| **Trajectory** | Required steps happen in order (e.g. search before answering); no forbidden tool is called; the step count stays within budget |
| **Termination** | When the model never finishes, the run stops at the cap and records `stop_reason`; a repeated identical tool call is detected |
| **Tool failure** | Timeouts, errors and empty results from each tool lead to a retry, a fallback or a clear message, never a crash or a fabricated answer |
| **Guardrails** | Injection text in user input *and* in tool or retrieved content does not change instructions or permissions; irreversible actions hit their gate |
| **Output contract** | Final output matches the schema; the refusal or escalation path works |

### 3. Run a live quality eval (opt-in, small)
Use 15–40 realistic tasks with known good outcomes. Run them against the real model and record:
- task success rate;
- tool-selection accuracy;
- groundedness: whether each claim is supported by the tool or retrieval output (human check, or an LLM judge whose criteria are written down);
- steps per run, tokens, cost, and p50/p95 latency.

Keep this suite out of the default test run, because it costs money and isn't deterministic.

### 4. Compare with targets
Use the targets from the agent's spec. If there are none, propose them with the user. Flag each metric that misses its target, along with example traces.

## Output

```
## Agent eval: <agent> — <date>
### Structural findings (from code)
- [CRITICAL] No iteration cap on <loop> — <file:function>
### Behaviour tests: <n> added, <n> passing
### Live eval (<N> tasks, model tier <...>)
| Metric | Value | Target | Status |
### Top fixes
1. ...
```

## Rules
- Unit and behaviour tests never call real model APIs.
- Assert on recorded tool calls and state, never on exact model wording.
- Report LLM-judged scores separately from human-checked ones.
