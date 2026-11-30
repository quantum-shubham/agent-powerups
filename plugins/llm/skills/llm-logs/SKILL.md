---
name: llm-logs
description: >-
  Analyses LLM call and trace logs to find failures, slow calls, cost spikes, wasted tokens and
  ungrounded answers, and compares a time window against a previous one to catch regressions.
  Use when the user asks what is going wrong with their LLM app, wants a health report, sees
  errors or latency spikes, or says "check the LLM logs".
---

# LLM Logs

Logs answer questions only when you ask them specific ones. This skill turns a pile of call records into a short list of problems. Each problem carries counts, examples and a likely cause, and the report is compared with the previous period, so you can see what got *worse* and not only what is bad.

**Not for:** cost-reduction design (use `llm-cost`) or retrieval-quality tuning (use `rag-tune`).

## Steps

### 1. Locate and normalise
Find the logs. They may be local JSON or JSONL files (for example `logs/llm/`), a tracing tool's export (OpenTelemetry, Langfuse, LangSmith or similar), or provider usage exports. Map each record onto these fields: `ts, trace_id, operation, model, input_tokens, output_tokens, latency_ms, cost_usd_est, status, error_type`. Report any field that is missing; don't silently treat it as zero.

Pick two windows: **current** (default: the last 24 hours, or the latest N records) and **baseline** (the window before it, of the same length). Write a small throwaway script for the aggregation. Reading thousands of records by eye is not analysis.

### 2. Compute the health table
For each operation and model, in both windows, compute: calls, error rate, latency p50/p95/p99, input and output tokens p50/p95, cost total and cost per call, and cached-token share.

### 3. Hunt the problems
- **Failures:** group them by `error_type`. Separate the retryable kind (rate limits, timeouts, 5xx) from the bug kind (validation, 4xx, schema failures). Pull 2–3 example trace ids for each group.
- **Latency:** compare the p95 outliers with input size. Is the slowness caused by tokens, by the model, or by the network or retries?
- **Waste:** look for calls where the output hits the max-tokens limit (truncation), and for huge inputs with tiny outputs. Also look for duplicate identical requests and failed calls that were still charged.
- **Regression:** flag any metric that moved by more than 20% against the baseline, or any new `error_type`.
- **Grounding spot-check** (only when the prompts and responses are logged): sample 5–10 answers from RAG or tool-using operations. For each one, check whether its claims appear in the retrieved context or the tool results. Report the share that is unsupported, as a sample, not a verdict.

### 4. Explain likely causes
Tie each problem to a cause you can check, such as a prompt version change, a model change, a deploy time, traffic growth, or provider incidents. Correlate with timestamps, and say whether each cause is confirmed or only suspected.

## Output

```
## LLM health — <current window> vs <baseline window>
Records: N (current), M (baseline). Missing fields: <list or none>
| Operation | Model | Calls | Err% | p95 ms | $/call | Δ vs baseline |
...
### Problems (most severe first)
1. [CRITICAL|WARN] <what> — <count/share> — examples: <trace ids> — likely cause: <...> (confirmed|suspected) — fix: <...>
### Grounding sample
k/n sampled answers had unsupported claims — examples: <trace ids>
```

## Rules
- Quote numbers and trace ids. Don't write vague prose like "some calls seem slow".
- Never paste raw prompts or responses that contain personal data or secrets into the report.
- Delete the throwaway analysis script, or offer to keep it as `scripts/llm_health.*` if the user wants to run it again.
