---
name: new-project
description: >-
  Scaffolds a new project for whatever stack the user chooses, using the official init
  commands and current versions looked up at run time, with tests, linting, a README, an
  agent instruction file and a decision log ready from the first commit. Use when the user
  says "new project", "scaffold", "start an app", "bootstrap a repo", or "set up a <stack> project".
---

# New project

A scaffold goes stale as soon as you copy it. This skill doesn't keep a template. It finds the stack's current official starter, runs it, and then adds the small set of things every project needs from day one: one test that runs, a linter, an agent instruction file and a decision log.

**Not for:** adding a feature to an existing repo, or choosing the stack in the first place (use `brainstorm` or `research` first).

## Steps

### 1. Confirm the shape
Ask the user for anything they haven't already said:
- **Stack**: language, framework, package manager.
- **Kind**: web app, API, CLI, library, worker, or an LLM app.
- **Location and name.** Check that the target folder is empty or doesn't exist yet.
- **Extras** they actually want now, such as Docker, CI or a database. Default to none.

Give your recommended default for each question, so the user can just confirm.

### 2. Look up the current way to start
Check the official docs for the stack's recommended init command (a docs tool or a web search), along with the current stable versions of the framework, test runner and linter. Don't rely on remembered versions. Tell the user which source you used.

### 3. Generate
1. Run the official init command, for example the framework's `create`/`new`/`init`.
2. Add a **test runner** with one real passing test.
3. Add a **linter or formatter** that's standard for the stack, with its config.
4. Add a **`.gitignore`** suited to the stack, including `.env`, build output and `.powerups/`.
5. Add **`.env.example`** if the app reads any configuration. Never create a real `.env` that holds secrets.
6. Add a **`README.md`** covering what it is, how to install, run and test it, and a short docs index.
7. Add an **`AGENTS.md`** containing:
   - the real commands (install, dev, test, lint, build)
   - the project layout in 5–10 lines
   - conventions
   - the line "Code is the source of truth; flag any doc that disagrees with it."
   
   If the user works mainly in one tool, also create that tool's file as a one-line import, for example a `CLAUDE.md` containing `@AGENTS.md`.
8. Add **`docs/DECISIONS.md`** with entry D-001, recording the stack choice and why.
9. Add the extras the user asked for, and only those.

**LLM-app preset:** when the project calls LLM APIs, also apply the `llm-standards` skill from the `llm` pack, if it's installed. That covers model config, cost and latency logging, prompt files, retries, and tests with recorded responses.

### 4. Prove it works
Run install, then the test command, the lint command and the dev or build command. Fix anything that fails before you report.

### 5. Initialise git (only if needed)
If the folder is not already inside a git repo, run `git init` and offer to make the first commit. Never re-initialise or nest a repo inside an existing one.

## Output
```
Created <name> (<stack>) at <path>
Versions: <framework x.y, test runner, linter> — from <source>
Run: <install> · <dev> · <test>
Files: README.md, AGENTS.md, docs/DECISIONS.md, <…>
Checks: install ✓  test ✓  lint ✓  build ✓
```

## Rules
- Keep it minimal. Don't add auth, a database, Docker, CI or UI libraries unless the user asked for them.
- No placeholder text left in files. Fill in the real values or remove the section.
- Never commit secrets, and never pin a version you didn't just look up.
