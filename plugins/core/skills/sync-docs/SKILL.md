---
name: sync-docs
description: >-
  Brings project docs back in line with the code: checks each factual claim in the docs
  index, DECISIONS.md, FLOW.md and README against the source, fixes what is wrong, stamps a
  "Verified against code" date, and flags anything it cannot confirm. Use when the user says
  "sync docs", "update docs", "update context", "docs are stale", or after a significant change.
---

# Sync docs

Agents treat whatever docs they read as true, so a stale doc does more harm than a missing one. This skill takes each claim a doc makes, checks it against the code, and either fixes it or flags it. Code is the source of truth. Docs are claims to verify.

**Not for:** writing new long-form documentation, or recording a new decision. For a new decision, append an entry to `DECISIONS.md` directly.

## Steps

### 1. Find the docs
Start from the docs index: `README.md`, `docs/README.md`, or whatever the agent instruction file (`AGENTS.md`/`CLAUDE.md`/`GEMINI.md`) points to. The usual targets:
- `docs/FLOW.md`: entry points and call chains.
- `docs/DECISIONS.md`: decision log, with a status per entry.
- `docs/ARCHITECTURE.md`, `docs/LIVE_STATE.md`, and the setup and command sections of the README.
- Imports in the instruction file (`@path`) and any paths it mentions.

### 2. Get the real state
- `git log --oneline -20` and `git diff --stat <last-verified-commit>..HEAD`, if a doc records the commit it was last verified against.
- Entry points: the main files, route registrations, CLI commands, scheduled jobs and workers.
- Commands: read `package.json`, `pyproject.toml`, `Makefile` and the like for the real test, build and run commands.
- Config switches: env vars and feature flags read in the code, with their defaults.

### 3. Check each claim
For every concrete claim (a path, function name, command, route, flag, default, or a "X calls Y" statement), look it up in the code:
- **Right**: leave it alone.
- **Wrong, and the correct value is clear**: fix it in place.
- **Can't be confirmed from the code** (for example infrastructure, production values, or external services): don't guess. Mark it with `> ⚠ unverified (<date>): <why>`, and list it in your report.

Rules for each file:
- **DECISIONS.md**: never rewrite history. Only update the **Status** lines, for example `live` → `reversed by D-012`, and only when the code clearly shows it. Add missing decisions only with the user's confirmation of the "why".
- **FLOW.md**: name functions and files, never line numbers. Update the call chains that changed.
- **Diagrams**: update the nodes and edges that changed, and keep the rest.

### 4. Stamp and report
- At the top of each doc you verified, set: `Verified against code: <YYYY-MM-DD> (<short commit>)`.
- Check that every `@import` and every linked path in the instruction file still resolves.
- Report:

```
Docs synced — <date> @ <commit>
Fixed:      FLOW.md (2 call chains), README (test command)
Unverified: ARCHITECTURE.md "Redis cluster with 3 nodes" — not visible in code
Broken refs: AGENTS.md → docs/old-api.md (missing)
Not changed: DECISIONS.md (all statuses match code)
```

Don't commit. Show the diff and let the user commit it.

## Rules
- Never invent a fact to fill a template slot.
- Don't add new sections or docs unless the user asks. Keep the doc set small.
- If a doc is obsolete, propose moving it to `docs/archive/` with a dated "superseded" banner. Don't delete it.
