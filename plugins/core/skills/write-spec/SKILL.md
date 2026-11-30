---
name: write-spec
description: >-
  Writes a product/engineering spec from what has already been discussed, without interviewing
  the user again: problem, users and stories, key decisions, testing approach, and out of scope.
  Use when the user says "write this up", "make a PRD", "turn this into a spec", or after a
  brainstorm or interrogate session.
---

# Write Spec

A spec records decisions that have already been made. It is not the place to discover new ones. This skill turns the conversation and the codebase into one document that a teammate, or a fresh agent session, could build from.

**Not for:** reaching decisions (use `interrogate` first), or splitting the work into tickets (use `slice` afterwards).

## Steps

### 1. Gather what exists
Re-read the conversation, any brainstorm or decision docs, and the parts of the codebase the feature touches. Use the project's own vocabulary; if a glossary exists, use its terms.

If an important decision is truly missing, don't interview the user. List it under **Open questions** and suggest running `interrogate`.

### 2. Sketch the modules
Name the modules to add or change, and what each one exposes. Prefer a few modules that each hide a lot behind a small interface over many thin ones. Check this sketch with the user in one message before writing the full spec.

### 3. Write the spec
Save it to `docs/specs/<feature-slug>.md` using the template below. Keep it decision-level:
- Describe interfaces, data shapes and behaviour. Don't put file paths or code in the spec, because they go stale quickly.
- The one exception: a small snippet that pins a decision down better than prose can, such as a state machine, a schema or a type.

### 4. Hand off
Point the user to `slice` to break the spec into buildable slices.

## Output template

```markdown
# <Feature> — Spec
Status: draft · Date: <today> · Owner: <name or role>

## Problem
<From the user's point of view. Include one real example.>

## Solution
<From the user's point of view: what changes for them.>

## User stories
1. As a <role>, I want <capability>, so that <benefit>.
(Cover the happy path, errors, permissions, and empty and limit cases.)

## Decisions
- <Modules and their interfaces>
- <Data and schema changes>
- <API contracts>
- <Choices made, and the alternatives rejected>

## Testing
- <Which behaviours are tested, and through which interface>
- <Existing tests to follow as a pattern>

## Out of scope
- <What this deliberately does not do>

## Open questions
- <Unresolved item — who decides>
```

## Rules
- Never invent requirements to fill a section. Leave the section empty and add the gap to Open questions.
- Every user story must be testable as written.
