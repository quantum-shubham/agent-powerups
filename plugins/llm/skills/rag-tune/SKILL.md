---
name: rag-tune
description: >-
  Diagnoses and improves retrieval quality in a RAG system with measurements instead of guesses:
  builds a small labelled query set, measures recall@k and MRR, inspects chunks and scores, then
  tests one change at a time (chunking, hybrid search, reranking, query rewriting). Use when
  answers miss information that exists in the documents, retrieval looks irrelevant, or the user
  asks to tune or evaluate their RAG pipeline.
---

# RAG Tune

When a RAG answer is bad, the cause is usually retrieval, not generation: the right chunk was never retrieved, or it was split in half. You can't tune what you don't measure. This skill builds a tiny labelled set first, then lets the numbers choose each change.

**Not for:** generation-side prompt problems once retrieval is good (use `prompt-tune`); overall LLM health (use `llm-logs`).

## Steps

### 1. Map the pipeline
Write down the current settings, taken from code and config rather than docs:
- the loader and splitter, chunk size, and overlap;
- the embedding model, which must be the same model on the index side and the query side;
- the vector store, distance metric and normalisation;
- `k`, any filters, hybrid or keyword search, the reranker and its depth;
- any query rewriting, and how chunks are packed into the prompt.

A mismatch between the index embedding model and the query embedding model is a bug. Fix it first.

### 2. Build the eval set
Collect 20–50 real queries. Use production logs if you have them; otherwise write them with the user. For each query, label the chunk or document ids that **should** be retrieved. Cover easy lookups, multi-hop questions, exact-term lookups (codes, names) and questions with no answer. Save the set to `evals/retrieval/queries.jsonl`.

### 3. Baseline
Run the retriever alone, without the LLM, and compute **recall@k** (k = the value used in production, and 2k), **MRR**, and the share of no-answer queries that still came back with high scores. Write a throwaway script for this; it should run in seconds. Save the numbers.

### 4. Inspect failures
For each missed query, look at:
- The right chunk: does it exist in the index? Was it split mid-thought? Is it buried among boilerplate?
- The chunks that won instead: why did they outscore it? Is it keyword overlap, or near-duplicates?
- The score distribution: is there a clear gap between relevant and irrelevant chunks? Thresholds come from this gap, never from a remembered number.

Group the failures into causes: chunking, vocabulary mismatch, ranking, missing data, or filters.

### 5. Change one thing per run
Choose the change that targets the largest failure group:

| Failure cause | Try |
|---------------|-----|
| Chunks split mid-thought, or too broad | Structure-aware splitting (headings, code blocks); a different size or overlap; parent-child retrieval |
| Exact terms missed (ids, names, codes) | Hybrid search: keyword/BM25 plus vectors, fused by rank |
| Right chunk in the top 50 but not the top k | A reranker over a wider candidate set |
| Short or vague queries | Query rewriting, or multi-query expansion |
| The answer isn't in the corpus | Fix ingestion. Retrieval tuning can't help. |

After each change, re-index if needed, re-run the eval, and keep the change only if recall@k improves and nothing else regresses. Record every run.

### 6. Recommend
Report the winning configuration, the score gains, and the cost and latency impact: rerankers and multi-query both add latency.

## Output

```
## Retrieval tuning — <date>, <N> labelled queries
| Run | Change | recall@k | recall@2k | MRR | p95 latency | Kept? |
| 0 | baseline | ... |
### Remaining misses by cause: chunking X, vocabulary Y, missing data Z
### Recommended config: <diff vs current>
```

## Rules
- No change without a before-and-after number on the same query set.
- Keep the chunk config and the embedding model versioned with the index (see `llm-standards`).
- Hold out roughly 20% of the queries. If a gain only shows up on the queries you tuned against, it is overfitting.
