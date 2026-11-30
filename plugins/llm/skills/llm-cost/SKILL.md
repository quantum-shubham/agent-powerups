---
name: llm-cost
description: >-
  Audits an LLM application's spend, or designs a new pipeline to be cost-efficient: finds every
  model call, measures real usage, and proposes model-tier routing, caching, batching and output
  caps with a savings estimate whose assumptions are stated. Use when the user asks to cut LLM or
  token costs, says the bill is too high, wants a cost budget, or is choosing models per task.
---

# LLM Cost

Spend is concentrated. A few call sites usually account for most of the bill, and the biggest wins tend to be boring: a cheaper tier for easy tasks, caching a stable prefix, and not paying for tokens nobody uses. This skill finds where the money goes before it proposes anything. Every saving it estimates comes with the arithmetic behind it.

**Not for:** debugging failures or quality problems (use `llm-logs`); designing the agent itself (use `agent-design`).

## Steps

### 1. Inventory the call sites
Search the codebase for model and embedding calls. Look for SDK clients, framework invoke or run calls, and HTTP calls to provider endpoints. For each site, record: file and function, the operation it serves, the model (as it comes from config), max output tokens, whether it streams, whether prompt caching is used, and how often it runs (per request, per document, or on a cron schedule).

### 2. Measure actual usage
Prefer real data. Sources, in order of preference:
1. Call logs or traces: aggregate them by operation and by model.
2. The provider's usage dashboard or export.
3. A short instrumented run.

For each operation, compute: calls per day, mean and p95 input tokens, output tokens, the cached-token share, and cost per call.

**Look up current prices** on the provider's pricing page while you are doing this. Write down the date and the source; prices and model names change often, so never use remembered numbers. If there is no data at all, say so, and estimate from the prompt sizes in code with explicit assumptions.

Done when: you have a table ranking operations by daily cost, and the top 3 are identified.

### 3. Find savings, biggest first
For each of the top operations, check these levers in order:

| Lever | Check | Typical evidence |
|-------|-------|------------------|
| **Right-size the model** | Is this an easy task (classify, extract, route, short rewrite) on a frontier model? | Run a 20–50 case side-by-side on a smaller tier; keep it only if the quality gate holds |
| **Provider prompt caching** | Is there a long, stable prefix (system prompt, tool definitions, documents)? | Cached-token share near 0 while the prefix is large |
| **Response cache** | Do identical requests repeat? Then use an exact-match cache keyed on (model, prompt hash, params). Use a semantic cache only when a near-duplicate answer is acceptable. | Duplicate rate measured from the logs |
| **Trim input** | Retrieval context or history that is larger than needed, or verbose instructions | Input tokens far above what the task needs |
| **Cap output** | A max-tokens value far above the actual output; an output schema asking for prose that nobody reads | Output p95 ≪ max_tokens |
| **Batch** | Offline or bulk work sent through the real-time API | The provider has a cheaper batch API |
| **Avoid the call** | Work that rules, regex or a cached lookup could do | A deterministic pattern appears in the inputs |
| **Embeddings** | Re-embedding unchanged documents; one request per text | Embedding calls ≫ new documents |

### 4. Gate quality
A cheaper path ships only if it passes a quality check you defined before running it, such as "accuracy within 2 points on the eval set" or "zero schema failures in 50 cases". Report the result, including when it failed.

### 5. Design mode (new pipelines)
When the system doesn't exist yet:
1. For each task, write the routing table: model tier, max output tokens, cache policy, and budget per call.
2. Read model IDs from config, keyed by tier (`small`, `mid`, `frontier`), so a model swap is a config change.
3. Add per-operation cost logging and an alert for daily spend above budget.

## Output

```
## LLM cost report — <date>   (prices from <source>, checked <date>)
| Operation | Model | Calls/day | In tok p50 | Out tok p50 | $/call | $/day | Share |
...
### Opportunities (ranked by $/month saved)
1. <lever> on <operation> — saves ~$X/mo — assumption: <...> — quality gate: <...> — effort: S/M/L
### Not recommended
- <lever> — why (quality risk, low volume, ...)
```

## Rules
- Every number shows its source (logs, dashboard or estimate) and its assumptions. Never invent prices or volumes.
- Quality gates come before savings. No downgrade ships on vibes.
- Tiers and prices live in config files, not code.
