---
name: brainstorm
description: >-
  Turns a fuzzy idea into a short list of genuinely different approaches, grounded in prior art,
  with effort and risk for each and one firm recommendation. Use when the user wants to explore
  options, says "brainstorm", "how should we build", "what are our options", or is about to start
  something without a chosen approach.
---

# Brainstorm

Good options come from understanding the problem and seeing what others have already learned. Lists of names don't produce them. This skill pins down the problem, surveys real prior art, and then makes a decision instead of just presenting a menu.

**Not for:** stress-testing a plan that's already chosen (use `interrogate`), or turning a settled discussion into a document (use `write-spec`).

## Steps

### 1. Pin down the problem
Before asking anything, read whatever already answers it: the code, the README, existing docs, the conversation so far. Then ask the user only what is still unknown, **one question per message**, each with your own best-guess answer so they can just confirm or correct it. Cover:
- the outcome they want, as a concrete example of input and result
- hard constraints: stack, deadline, budget, what must not change
- what they have already tried or ruled out

Done when: you can state the problem in two sentences and the user agrees with them.

### 2. Survey prior art
Search the web, and the official docs of any library involved, for how others solve this. Look at:
- well-maintained open-source projects that do the same thing (check recent activity, not just popularity)
- write-ups of failures, migrations away, and "lessons learned". These are as useful as success stories.
- the existing codebase, for something half-built or similar.

If you can't search the web, say so and work from the codebase and what you already know, marking those claims as unverified.

Done when: you can name at least two concrete prior examples, or explicitly say none were found.

### 3. Generate 3–5 genuinely different options
"Different" means a different shape, such as a different data flow, a build-vs-buy choice, or sync vs async. Swapping one library for a similar one doesn't count. For each option, write:
- **Idea:** two or three sentences on how it works.
- **Fits when:** the situation where it is the best choice.
- **Effort:** S / M / L, with the main cost driver.
- **Risk:** the most likely way it fails.
- **Seen in:** the prior art it resembles, if any.

Include the cheapest option that could possibly work, even if it feels too simple.

### 4. Decide
Recommend exactly one option and justify it against the user's constraints from step 1. Say what would make you switch to the runner-up. Then name the first thing to build, and the cheapest experiment that would prove or kill the choice early.

### 5. Save and offer the next step
Write the result to `docs/brainstorms/<short-slug>.md`. Then offer the logical next skill: `interrogate` to pressure-test the choice, `spike` to try it, or `write-spec` to write it up.

## Output

```markdown
# Brainstorm: <topic>
**Problem:** <two sentences>
**Constraints:** <list>

## Prior art
- <example> — <what it teaches> (<link>)

## Options
| Option | Fits when | Effort | Main risk |
|--------|-----------|--------|-----------|

### <Option A>
<idea, fits when, effort, risk, seen in>

## Recommendation
<choice> — because <reasons tied to constraints>. Switch to <runner-up> if <condition>.
**First step:** <...>   **Cheapest proof:** <...>
```

## Rules
- One question per message, always with your suggested answer.
- Never present options without a recommendation.
- Every factual claim about a library or project comes from something you actually read in this session, or is marked as unverified.
