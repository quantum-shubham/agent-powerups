# TypeScript patterns

Illustrative, not pinned. Check the current SDK docs before copying method names.

## Config

```ts
import { z } from "zod";

export const llmConfig = z.object({
  LLM_MODEL: z.string(),
  LLM_TEMPERATURE: z.coerce.number().default(0),          // 0 for extraction; raise only for creative tasks
  LLM_MAX_OUTPUT_TOKENS: z.coerce.number().default(1024),
  LLM_TIMEOUT_MS: z.coerce.number().default(60_000),
  LLM_MAX_RETRIES: z.coerce.number().default(3),
}).parse(process.env);
```

## Client

```ts
import Anthropic from "@anthropic-ai/sdk";               // or: import OpenAI from "openai"

// Official SDKs retry connection errors, 408/409/429 and 5xx with backoff.
export const client = new Anthropic({
  timeout: llmConfig.LLM_TIMEOUT_MS,
  maxRetries: llmConfig.LLM_MAX_RETRIES,
});
```

## Structured output with validation

```ts
const Invoice = z.object({ vendor: z.string(), total: z.number(), currency: z.string() });

// Non-JSON output is the most common failure, so it must reach the retry path too.
function parseInvoice(raw: string) {
  try {
    return Invoice.safeParse(JSON.parse(raw));
  } catch (e) {
    return { success: false as const, error: { message: `not valid JSON: ${(e as Error).message}` } };
  }
}

export async function extractInvoice(text: string) {
  const prompt = await loadPrompt("extract_invoice", { document: text });
  const first = parseInvoice(await callModel(prompt, "extract_invoice"));
  if (first.success) return first.data;
  const retry = await callModel(`${prompt}\n\nPrevious answer invalid: ${first.error.message}. Return JSON only.`, "extract_invoice_retry");
  return Invoice.parse(JSON.parse(retry));                // throws on second failure (SyntaxError or ZodError)
}
```

Higher-level SDKs (for example the Vercel AI SDK) have a structured-output API that takes a Zod schema and enforces it for you. Its function names have changed between major versions, so check the SDK's current docs for the structured-output call instead of copying a name from here.

## Token counting

- Anthropic: `await client.messages.countTokens({ model, system, messages })` → `input_tokens`.
- OpenAI: a tiktoken port (`js-tiktoken`) with the model's encoding.
- Gemini: `ai.models.countTokens({ model, contents })`.
- Unknown: `Math.ceil(text.length / 3)` plus a 20% margin.

## One log record per call

```ts
export async function callModel(prompt: string, operation: string, traceId = crypto.randomUUID()) {
  const start = performance.now();
  let status = "ok", errorType: string | null = null, usage: Anthropic.Usage | undefined;
  try {
    const res = await client.messages.create({
      model: llmConfig.LLM_MODEL,
      max_tokens: llmConfig.LLM_MAX_OUTPUT_TOKENS,
      temperature: llmConfig.LLM_TEMPERATURE,
      messages: [{ role: "user", content: prompt }],
    });
    usage = res.usage;
    return res.content.flatMap((b) => (b.type === "text" ? [b.text] : [])).join("");
  } catch (err) {
    status = "error"; errorType = (err as any)?.constructor?.name ?? "Error";   // SDK error classes often keep .name = "Error"
    throw err;
  } finally {
    logger.info({
      event: "llm_call", traceId, operation, model: llmConfig.LLM_MODEL,
      inputTokens: usage?.input_tokens, outputTokens: usage?.output_tokens,
      cachedTokens: usage?.cache_read_input_tokens,
      latencyMs: Math.round(performance.now() - start),
      costUsdEst: estimateCost(llmConfig.LLM_MODEL, usage),   // prices from config, not code
      status, errorType,
    });
  }
}
```

## Agent loops

With the Vercel AI SDK, bound tool loops with its step-limit option (`stopWhen: stepCountIs(n)` in recent versions, `maxSteps` in older ones). With raw SDK loops, keep your own counter and stop reason.
