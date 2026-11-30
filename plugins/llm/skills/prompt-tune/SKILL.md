---
name: prompt-tune
description: >-
  Improves a prompt by measurement: builds or reuses an eval set, scores the current prompt,
  makes one hypothesis-driven edit at a time, keeps only edits that win, and records each version
  in the prompt file. Use when a prompt gives inconsistent, wrong or badly formatted output, when
  the user asks to optimise or shorten a prompt, or before swapping to a cheaper model.
---

# Prompt Tune

Editing a prompt and eyeballing two outputs is how prompts get worse while seeming better. This skill treats a prompt like code under test. It fixes the eval set first, scores every version against it, and keeps a change only if the score goes up.

**Not for:** retrieval problems (use `rag-tune`) or deciding on the agent's structure (use `agent-design`).

## Steps

### 1. Define success
Agree with the user on what "good output" means, and turn it into checks:
- **Deterministic checks** where possible: schema validity, exact or normalised match, required fields, length limits, forbidden content.
- **Rubric checks** where they aren't possible: 2–4 criteria, each scored pass/fail by an LLM judge with written criteria. Spot-check the judge against 10 human labels, and report how often they agree.

### 2. Build the eval set
Gather 20–60 real inputs. Include the failing examples that triggered this work, typical cases, and edge cases (empty, very long, adversarial, multilingual if relevant). Store them in `evals/<prompt-name>/cases.jsonl` with the expected output or the rubric. Hold out roughly 25% as a final test.

### 3. Baseline
Run the current prompt on the tuning cases. Use the production model and temperature, and repeat noisy cases 3×. Record the pass rate, the main failure types, and the mean input and output tokens.

### 4. Iterate: one hypothesis per version
For each round:
1. Pick the most common failure type.
2. State the hypothesis, for example: "fails on multi-currency invoices because the prompt never says to keep the currency code".
3. Make one targeted edit. It might be a clearer instruction, a missing constraint, one well-chosen example, an output schema, moving the key instruction to the end, or deleting a confusing passage.
4. Re-run the tuning set and compare with the previous best version.

Keep the edit only if the pass rate improves without new failure types. Shorter prompts at equal quality also win. Stop when the target is met, or when three rounds in a row bring no gain.

### 5. Confirm on the held-out cases
Run the final prompt on the held-out 25%. If it scores much worse there than on the tuning set, the edits overfit. Roll back to a more general version.

### 6. Version it
Write the winner to the prompt file with a header **that never reaches the model**. Metadata in the prompt costs tokens on every call and can leak eval details into answers. Use a comment the loader strips: with Jinja templates (as in `llm-standards`), a `{# ... #}` comment disappears at render time. With plain-text loaders, strip the leading header block before sending, and add a test that the rendered prompt doesn't contain `version:`.

```
{# prompt: extract_invoice  version: 4  parent: 3
   change: require ISO currency code; added one multi-currency example
   eval: 31/40 → 37/40 on evals/extract_invoice (held-out 9/10), model tier: mid
   date: YYYY-MM-DD #}
```

## Output
A table of versions (change, pass rate, tokens, kept?), the final prompt diff, the held-out result, and any failure types that remain open.

## Rules
- Same cases, same model, same settings across all versions. Change only the prompt.
- Never tune on the held-out cases.
- When the judge is an LLM, say so in the report, and keep its scores separate from human labels.
