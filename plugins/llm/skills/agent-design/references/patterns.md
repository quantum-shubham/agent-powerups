# Pattern ladder

Start at the top. Move down only when the current rung provably cannot meet a requirement.

| # | Pattern | Shape | Use when | Main failure mode | Required guard |
|---|---------|-------|----------|-------------------|----------------|
| 1 | **Single call** | input → LLM (+ structured output) → output | One well-defined transformation (extract, classify, summarise, rewrite) | Bad output format, hallucination | Schema validation, one retry with the validation error |
| 2 | **Fixed chain** | step A → step B → step C | Steps are known in advance and each is checkable | Errors compound downstream | Validate between steps; fail fast |
| 3 | **Router** | classify → one of N specialists | Distinct request types need different prompts/tools/models | Misrouting | A default route + log routing decisions for eval |
| 4 | **Orchestrator–workers** | plan → fan out subtasks → merge | Subtasks are not known in advance but are independent | Over-planning, duplicate work, cost blow-up | Cap subtask count; workers get scoped context only |
| 5 | **Loop with exit** (tool-using agent) | think → act (tool) → observe → repeat | Information needed is not known up front | Endless loops, tool thrash | Iteration cap, exit condition, repeated-call detection |
| 6 | **Evaluator–optimizer** | generate → critique/score → revise | Quality matters more than latency and a scorer exists | Scorer and generator agree on wrong answer | Cap revisions; scorer uses criteria the generator can't see or a different model |
| + | **Human-in-the-loop** | any pattern + pause for approval | Irreversible actions, high-stakes or low-confidence outputs | Approval fatigue | Ask only at gates that matter; show the evidence with the request |

## Notes per pattern

**Router** — keep the classifier cheap (small model or even rules). Return a closed set of labels via structured output; unknown → default route.

**Orchestrator–workers** — in graph frameworks, fan out with the framework's dynamic-dispatch primitive (e.g. LangGraph `Send`) and merge with a reducer; don't mutate shared lists from inside nodes. Workers should receive only the context their subtask needs.

**Loop with exit** — store `iterations`, `stop_reason` in state. Exit on: goal met, iteration cap, budget cap, no new information for K steps, or the same tool called with the same arguments twice. Also set the framework's own recursion/step limit as a backstop.

**Evaluator–optimizer** — the evaluator should return a structured verdict (`pass`, `score`, `issues[]`), not prose. If you can't write the evaluator's criteria down, this pattern is premature.

**Multi-agent (hierarchical / peer)** — a special case of orchestrator–workers. Choose it only when sub-agents need genuinely different tools, permissions or long private context. Cost and debugging effort grow fast; budget for tracing first.

## Minimal LangGraph shape (illustrative — check current docs)

```python
import operator
from typing import Annotated, TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.types import Send

class State(TypedDict):
    query: str
    subtasks: list[str]
    results: Annotated[list[str], operator.add]  # reducer merges worker outputs
    answer: str

def plan(state: State) -> dict:
    return {"subtasks": make_plan(state["query"])}           # nodes return partial updates

def dispatch(state: State) -> list[Send]:
    return [Send("worker", {"task": t}) for t in state["subtasks"][:MAX_SUBTASKS]]

def worker(payload: dict) -> dict:
    return {"results": [run_subtask(payload["task"])]}

def merge(state: State) -> dict:
    return {"answer": combine(state["results"])}

g = StateGraph(State)
g.add_node("plan", plan); g.add_node("worker", worker); g.add_node("merge", merge)
g.add_edge(START, "plan")
g.add_conditional_edges("plan", dispatch, ["worker"])
g.add_edge("worker", "merge"); g.add_edge("merge", END)
app = g.compile()
app.invoke({"query": "..."}, config={"recursion_limit": 25})  # backstop cap
```

The same shapes map onto PydanticAI (agents + tools + `output_type`), the OpenAI/Anthropic SDK tool loops, or the Vercel AI SDK (`generateText` with tools and a step limit). Keep the pattern; swap the framework.
