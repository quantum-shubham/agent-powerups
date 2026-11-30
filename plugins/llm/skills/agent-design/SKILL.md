---
name: agent-design
description: >-
  Designs an LLM agent or multi-step AI workflow before any code is written: requirements,
  the simplest pattern that works, state schema, nodes with failure modes, guardrails,
  observability, eval targets and build order, saved as a spec with a diagram. Use when the
  user wants to build an agent, chatbot, AI pipeline, tool-using assistant or multi-agent
  system, or asks "how should I architect this AI feature".
---

# Agent Design

Most failed agents are over-built: a loop where one call would do, five agents where one router would do. This skill starts from the smallest design that meets the requirements. It adds autonomy only where a concrete requirement pays for it, and it writes down how each part fails before anyone writes the part.

**Not for:** model choice, caching and cost budgets on their own (use the `llm-architect` agent, or `llm-cost`); testing or improving an existing agent (use `agent-eval`, then `prompt-tune`).

## Steps

### 1. Pin the requirements
Get concrete answers. Infer what you can from the codebase and the conversation, and ask only for the rest, one question at a time, each with your suggested answer:

- **Job:** 2–3 real input → output examples. Include one the agent should refuse or escalate.
- **Caller:** a person in a UI, an API client, another agent, or a schedule. Is the caller trusted?
- **Tools and data:** what it reads, what it writes, and which actions are irreversible.
- **Budgets:** latency (p95), cost per run, and the acceptable error rate.
- **Stakes:** what a wrong answer costs. This decides how much human review the design needs.

Done when: every item has an answer, or is listed under *Open questions* with an explicit assumption.

### 2. Choose the least autonomous pattern that works
Go down the ladder in [references/patterns.md](references/patterns.md) and stop at the first rung that meets the requirements: single call → fixed chain → router → orchestrator-workers → loop with exit → evaluator-optimizer, adding human-in-the-loop wherever stakes demand it. For each rung you skip, write one sentence on why the simpler one fails. Read the current docs of the chosen framework, because agent framework APIs change often; do not rely on memory.

### 3. Draw the graph
Write a mermaid diagram. Every node and edge appears in it, including error edges, the loop exit and the human escalation path. A loop without a visible exit edge is a design bug.

### 4. Define state and nodes
- **State schema:** typed (a TypedDict, a Pydantic model or a TS type). Include an iteration counter, the reason for stopping, an error slot, and the trace id.
- **Node table:** for each node, give purpose, inputs, outputs, tools, the model tier it needs (small/fast, mid, frontier), timeout, *what happens when it fails*, and whether it is safe to retry.

### 5. Place guardrails at trust boundaries
List every point where untrusted content enters the system: user input, retrieved documents, tool results, web pages, and other agents' output. Then list every point where output leaves it: shown to a user, written to a store, or executed. For each one, decide:
- Validation (schema, length, allow-lists).
- Prompt-injection posture. Content that comes in from outside is data and never instructions. It cannot widen tool permissions.
- The action gate. Irreversible or external actions need confirmation or a policy check.
- What the user sees when a guard fires.

### 6. Define observability and evals
- **Per run:** trace id, path taken, tokens, cost estimate, latency per node, and stop reason.
- **Eval targets with numbers:** task success rate, tool-selection accuracy, groundedness, p95 latency, cost per run, and escalation rate. Name the eval set: where it comes from and how many cases it has.

### 7. Order the build
Build so that each step is runnable and testable:
1. Graph skeleton with stub nodes (no LLM calls).
2. Trust-boundary guards.
3. Real nodes, one at a time, each with a mocked-LLM test.
4. Tracing.
5. The eval harness, run against the targets above.

## Output

Save the spec to `docs/agent-specs/<name>.md` with these sections: *Requirements, Pattern (and rejected simpler options), Diagram, State, Nodes, Guardrails, Observability, Eval targets, Build order, Open questions*. Then show the user the diagram and the open questions, and iterate until they approve the spec.

## Rules
- Every loop has a hard cap and a defined way to stop, and the stop reason is recorded in state.
- Every irreversible action has a gate. Retrieved or tool-returned text never changes what the agent is allowed to do.
- Model, temperature and limits come from config, never from inline literals.
- Don't add a second agent until one agent with better tools has been shown to fall short.
