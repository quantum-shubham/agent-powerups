---
name: research
description: >-
  Researches a technical question in rounds across the web, official docs and the local
  codebase, scoring its own confidence each round and stopping when the answer is solid,
  then writes a cited report. Use when the user asks to "research", "investigate options",
  "find the best way to", compare libraries or approaches, or needs current facts that may
  have changed since training.
---

# Research

Single searches give confident but shallow answers. This skill splits the question into parts and searches in rounds. After each round it checks what is still unproven. It looks for evidence on how to do something, and also for reports of problems with it. It stops when confidence is earned or after five rounds, whichever comes first, and every claim it makes cites a source.

**Not for:** a question the codebase alone can answer (just read the code), or designing your own solution from scratch (use `brainstorm`).

## Steps

### 1. Frame the question
- Restate the question in one sentence.
- Split it into 3–6 sub-questions. For each, write what a good answer would look like.
- Note what you already believe, and mark each belief as *unverified*. Training data may be out of date.
- If the question depends on the project, read the relevant code or config first, so your searches target the real stack and its versions.

### 2. Research in rounds (at most 5)
Each round:
1. **Search.** For each open sub-question, use the best source:
   - official docs or the library's own reference, using a docs tool if you have one
   - the web, for current practice, benchmarks and issue trackers
   - the local codebase, for how things are done here
   
   Run a "how to X" query **and** a "problems with X", "X vs Y" or "X alternatives" query for each sub-question.
2. **Read** the 2–5 most promising sources in full. Search snippets are not enough. Write down each source's date and who wrote it.
3. **Score** each sub-question:
   - **high**: two or more independent, credible, current sources agree
   - **medium**: one good source
   - **low**: nothing solid yet
   
   The overall confidence is the lowest score among the sub-questions that matter.
4. **Decide:**
   - overall score is high → go to synthesis
   - otherwise → refine your queries using the terms you've learned, add any new sub-questions you found, and run another round
   - after round 5 → synthesize anyway and list the gaps

Tell the user in one line after each round: `Round 2: 4/5 sub-questions high, searching for <gap>`.

### 3. Weigh the evidence
- Prefer primary sources (official docs, release notes, source code, maintainers) over blog posts. Prefer recent sources over old ones.
- When sources disagree, say so, and say which one you trust and why.
- For any library or repo you recommend, check that it's still maintained: recent releases, how quickly issues get answered, whether it's archived.

### 4. Write the report
Save it to `docs/research/<slug>.md`, unless the user wants it only in chat:

```markdown
# Research: <question>
Confidence: high|medium|low  ·  Rounds: <n>  ·  Sources: <n>  ·  Researched: <date>

## Answer
<3–6 sentences that directly answer the question>

## Findings
1. <finding> — <evidence> [1][3]  (confidence: high)

## Options compared   (if relevant)
| Option | Fits when | Watch out for | Maintenance signal |

## Known problems and caveats
## Gaps and open questions
## Recommendation and next step
## Sources
[1] <title> — <url> — <date> — <what it supported>
```

## Rules
- Every factual claim cites a source, or is marked "unverified".
- Never fill a gap with a guess presented as fact. List it under Gaps.
- Quote version numbers, limits and prices only from sources you actually read, and give their date.
