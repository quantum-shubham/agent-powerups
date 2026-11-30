# How agent-powerups works

Status: current · Verified against code: 2026-11-30

This page explains the moving parts: what a skill is, how your agent tool decides to use one, what the sub-agents do, how the safety guard blocks a command, and what the installer changes on your machine. For a guide to each individual skill, see [SKILLS.md](SKILLS.md).

## 1. What a skill is

A skill is a folder with one required file, `SKILL.md`, plus optional `references/` files:

```
plugins/core/skills/debug/
└── SKILL.md            # frontmatter (name, description) + step-by-step instructions for the agent
```

The frontmatter is the skill's **advertisement**. Your agent tool keeps every skill's `name` and `description` in view, which costs only a few tokens each. The **body** is loaded only when the skill is actually used. Long material such as checklists, schemas and code examples lives in `references/` and is opened only when a step needs it. That is why 32 skills can be installed without filling the agent's context.

Every skill follows the same shape:
- what it produces
- when *not* to use it
- numbered steps, each ending in something checkable
- the exact output format
- a short list of rules

See [CONTRIBUTING.md](../CONTRIBUTING.md) for the full format.

## 2. How a skill gets used

There are two ways:

1. **Automatically.** You describe your task ("this test fails only on CI") and the agent matches it against the skill descriptions, loading `debug` on its own.
2. **By name.** You call a skill directly when you know what you want:

| Tool | Call a skill by name | Notes |
|---|---|---|
| Claude Code (plugin) | `/agent-powerups:debug` or `/agent-powerups-llm:rag-tune` | Plugin skills are namespaced |
| Claude Code (installer) | `/debug` | |
| Codex CLI | `$debug`, or pick from `/skills` | |
| Antigravity (`agy`) | `/debug` | Run `/skills reload` after installing |
| OpenCode | mention it, e.g. "use the debug skill" | OpenCode loads skills through its skill tool |

Anything you type after the skill name is the input. `/agent-powerups:research how do vector DBs handle deletes` researches that question.

### Manual-only skills
Four skills take real actions, so they should never start on their own: `iterate`, `delegate`, `council` and `scope-lock`. They are marked `disable-model-invocation: true`, which Claude Code and OpenCode respect. In tools that ignore that flag, each of these skills tells the agent to describe what it would do and ask you first.

## 3. Sub-agents

Sub-agents are focused helpers with their own instructions and their own limited tool access:

| Agent | Job | Access |
|---|---|---|
| `bug-hunter` | correctness bugs, each with a failure scenario | read-only |
| `security-reviewer` | injection, authorization, secrets, unsafe input handling, prompt injection | read-only |
| `performance-reviewer` | queries in loops, blocking I/O, unbounded growth | read-only |
| `test-writer` | tests in the project's own framework | can edit |
| `architect` | design options, a recommendation and a diagram | read-only |
| `llm-architect` | model tiers, routing, caching, fallbacks, budgets | read-only |
| `eval-analyst` | quality, cost and latency regressions between runs | read-only |

`deep-review` hands its correctness, security and performance passes to these agents **in parallel** when your tool supports sub-agents. When it doesn't, the same passes run one after another in the main conversation. You can also ask for an agent directly: "use the security-reviewer agent on src/auth".

The installer writes each agent in the tool's native format: Markdown for Claude Code, Antigravity and OpenCode, and TOML for Codex. Read-only status is enforced by Claude Code (the `tools` list) and by OpenCode (`permission: edit: deny`). In Codex and Antigravity it is stated in the agent's instructions.

## 4. The safety guard

`guard.py` is a single Python file with no dependencies. Your agent tool runs it **before** every shell command and file edit:

```mermaid
flowchart LR
    A[Agent wants to run a tool] --> H[Pre-tool hook]
    H --> G[guard.py reads the call as JSON]
    G -->|safe| OK[exit 0: tool runs]
    G -->|dangerous| B[exit 2 + reason on stderr]
    B --> R[Tool is blocked; the agent reads the reason and asks you instead]
```

**What it checks:**
- **Shell commands** are split into tokens, so text inside quotes never triggers a git rule. Blocked:
  - a recursive delete of `/`, top-level system folders, `~`, `$HOME`, `..` or `*`
  - a force push (including `+branch`; `--force-with-lease` is allowed)
  - `reset --hard`, `clean -f`, discarding all changes, dropping stashes
  - destructive SQL
  - writing to disk devices
  - `chmod 777`
