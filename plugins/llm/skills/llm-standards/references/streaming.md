# Streaming endpoints

Goals: stop paying for tokens nobody reads, never leak internals, always tell the client how the stream ended.

## FastAPI (SSE)

```python
import json, logging, uuid
from fastapi import FastAPI, Request
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

log = logging.getLogger("api")
app = FastAPI()

class ChatRequest(BaseModel):
    message: str

def sse(payload: dict) -> str:
    return f"data: {json.dumps(payload)}\n\n"

@app.post("/chat/stream")
async def chat_stream(body: ChatRequest, request: Request) -> StreamingResponse:
    # `request` (Starlette Request) is what knows about disconnects — not the Pydantic body.
    trace_id = uuid.uuid4().hex

    async def events():
        try:
            # The context manager closes the upstream HTTP stream if we break early.
            async with client.messages.stream(
                model=settings.model, max_tokens=settings.max_output_tokens,
                messages=[{"role": "user", "content": body.message}],
            ) as stream:
                async for text in stream.text_stream:
                    if await request.is_disconnected():
                        log.info("client_disconnected", extra={"trace_id": trace_id})
                        return
                    yield sse({"delta": text})
            yield sse({"done": True, "trace_id": trace_id})
        except Exception:
            log.exception("stream_failed", extra={"trace_id": trace_id})
            yield sse({"error": "generation_failed", "trace_id": trace_id})   # no exception text to clients

    return StreamingResponse(
        events(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},  # disable proxy buffering
    )
```

Notes:
- Recent FastAPI versions also offer first-class SSE helpers; check current docs and prefer them if available — the rules above still apply.
- Log usage (tokens, cost) when the stream completes *or* is cut short; partial generations still cost money.

## Next.js route handler + Vercel AI SDK

```ts
import { streamText } from "ai";

export async function POST(req: Request) {
  const { message } = await req.json();
  const result = streamText({
    model: getModel(),                 // from config
    prompt: message,
    maxOutputTokens: Number(process.env.LLM_MAX_OUTPUT_TOKENS ?? 1024),  // option name varies by SDK version
    abortSignal: req.signal,           // client disconnect aborts the upstream call
    onError: ({ error }) => logger.error({ event: "stream_failed", error }),
  });
  return result.toTextStreamResponse();
}
```

## Checklist
- [ ] Disconnect stops generation and closes the upstream stream
- [ ] Generic error event with trace id; details only in server logs
- [ ] Terminal event (`done` / `error`) always sent when the client is still connected
- [ ] Proxy buffering disabled; timeouts on both server and upstream
- [ ] Usage logged on completion and on early stop
