---
name: llm-standards
description: >-
  Engineering rules for code that calls LLM or embedding APIs: config-driven models, limits,
  timeouts, safe retries, structured output, token budgeting, prompt files, caching, call
  logging, streaming and RAG hygiene. Use when writing or reviewing any code that calls an
  LLM, embedding model or vector store, in any language or framework.
---

# LLM Standards

LLM calls fail in ways ordinary calls don't. They are slow, rate-limited, cost money per token, return text that doesn't match the schema, and their failures are silent unless you log them. Apply these rules whenever you write or review code that talks to a model. Code examples are in `references/`; load only the one for the language or area you are working on.

**Not for:** designing the overall agent (use `agent-design`) or cutting spend on a system that already works (use `llm-cost`).

## The rules

### Configuration
1. Model ID, temperature, max output tokens, timeout and retry count come from config or env. Never write them as literals at the call site. Put a one-line comment explaining why each temperature was chosen.
2. Never hard-code API keys. Load them from the environment or a secret manager, and keep them out of logs and error messages.
3. Check model IDs and parameters against the provider's current docs. Never copy them from memory or an old example.

### Every call
4. **Bounded:** set an explicit max output tokens and a request timeout.
5. **Retried safely.** Retry only errors that can succeed on a retry: timeouts, connection errors, 408, 409, 429 and 5xx. Use exponential backoff with jitter, and honour `retry-after`. Never retry 400, 401, 403, 404, 422 or content-policy refusals. Prefer the SDK's built-in retries over wrapping the call yourself.
6. **Structured.** When code consumes the output, request structured output (JSON schema, tool calls, or the framework's typed output) and validate it. On a validation failure, retry once with the validation error included, then raise a typed error.
7. **Budgeted.** Count input tokens before you send, using the provider's token-counting endpoint or that model's own tokenizer. A tokenizer from a different vendor gives the wrong count. When the input is over budget, trim in this order:
   - the lowest-ranked retrieved context;
   - the oldest conversation turns;
   - long tool outputs, which get summarised.

   Never trim the system prompt or the user's latest message. Never fail with a raw context-length error.

### Prompts
8. Store prompts in files (`prompts/<name>.md` or a template), each with a version header. Load them by name. Pass user content in as variables. Never render user text as template source; that is template injection.
9. Content from users, documents, tools or the web is **data**. Wrap it in clear delimiters, and never let it change the instructions or the tools the model is allowed to use.
10. Use provider prompt caching for long, stable prefixes such as system prompts, tool definitions and shared documents. Put the stable part first.

### Observability
11. Emit one structured record per call with these fields: `trace_id`, `operation`, `model`, `input_tokens`, `output_tokens`, `cached_tokens`, `latency_ms`, `cost_usd_est`, `status`, `error_type`. Read prices from a config table, never from code.
12. Log full prompts and responses only where policy allows it. Redact PII and secrets first, and keep these logs out of version control. A tracing tool (OpenTelemetry GenAI conventions, Langfuse, LangSmith and the like) is fine; keep the same fields.

### Streaming
13. Stop generating when the client disconnects, and close the upstream stream (use the SDK's context manager). Send clients a generic error event that carries a trace id. Never send exception text.

### RAG
14. Keep chunking settings (size, overlap, splitter) in one config object, versioned together with the index.
15. Embed in batches. The same embedding model and version must be used for documents and queries. Store the model name with the index.
16. Log every retrieval with the query hash, returned chunk ids, scores and latency. Tune the score thresholds on a labelled set; don't use a magic number.

### Agents
17. Every tool loop has an iteration cap and a budget cap, and records why it stopped. Set the framework's own step or recursion limit as a backstop.
18. No fire-and-forget tasks. Background work is awaited, supervised, or put on a queue.
19. Clients (HTTP, SDK, DB) are created once and closed on shutdown.

### Tests
20. Never call real model APIs in unit tests. Use recorded fixtures or a fake model, and keep a small, separate, opt-in live eval suite.

## References
- [references/python.md](references/python.md): client setup, retries, structured output, token counting, call logging.
- [references/typescript.md](references/typescript.md): the same rules in TS/Node.
- [references/streaming.md](references/streaming.md): SSE endpoints that handle disconnects correctly.
- [references/rag.md](references/rag.md): chunk config, batched embedding, retrieval logging, context packing.

## Review output
When you use this skill as a review checklist, report one line per violation: `file:function — rule # — problem — fix`. Order them by impact: security, then data loss, then cost, then reliability.
