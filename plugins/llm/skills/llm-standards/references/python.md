# Python patterns

Illustrative, not pinned. SDK method names change — confirm against the provider's current docs before copying.

## Config

```python
from pydantic_settings import BaseSettings

class LLMSettings(BaseSettings):
    model: str                    # set via env, e.g. LLM_MODEL
    temperature: float = 0.0      # 0 = deterministic extraction; raise only for creative tasks
    max_output_tokens: int = 1024
    timeout_s: float = 60
    max_retries: int = 3
    input_token_budget: int = 100_000

    model_config = {"env_prefix": "LLM_"}
```

## Client with built-in retries and timeout

```python
from anthropic import AsyncAnthropic      # or: from openai import AsyncOpenAI

settings = LLMSettings()
# Official SDKs retry connection errors, 408/409/429 and 5xx with backoff; 4xx client errors are not retried.
client = AsyncAnthropic(timeout=settings.timeout_s, max_retries=settings.max_retries)
```

Create the client once (app startup) and close it on shutdown (`await client.close()`).

## Token counting — use the right tokenizer

```python
async def count_input_tokens(system: str, messages: list[dict]) -> int:
    # Anthropic: server-side count for the exact model
    resp = await client.messages.count_tokens(model=settings.model, system=system, messages=messages)
    return resp.input_tokens

# OpenAI models: tiktoken with the model's own encoding
#   enc = tiktoken.encoding_for_model(model)          # raises KeyError for unknown models
# Gemini: client.models.count_tokens(model=..., contents=...).total_tokens
# Local / open-weight models: the model's own tokenizer (e.g. transformers AutoTokenizer)
# Unknown provider: estimate len(text) / 3 and keep a 20% margin — never trust a different vendor's tokenizer.
```

## Structured output with one corrective retry

```python
from pydantic import BaseModel, ValidationError

class Invoice(BaseModel):
    vendor: str
    total: float
    currency: str

class LLMOutputError(Exception): ...

async def extract_invoice(text: str) -> Invoice:
    prompt = load_prompt("extract_invoice", document=text)       # prompts/extract_invoice.md
    schema = Invoice.model_json_schema()
    raw = await call_model(prompt, operation="extract_invoice", schema=schema)
    try:
        return Invoice.model_validate_json(raw)
    except ValidationError as err:
        raw = await call_model(prompt + f"\n\nYour last answer was invalid: {err}. Return valid JSON only.",
                               operation="extract_invoice_retry", schema=schema)
        try:
            return Invoice.model_validate_json(raw)
        except ValidationError as err2:
            raise LLMOutputError("invoice extraction failed validation twice") from err2
```

Frameworks such as PydanticAI (`output_type=Invoice`) or provider structured-output modes do this for you — prefer them.

## Prompt loading (no template injection)

```python
from pathlib import Path
from jinja2 import Environment, FileSystemLoader, StrictUndefined

_env = Environment(loader=FileSystemLoader("prompts"), undefined=StrictUndefined, autoescape=False)

def load_prompt(name: str, **variables: str) -> str:
    # User text is only ever a variable value, never part of the template source.
    # Jinja `{# ... #}` comments (e.g. a version header) are dropped at render time and never reach the model.
    return _env.get_template(f"{name}.md").render(**variables)
```

## One log record per call

```python
import json, logging, time, uuid
log = logging.getLogger("llm")

async def call_model(prompt: str, *, operation: str, schema: dict | None = None,
                     trace_id: str | None = None) -> str:
    trace_id = trace_id or uuid.uuid4().hex
    start = time.perf_counter()
    status, error_type, usage = "ok", None, None
    # Structured output: map the JSON schema onto the provider's mechanism (here, one forced tool call).
    # Other providers use their own structured-output / response-format parameter instead.
    extra = {} if schema is None else {
        "tools": [{"name": "emit", "description": "Return the result.", "input_schema": schema}],
        "tool_choice": {"type": "tool", "name": "emit"},
    }
    try:
        resp = await client.messages.create(
            model=settings.model, max_tokens=settings.max_output_tokens,
            temperature=settings.temperature, messages=[{"role": "user", "content": prompt}], **extra)
        usage = resp.usage
        if schema is not None:
            return json.dumps(next(b.input for b in resp.content if b.type == "tool_use"))
        return "".join(b.text for b in resp.content if b.type == "text")
    except Exception as exc:
        status, error_type = "error", type(exc).__name__
        raise
    finally:
        log.info("llm_call", extra={"fields": {
            "trace_id": trace_id, "operation": operation, "model": settings.model,
            "input_tokens": getattr(usage, "input_tokens", None),
            "output_tokens": getattr(usage, "output_tokens", None),
            "cached_tokens": getattr(usage, "cache_read_input_tokens", None),
            "latency_ms": round((time.perf_counter() - start) * 1000),
            "cost_usd_est": estimate_cost(settings.model, usage),   # prices from a config file
            "status": status, "error_type": error_type,
        }})
```

`estimate_cost` reads a price table (`config/llm_prices.yaml`) you refresh from the provider's pricing page; return `None` for unknown models rather than guessing.

## Background work

```python
import asyncio

async with asyncio.TaskGroup() as tg:          # Python 3.11+: failures propagate, nothing is orphaned
    for doc in batch:
        tg.create_task(process(doc))
```
