---
name: interrogate
description: >-
  Pressure-tests a plan or design by questioning the user one decision at a time, offering a
  recommended answer for each, until every branch is resolved. Optional docs mode keeps a
  glossary and decision log up to date as answers settle. Use when the user says "grill me",
  "poke holes", "stress-test this plan", or before committing to a significant design.
---

# Interrogate

Plans fail at the decisions nobody noticed they were making. This skill walks the plan as a tree of decisions. It settles the ones others depend on first, and it won't move on while an answer is still vague.

**Not for:** generating options from scratch (use `brainstorm`), or writing the final document (use `write-spec`).

## Modes
- **Plain** (default): questions only.
- **Docs mode:** use this when the user asks for it, or when the plan touches domain language or decisions that are hard to reverse. Answers are written into `docs/GLOSSARY.md` and `docs/DECISIONS.md` as they settle.

## Steps

### 1. Lay out the decision tree
Read the plan and any related code or docs. Privately, list the open decisions and note which ones depend on which. Start with the roots: the decisions that change everything below them.

### 2. Ask, one at a time
Each message asks **one** question and includes:
- the decision, stated in a single sentence
- your recommended answer and the reason for it
- what changes downstream if the user picks differently

If the code or the docs can answer a question, look there instead of asking, and report what you found.

### 3. Push on weak answers
- **Vague terms:** propose a precise one. For example: "By 'user', do you mean the account holder or anyone with a login?"
- **Contradictions:** quote the earlier answer and ask which one stands.
- **Claims about current behaviour:** check them in the code and report any mismatch.
- **Unexamined edges:** make up a concrete scenario that tests the boundary, such as an empty input, two actors at once, a partial failure, or a retry.

### 4. Record (docs mode only)
- **Glossary:** when a domain term settles, add it to `docs/GLOSSARY.md` immediately, in this format:
  `**Term** — one-sentence meaning. Not to be confused with: <near-synonyms>.` Include only terms specific to this project.
- **Decisions:** append to `docs/DECISIONS.md` only when all three of these hold:
  1. the decision would be costly to reverse;
  2. a future reader would be surprised by it without the context;
  3. there was a real alternative that was rejected for a stated reason.

  Never rewrite earlier entries. If a decision is reversed, append a new entry and mark the old one as reversed.

Create these files only when there is something to write.

### 5. Close
Stop when every branch has an answer, or the user stops you. Summarise what you have:
- **Settled:** each decision and its answer.
- **Deferred:** each question, with who decides it and when.
- **Risks surfaced:** a list.

Then offer `write-spec` to turn the result into a document.

## Rules
- Never ask two questions in one message.
- Always give your recommendation. Questions without one waste the user's time.
- Don't accept "it depends". Ask what it depends on, then decide that.
