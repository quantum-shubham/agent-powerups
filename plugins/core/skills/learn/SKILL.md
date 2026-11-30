---
name: learn
description: >-
  Captures genuinely non-obvious lessons from the current session (debugging breakthroughs,
  undocumented library behaviour, project conventions found by trial and error) and saves
  each in the place future sessions will actually read. Use when the user says "learn",
  "remember this", "save what we learned", or after a hard-won fix or surprising discovery.
---

# Learn

An agent forgets everything between sessions unless the lesson is saved somewhere it will read again. This skill picks out the few things worth remembering, puts each one where it belongs, and leaves out everything a capable newcomer would already know.

**Not for:** a status note for the next session (use `handoff`), or recording a design decision (add it to `docs/DECISIONS.md`).

## Steps

### 1. Pick candidates
Look through the session for moments like these:
- "It turns out X was actually caused by Y." A root cause that wasn't obvious.
- "This API needs Z, but the docs don't say so." Undocumented behaviour.
- "In this project we always do W." A convention you found by trial and error.
- "Don't do A, because B happens." A trap you fell into.

If nothing stands out, ask the user what the key insight was.

### 2. Filter hard
Keep a lesson only if all three are true:
1. **Non-obvious.** A competent engineer new to this repo wouldn't already know it.
2. **Reusable.** It will matter again, not just for this one task.
3. **Not already written down.** Search the instruction file, the docs and the existing skills first.

Drop generic advice like "write tests" or "handle errors". It's better to save nothing than to save noise.

### 3. Choose where each lesson goes

| Lesson type | Destination |
|---|---|
| Rule every session should follow in this project | The project's agent instruction file. Use whichever exists: `AGENTS.md`, `CLAUDE.md` or `GEMINI.md`. If several exist, use the one the others import. |
| Rule that only applies to certain files | A path-scoped rules file, if the project uses them (for example `.claude/rules/<topic>.md` with `paths:`). Otherwise use a section of the instruction file. |
| Debugging trap or library quirk | `docs/GOTCHAS.md` |
| Multi-step procedure worth repeating | A new skill folder. Draft it and show it to the user first. |
| Why a design choice was made | `docs/DECISIONS.md` |

### 4. Write each entry
Keep entries short, give the reason, and date them:

```markdown
## <short title>  (<YYYY-MM-DD>)
**Rule / fact:** <one or two sentences>
**Why:** <the context that makes it non-obvious>
**Example:** <a concrete command, snippet or symptom>
```

If an entry needs more than about 10 lines, it's probably a skill or a doc, not a rule.

### 5. Check and report
- Read what's near each entry and confirm it doesn't contradict existing rules. If it does, ask which one wins.
- Show the user every file you changed and what you added. **Don't commit.** Leave that to the user.

## Rules
- Never save secrets, credentials or personal data.
- Date every entry. Library behaviour changes, and dated facts can be re-checked later.
- Edit an existing entry rather than adding a near-duplicate.
