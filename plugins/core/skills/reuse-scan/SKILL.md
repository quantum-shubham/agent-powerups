---
name: reuse-scan
description: >-
  Searches the codebase and its existing dependencies for code that already solves, or nearly
  solves, a task before any new code is written, and reports what to reuse, what pattern to
  follow, and what is genuinely new. Use before implementing a feature or helper, or when the
  user says "do we already have", "don't reinvent", or "search first".
---

# Reuse Scan

The cheapest code is code that already exists. Agents tend to write fresh helpers that duplicate ones already sitting two folders away. This skill makes a short, structured search before writing anything.

**Not for:** understanding how an area works (use `map`).

## Steps

### 1. Name what's needed
In one line, describe the capability, such as "retry an HTTP call with backoff". Then list 3–6 search terms: likely function names, domain nouns, the library you would reach for, and their synonyms.

### 2. Search from several angles
Use `rg` if it's available, otherwise `grep -rn`. Limit the search to the project's languages using globs such as `-g '*.py'` or `-g '*.{ts,tsx}'`, and exclude vendored and build folders.
1. **Definitions:** functions, classes or types whose names contain the terms.
2. **Usage:** call sites of anything similar. These show you the established pattern.
3. **Shared code:** folders named `utils`, `helpers`, `common`, `lib`, `shared`, `core`, or the project's equivalent.
4. **Dependencies:** check the manifest (`package.json`, `pyproject.toml`, `go.mod`, `Cargo.toml` and so on) for an installed library that already does this. Then look at how the code already uses it.
5. **Tests:** test names that mention the terms. They often lead straight to the real implementation.

Done when: all five angles have been searched, and each has either a result or "nothing found".

### 3. Judge what you found
For each hit, decide:
- **Reuse:** it does the job as is, or with a small extension.
- **Follow:** it's not the same task, but it sets the pattern your new code should copy.
- **Ignore:** it looks similar, but it doesn't fit, and you can say why.

### 4. Report, then continue
Give the report below, then carry on with the original task using what you found.

## Output

```
Reuse scan: <capability>
Reuse:     file::symbol — <what it covers / extension needed>
Follow:    file::symbol — <pattern to copy>
Installed: <library> — <already used at file::symbol>
New:       <what genuinely needs writing>
Searched:  <terms> across definitions, usage, shared, deps, tests
```

## Rules
- Never write a competing version of something you found. Extend it, or explain why it doesn't fit.
- An empty result is still worth reporting, because it shows the search was done.
- Don't add a new dependency to replace a few lines, and don't add one when an installed library already covers the need.
