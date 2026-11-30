---
name: map
description: >-
  Produces a read-only map of an unfamiliar part of a codebase: entry points, the modules
  involved, who calls what, and how data moves, named by file and function. Use when the user
  says "zoom out", "how does this fit together", "where does X happen", or is new to an area
  before changing it.
---

# Map

Before changing unfamiliar code, you need the picture one layer above it: what triggers it, what it calls, and who depends on it. This skill builds that picture from the code itself and changes nothing.

**Not for:** proposing refactors (use `deepen`), or fixing a bug (use `debug`).

## Steps

### 1. Scope it
Choose the area: the files, feature or symbol the user mentioned, or the code currently under discussion. If it's vague, choose the narrowest scope that answers the question and say what you chose.

### 2. Find the entry points
Search for what triggers this area: routes and handlers, CLI commands, scheduled jobs, queue consumers, event listeners, exported public functions, and UI actions. Write down each trigger, and the schedule of any cron or timer jobs.

### 3. Trace down and up
- **Down:** follow two or three main paths from each entry point through the calls until you reach storage, an external service, or a returned result.
- **Up:** search for callers of the area's key functions, so you know what would break if they changed.

Use the project's own terms. If a glossary exists, name things the way it does.

### 4. Note the data
For the main paths, note where the important data comes from, how it changes shape along the way, and where it ends up: a database table, a cache, a file, a response.

## Output

```markdown
# Map: <area>
Scope: <what was mapped> · Read at: <commit or "working tree">

## Entry points
- <trigger> → `file::function`

## Main paths
1. `a.py::handle` → `service.py::process` → `repo.py::save` → <store>

## Depends on this
- `caller.ts::fn` — <why>

## Data
- <thing>: <source> → <transform> → <sink>

## Notes
- <surprises, dead code, unclear ownership>
```

Add a small mermaid flowchart only if the paths branch enough that prose gets hard to follow.

## Rules
- Read-only. Don't edit any files.
- Name files and functions, never line numbers.
- Mark as "unverified" any link you inferred but didn't trace in the code.