- **Commits.** Before `git commit`, it scans what is about to be committed for API keys, tokens and private keys. That includes `commit -a` and `git add … && git commit`, where files get staged after the hook runs.
- **File edits.** Edits to `.env` files (`.env.example` is allowed), keys and certificates are blocked, as are edits outside a directory you locked with `scope-lock`. Paths are resolved through symlinks first.
- **Reads** are never blocked.

**Opt-in rules** live in `.powerups.json` at your project root:

```json
{
  "guards": {
    "protect_default_branch": true,
    "uv_only": true,
    "migration_lock": ["migrations/", "alembic/versions/"],
    "autoformat": true
  }
}
```

| Option | Effect |
|---|---|
| `protect_default_branch` | No file edits while on `main`, `master` or `trunk` |
| `uv_only` | Blocks `pip install` in projects that use uv |
| `migration_lock` | Existing migration files can't be edited; new ones can be created |
| `autoformat` | After an edit, runs ruff, prettier, gofmt or rustfmt if one is already installed (Claude Code and Codex) |

**Where it runs:**

| Tool | How the guard is wired |
|---|---|
| Claude Code | The plugin's `hooks/hooks.json`, or the installer adds it to your settings |
| Codex | The installer adds it to `~/.codex/hooks.json`. Approve it once with `/hooks` |
| OpenCode | An experimental plugin calls the same `guard.py` |
| Antigravity | Not wired yet |

**Limits, stated plainly.** The guard is an accident net, not a security boundary. A determined command can still write anywhere, so the guard matches common patterns. If the guard itself fails (bad input, or a missing Python), it lets the action through and says so. It will not freeze your agent. Run `python3 plugins/core/hooks/guard.py --self-test` to see every case it covers.

## 5. What the installer changes

`./install.sh` (or `python scripts/install.py` on Windows) does the following:

- **Skills.** Copies each skill folder into each tool's skills directory and puts a `.agent-powerups` marker file inside it. The marker is how the installer knows the folder is its own.
- **Agents.** Writes each agent in the tool's format, tagged as installed by agent-powerups.
- **Guard.** Copies `guard.py` to `~/.agent-powerups/` and adds hook entries to the Claude and Codex settings files. Before changing a settings file, it saves a `.bak` copy. It writes the new file atomically, so it never leaves a half-written file.
- **Leaves alone:**
  - anything it didn't create, such as a skill with the same name that you wrote yourself
  - symlinks belonging to other installers
  - settings files it can't parse
- **`--uninstall`.** Removes only what carries its marker or tag, only for the tools you name, and restores your settings files to how they were.

Exact folders for every tool are in [COMPATIBILITY.md](COMPATIBILITY.md).

## 6. Files the skills create in your project

Skills save their work where you and future sessions can find it:

| Path | Written by |
|---|---|
| `docs/brainstorms/<slug>.md` | `brainstorm` |
| `docs/council/<slug>.md` | `council` |
| `docs/research/<slug>.md` | `research` |
| `docs/specs/<feature-slug>.md` | `write-spec` |
| `docs/issues/<feature-slug>/NN-<slug>.md` | `slice` |
| `docs/handoffs/<date>-<slug>.md` | `handoff` |
| `docs/agent-specs/<name>.md` | `agent-design` |
| `docs/DECISIONS.md`, `docs/GLOSSARY.md` | `interrogate` (docs mode), `learn`, `sync-docs` |
| `docs/GOTCHAS.md` | `learn` |
| `EXPERIMENT.md`, `ports.env` (in the experiment worktree) | `experiment` |
| `.powerups/scope-lock`, `.powerups/iterate-<slug>.tsv` | `scope-lock`, `iterate` (local state; add `.powerups/` to `.gitignore`) |

No skill pushes or publishes on its own, and no skill commits to your current branch. Changes stay in your working tree until you decide. Three skills use git deliberately, always on a branch of their own:
- **`iterate`** commits each step on an `iterate/<slug>` branch, so a step that doesn't help can be reverted cleanly.
- **`delegate`** lets the other agent work on a `delegate/<slug>` branch in a separate worktree. It merges into your branch only if you choose "merge".
- **`slice`** creates tracker issues only when you ask, and `new-project` only *offers* to make the first commit.
