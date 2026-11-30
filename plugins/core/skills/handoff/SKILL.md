---
name: handoff
description: >-
  Writes a short handoff note so a fresh session or another person can pick up the current
  work without re-reading the conversation. Links existing artifacts instead of copying them.
  Use when the user says "handoff", "wrap up", "save progress", is about to clear or end the
  session, or the context window is nearly full.
---

# Handoff

A new session starts out knowing nothing except what's written down. A good handoff note covers only that gap: the parts of the current state that don't exist anywhere else. It points to the PRD, the diff and the decision log instead of repeating them. If it repeats them, the next agent ends up with two versions of the truth.

**Not for:** saving lessons that last longer than one task (use `learn`), or project documentation (use `sync-docs`).

## Steps

### 1. Gather the state
- Read back through the conversation and note what's done, what's in progress, what's blocked and why.
- Run `git status --short`, `git log --oneline -10` and `git branch --show-current`. Note any uncommitted work.
- Find artifacts that already exist: specs, PRDs, ADRs or `DECISIONS.md`, issues, research notes, PR links. You will link these, not copy them.

### 2. Decide what only lives in this conversation
Keep only what the next session would otherwise have to rediscover:
- decisions made in chat that aren't recorded anywhere yet (also offer to add them to `DECISIONS.md`)
- dead ends you already tried, and why each one failed
- assumptions you're relying on that nobody has checked
- the exact next action

If the user said what the next session will focus on, put that first and cut whatever doesn't serve it.

### 3. Write the note
Save it to `docs/handoffs/<YYYY-MM-DD>-<slug>.md`:

```markdown
# Handoff: <task> — <date>
Branch: <branch> · Uncommitted changes: yes/no (<files>)

## Where things stand
- Done: …
- In progress: … (file/function)
- Blocked: … because …

## Next action
<one concrete step the next session should take first>

## Decisions made this session
- <decision> — <why>   (→ also recorded in docs/DECISIONS.md? yes/no)

## Tried and rejected
- <approach> — <why it failed>

## Open questions
- …

## Read first
- <path or URL> — <why it matters>

## Suggested skills
- <skill> — <for what>
```

### 4. Confirm
Show the user the file path and the "Next action" line. Don't commit the file unless they ask you to.

## Rules
- Aim for one screen. If it runs longer, you're probably copying something that already exists elsewhere.
- Name files and functions, not line numbers.
- No secrets, tokens or customer data in the note.
