---
name: slice
description: >-
  Breaks a spec or plan into thin, end-to-end vertical slices that can each be built, demoed and
  merged on their own, marked as agent-buildable or needing a human, with blockers. Use when
  the user says "break this down", "make tickets", "create issues", or has a spec ready to build.
---

# Slice

A slice that cuts through every layer, even very thinly, proves the design works and can ship by itself. Horizontal slices like "all the DB work" or "all the UI" can't do that. This skill turns a plan into the thinnest complete slices, in dependency order.

**Not for:** writing the spec itself (use `write-spec`).

## Steps

### 1. Load the source
Use the spec or plan the user points to: a path, an issue, or the current conversation. If the area is unfamiliar, skim the code it touches, and use the project's own terms in titles.

### 2. Draft slices
Each slice must:
- take one narrow path through every layer it needs (data, logic, interface, tests)
- be demoable or verifiable alone, with a clear "done" check
- be as thin as it can be while still being useful. Many thin slices beat a few thick ones.

The first slice is the **tracer**: the simplest path from one end to the other, even if it is hard-coded.

Tag each slice:
- **auto:** an agent can build and verify it without a human decision.
- **human:** it needs a person, for example to make a design call, set up credentials, or do a manual check.

Prefer **auto**. Split a slice if only part of it needs a human.

### 3. Get sign-off
Show the user a numbered list. Each item has a title, its tag, what blocks it, and the user stories it covers. Ask whether:
- the granularity is right (too coarse or too fine)
- the blockers are right
- any slices should be merged or split
- the auto/human tags are right

Revise until the user approves.

### 4. Write the slices
Write one file per slice at `docs/issues/<feature-slug>/NN-<slug>.md`, numbered so that blockers come first, using the template below.

Only if the user asks, also create tracker issues, for example with `gh issue create --title ... --body-file ...`. Create blockers first, so later issues can link to them.

## Slice template

```markdown
# NN — <title>
Tag: auto | human · Parent: <spec path or link>

## What to build
<The end-to-end behaviour this slice adds, described from the outside. No file paths.>

## Done when
- [ ] <observable check>
- [ ] <observable check>

## Blocked by
- <NN — title> | none
```

## Rules
- No slice that only touches one layer, unless it really stands alone (for example, a migration with its own verification).
- Never create external issues without an explicit request.
