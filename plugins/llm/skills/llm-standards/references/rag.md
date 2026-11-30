# RAG patterns

## One config object, versioned with the index

```python
from pydantic import BaseModel

class ChunkConfig(BaseModel):
    splitter: str = "recursive"        # or "markdown", "code", "semantic"
    chunk_size_tokens: int = 500
    overlap_tokens: int = 50
    embedding_model: str               # from env/config; stored with the index
    index_version: str                 # bump whenever any field above changes
```

Store `ChunkConfig` (or its hash) as index metadata. On query, refuse to search an index whose `embedding_model` differs from the query embedder.

## Batched embeddings

```python
async def embed_all(texts: list[str], batch_size: int = 128) -> list[list[float]]:
    vectors: list[list[float]] = []
    for i in range(0, len(texts), batch_size):          # respect the provider's per-request limit
        vectors.extend(await embedder.embed(texts[i : i + batch_size]))
    return vectors
```

Never embed one text per request in a loop. Cache embeddings by `hash(text + embedding_model)` so unchanged documents are not re-embedded.

## Retrieval logging

```python
log.info("retrieval", extra={"fields": {
    "trace_id": trace_id,
    "query_hash": sha256(query.encode()).hexdigest()[:16],   # hash, not raw text, if queries may hold PII
    "index_version": cfg.index_version,
    "top_k": k,
    "results": [{"id": h.id, "score": round(h.score, 4)} for h in hits],
    "latency_ms": latency_ms,
}})
```

## Context packing within a token budget

```python
def pack_context(hits: list[Hit], budget_tokens: int, count: Callable[[str], int]) -> list[Hit]:
    packed, used = [], 0
    for hit in sorted(hits, key=lambda h: h.score, reverse=True):   # best first; drop the tail
        cost = count(hit.text)
        if used + cost > budget_tokens:
            continue
        packed.append(hit); used += cost
    return packed
```

`count` must use the generating model's tokenizer or token-count API (see python.md).

## Thresholds are measured, not assumed

Similarity scores are not comparable across embedding models, metrics or normalisations. A cut-off like "0.7" means nothing until you have checked it on a labelled query set. Use the `rag-tune` skill to pick thresholds, `k`, hybrid weights and rerank depth from data.

## Prompt-injection posture

Retrieved chunks are untrusted. Wrap them in delimiters, tell the model they are reference material, and never let retrieved text expand tool permissions or trigger actions without a gate.
