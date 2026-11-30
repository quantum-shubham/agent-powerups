# Contributing

Thanks for helping. Every skill in this repo follows the rules below, and `scripts/validate.py` checks the mechanical ones.

## Skill anatomy

```
plugins/<pack>/skills/<skill-name>/
├── SKILL.md          # required, under 250 lines
└── references/       # optional: long checklists, templates, examples loaded on demand
```

### Frontmatter

```yaml
---
name: skill-name            # must equal the folder name; lowercase a-z, 0-9, hyphens; max 64 chars
description: >-             # max 1024 chars; third person; says WHAT it does and WHEN to use it
  Does X. Use when the user asks to Y, says "Z", or when W happens.
---
```

- Use only `name` and `description` by default. That keeps one file valid in every agent tool.
- Claude-only keys such as `disable-model-invocation: true` are allowed when they matter. They are for skills that act (loops, delegation, state changes) and so must never fire on their own. Other tools ignore these keys.
- Do not use `argument-hint`, `allowed-tools` or `context: fork`. They break or mean nothing in other tools.

### Body

1. **One-paragraph purpose.** Say what the skill produces and the single idea that makes it work.
2. **When not to use it.** Give one or two lines that point to the better skill.
3. **Steps.** Number them and make each one imperative. A step ends in something the agent can check.
4. **Output.** Give the exact shape of what is returned or saved, and where.
5. **Rules.** Keep them short. Each one must earn its place.

### Voice and portability

- Write to the agent in the second person and the imperative: "Read the diff", not "The agent should read the diff".
- **Tool-neutral wording.** Say "ask the user", "search the web", "read the file", "run the command". Never name `AskUserQuestion`, `WebSearch` or `Agent`, or any other one tool's API.
- When parallel helpers are useful, write: "If your environment supports sub-agents, run these in parallel; otherwise do them in sequence." Every skill must work without sub-agents.
- **No hard-coded model IDs, dates or library versions.** Tell the agent to look up current docs. Use `$ARGUMENTS` only as "the text the user gave after the skill name"; describe it, and don't depend on substitution.
- **Stack-neutral in `core`.** Detect the project's test, lint and build commands from its files (`package.json`, `pyproject.toml`, `Cargo.toml`, `go.mod`, `Makefile` and so on). Never assume a stack.
- **Safe by default.** Never run destructive git commands (`reset --hard`, `stash` without a matching pop, `branch -D` on unmerged work, force-push). Ask before anything that deletes, publishes or costs money.
- All wording must be original to this project. Never paste text from other skill collections. If an idea came from someone specific, thank them in `CREDITS.md`.

## Agents (sub-agents)

`plugins/<pack>/agents/<name>.md` uses Claude Code frontmatter (`name`, `description`, `tools`, `model`). `install.sh` converts them into Codex (TOML), Antigravity and OpenCode agent files. Keep each agent single-purpose and read-only unless its job is to write.

## Document it

Every skill and agent needs a section in [docs/SKILLS.md](docs/SKILLS.md), in the same shape as the others: what it does, when to use it, how it works, what you get, an example, and anything good to know. Every skill also needs a row in the README tables, linking to that section. `scripts/validate.py` fails if either is missing.

## Before opening a PR

```bash
python3 scripts/validate.py          # frontmatter, names, sizes, banned words
python3 plugins/core/hooks/guard.py --self-test
```
