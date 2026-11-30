---
name: council
description: >-
  Runs a structured brainstorm across several AI models (this agent plus any other agent CLIs
  installed here): independent proposals, a moderator summary that keeps disagreements visible,
  a critique round, and a final synthesis. Use when the user wants several AI models to weigh in on a decision,
  "ask several models", a council or panel, or a decision where one model's bias is a risk.
disable-model-invocation: true
---

# Council

Ask several models the same question in one conversation and they drift toward whichever spoke first. The council stops that with three rules:
- Each model proposes alone.
- Everyone critiques the same neutral summary.
- Disagreements are recorded, never smoothed over.

Models are called M1, M2 and so on everywhere. Brand names never go into prompts, so no model defers to another's reputation.

**Not for:** a review of existing code (use `cross-check`), or a quick list of options from one model (use `brainstorm`).

## Steps

### 1. Set up
- Restate the topic. Gather any focus, constraints and context the user gave.
- Find the participants. This agent is **M1**. Check for each of `codex`, `claude`, `gemini`, `opencode` and `agy` with `command -v`, and leave out the CLI you are running in. Each one you find becomes M2, M3 and so on.
  - For each CLI, run `<cli> --help` to find its non-interactive and read-only flags. See the table in the `cross-check` skill.
  - Use each CLI's default model unless the user names one.
- Make a run directory with `mktemp -d` and note the **literal** path it prints (shell variables don't survive between commands in most agent tools). All prompts and outputs live there, not in the repo; below it is called `<run-dir>`.
- Write `<run-dir>/packet.md` containing:
  - TASK, FOCUS, CONTEXT and CONSTRAINTS.
  - The protocol rules: use neutral IDs only, work independently, return JSON only.

**If only M1 is available:** if your environment supports sub-agents, run each later "external" step as a fresh sub-agent that receives only the files named in that step. If it doesn't, do the critique yourself after writing your proposal, and label the result "single-model council (lower independence)".

### 2. Round 1: independent proposals
Write your own M1 proposal **first** and save it to `<run-dir>/r1-M1.json`. Don't change it after you read anyone else's.

Then send every other participant `packet.md` plus the Round 1 instruction from [references/schemas.md](references/schemas.md):
- Pass it as a file or on stdin, never as one huge argument.
- Run the participants in parallel if you can.
- Save each answer to `<run-dir>/r1-Mn.json`.
- If a reply isn't valid JSON, pull out the first `{...}` block. If that fails, retry once with "return only JSON".
- A participant that still fails is dropped and named in the report.

### 3. Moderator summary
Read all the Round 1 files and write `<run-dir>/state.json` in the moderator shape from the schemas file:
- the distinct approaches
- where the models agree
- where they disagree, kept as separate positions with who holds each
- the open questions
- what each model flagged as easy to miss

Be neutral. Don't rank anything yet.

### 4. Round 2: critique
Each participant gets the same three inputs:
- `packet.md`
- `state.json`
- only its *own* Round 1 file

It returns a critique in the Round 2 shape: which approaches hold up, which fail and why, what the summary got wrong or left out, and whether its own position changed.

For fairness, M1's critique should also come from a fresh context: a sub-agent, or this same tool's CLI in its non-interactive mode (see the table in `cross-check`), given only those three files. If that isn't possible, write M1's critique inline and mark it "inline (less independent)".

### 5. Optional Round 3: convergence
Run this when the user asks for a deeper council, or when Round 2 leaves a sharp unresolved split. Each participant receives the Round 2 critiques and ranks its final recommendations. It must list any disagreement it still holds.

### 6. Synthesis
Write the report:

```markdown
# Council: <topic>
Participants: M1..Mn (mapping to tools listed at the bottom only)  ·  Rounds: <n>

## Recommendation
<the option you recommend, and why, citing which models supported or opposed it>

## Options considered
| Option | Backed by | Strongest argument | Strongest objection |

## Unresolved disagreements
- <position A (Mx) vs position B (My): what evidence would settle it>

## Risks everyone missed or only one model raised
## Next step
---
Model mapping: M1=<this agent>, M2=<cli>, ...
```

Show the report in the reply. If the user wants it kept, save it to `docs/council/<slug>.md` first. Then always delete `<run-dir>`.

## Rules
- Manual-only: start this skill only when the user invoked it by name. If you picked it up on your own, describe what it would do and ask before running anything.
- Don't let one model's output leak into another model's Round 1.
- Never merge dissent into a fake consensus. A recorded disagreement is a useful result.
- Show the user progress after each round, and a rough count of the calls that will be made before you start.
