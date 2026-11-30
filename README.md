<div align="center">

# agent-powerups

**Make your coding agent work like a careful senior engineer.**

32 skills, 7 sub-agents and a working safety guard. One set of files works in **Claude Code, Codex, Antigravity and OpenCode**.

[![CI](https://github.com/quantum-shubham/agent-powerups/actions/workflows/ci.yml/badge.svg)](https://github.com/quantum-shubham/agent-powerups/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
![Skills](https://img.shields.io/badge/skills-32-8A2BE2)
![Python](https://img.shields.io/badge/python-3.9%2B-3776AB)
![Works with](https://img.shields.io/badge/works%20with-Claude%20Code%20·%20Codex%20·%20Antigravity%20·%20OpenCode-black)

[Quick start](#quick-start) · [Skills](#the-skills) · [Skill guide](docs/SKILLS.md) · [How it works](docs/HOW-IT-WORKS.md) · [Safety guard](#safety-guard) · [FAQ](#faq)

</div>

---

## Why agent-powerups

Coding agents are fast. They are also quick to guess, patch symptoms, skip tests, and occasionally run `git reset --hard` on your afternoon. agent-powerups gives them the habits that prevent this:

- **Evidence before action.**
  - `debug` won't change code until it has a command that reproduces the bug.
  - `iterate` keeps a change only if a metric improves.
  - `deep-review` tries to disprove each finding before reporting it.
- **A process for the whole lifecycle.** It runs from a fuzzy idea, through a spec and thin slices of work, to test-first code, review and a release check.
- **A guard that actually fires.** It blocks destructive commands, secrets in commits and edits to `.env` before they happen, and tells the agent why.
- **Portable by design.** Each skill is a plain [Agent Skills](https://agentskills.io) folder. Nothing is tied to one tool's internals, and there are no hard-coded model names or versions to go stale.

## Quick start

### Claude Code: install as a plugin (recommended)

```text
/plugin marketplace add quantum-shubham/agent-powerups
/plugin install agent-powerups@agent-powerups
/plugin install agent-powerups-llm@agent-powerups     # optional: LLM-app engineering pack
```

Then try `/agent-powerups:debug`, or simply describe a bug. The safety guard turns on automatically.

### Codex, Antigravity, OpenCode, or Claude Code without plugins

```bash
git clone https://github.com/quantum-shubham/agent-powerups
cd agent-powerups
./install.sh                          # every detected tool, both packs, user-level
```

| Common options | |
|---|---|
| `--tool codex opencode` | Only the tools you name (`claude`, `codex`, `agy`, `opencode`) |
| `--pack core` | Only the core pack (`core`, `llm`) |
| `--project` | Install into the current project instead of your home folder |
| `--no-hooks` | Skills and agents only, without the safety guard |
| `--dry-run` | Show every change without making it |
| `--uninstall` | Remove only what agent-powerups added |

**Notes:**
- **Windows:** use `python scripts\install.py` with the same options.
- **Already using the Claude Code plugin?** Add `--tool codex agy opencode` so nothing loads twice.
- **Codex** asks before running new hooks. Run `/hooks` once to approve them.
- **Requirements:** Python 3.9 or newer, with no packages to install. Tested on 3.9 (the version built into macOS), 3.14, 3.15 and the 3.16 preview.

## The skills

Each skill has a full explanation, with steps, output, an example and safety notes, in the **[skill guide](docs/SKILLS.md)**.

### Core pack: works with any language or stack

**Think**
| Skill | What you get |
|---|---|
| [`brainstorm`](docs/SKILLS.md#brainstorm) | 3–5 genuinely different approaches, grounded in prior art, with one firm recommendation |
| [`interrogate`](docs/SKILLS.md#interrogate) | Your plan questioned one decision at a time, each with a suggested answer. Can maintain a glossary and decision log as it goes |
| [`research`](docs/SKILLS.md#research) | Multi-round research with a confidence score per round and a cited report |
| [`teardown`](docs/SKILLS.md#teardown) | Keep / adapt / skip analysis of another repository, measured against your project |
| [`council`](docs/SKILLS.md#council) | Several AI models propose independently, critique each other and converge, with disagreements kept visible |

**Plan**
| Skill | What you get |
|---|---|
| [`write-spec`](docs/SKILLS.md#write-spec) | A spec written from the conversation so far, without re-interviewing you |
| [`slice`](docs/SKILLS.md#slice) | Thin end-to-end slices you can ship one by one, optionally as tracker issues |
| [`spike`](docs/SKILLS.md#spike) | Throwaway code that answers one design question, then is deleted or absorbed |

**Build**
| Skill | What you get |
|---|---|
| [`test-first`](docs/SKILLS.md#test-first) | Red → green → refactor, one behaviour at a time, mocking only at real boundaries |
| [`reuse-scan`](docs/SKILLS.md#reuse-scan) | Existing code and dependencies found before anything new is written |
| [`new-project`](docs/SKILLS.md#new-project) | A fresh project for any stack, using official init commands and current versions |
| [`iterate`](docs/SKILLS.md#iterate) | A bounded loop on its own branch: change → verify → measure → keep or revert |
| [`experiment`](docs/SKILLS.md#experiment) | Parallel experiments in git worktrees, with free ports, a hypothesis and a side-by-side comparison |

**Fix and understand**
| Skill | What you get |
|---|---|
| [`debug`](docs/SKILLS.md#debug) | A reproducible signal, ranked hypotheses, a root-cause fix and a regression test |
| [`map`](docs/SKILLS.md#map) | A read-only map of unfamiliar code: entry points, call paths, data flow |
| [`deepen`](docs/SKILLS.md#deepen) | Shallow, chatty modules found and redesigned into deep ones, with you |

**Check**
| Skill | What you get |
|---|---|
| [`deep-review`](docs/SKILLS.md#deep-review) | Six review lenses, each finding verified, ranked by severity with file and line |
| [`cross-check`](docs/SKILLS.md#cross-check) | A read-only second opinion from a *different* AI CLI, reconciled with yours |
| [`preflight`](docs/SKILLS.md#preflight) | Tests, lint, types, build, staged secrets and debug leftovers, as a PASS/FAIL table |

**Hand off and remember**
| Skill | What you get |
|---|---|
| [`delegate`](docs/SKILLS.md#delegate) | A scoped task sent to another agent CLI in its own worktree, with the diff reviewed together |
| [`handoff`](docs/SKILLS.md#handoff) | A one-screen note so a fresh session can continue the work |
| [`learn`](docs/SKILLS.md#learn) | This session's non-obvious lessons, saved where future sessions will read them |
| [`sync-docs`](docs/SKILLS.md#sync-docs) | Every doc claim checked against the code, and drifted docs fixed |

**Control**
| Skill | What you get |
|---|---|
| [`scope-lock`](docs/SKILLS.md#scope-lock) | Edits limited to one directory for the rest of the session |
| [`terse`](docs/SKILLS.md#terse) | Compact engineering-notes replies, with full precision for warnings |

### LLM pack: for building LLM apps and AI agents

| Skill | What you get |
|---|---|
| [`agent-design`](docs/SKILLS.md#agent-design) | The simplest agent pattern that works: state, nodes, failure modes, guardrails, eval targets, diagram |
| [`llm-standards`](docs/SKILLS.md#llm-standards) | Rules for code that calls models: limits, timeouts, safe retries, structured output, token budgets, logging, streaming, RAG |
| [`llm-cost`](docs/SKILLS.md#llm-cost) | A spend audit or a cost-aware design: routing, caching, batching, output caps |
| [`llm-logs`](docs/SKILLS.md#llm-logs) | Failures, latency, cost spikes, token waste and grounding checks from your logs |
| [`rag-tune`](docs/SKILLS.md#rag-tune) | Retrieval quality measured on a labelled query set, then improved one change at a time |
| [`prompt-tune`](docs/SKILLS.md#prompt-tune) | Prompt changes judged against an eval set, with the winners kept and versioned |
| [`agent-eval`](docs/SKILLS.md#agent-eval) | Tests for trajectories, guardrails, loop exits, tool failures and grounding |

### Sub-agents

`bug-hunter` · `security-reviewer` · `performance-reviewer` · `test-writer` · `architect` · `llm-architect` · `eval-analyst`. These are focused helpers with limited access. `deep-review` runs reviewers in parallel when your tool supports sub-agents. Details are in the [skill guide](docs/SKILLS.md#sub-agents).

## Typical workflows

| Goal | Flow |
|---|---|
| Build a feature | `brainstorm` → `interrogate` → `write-spec` → `slice` → `test-first` (per slice) → `deep-review` → `preflight` |
| Fix a bug | `debug` → `deep-review` |
| Learn a codebase | `map` → `deepen` |
| Decide something important | `research` or `council` → `interrogate` |
| End of a session | `handoff` → `learn` |
| Improve an LLM app | `llm-logs` → `rag-tune` / `prompt-tune` → `agent-eval` |

## Safety guard

A dependency-free hook runs **before** every shell command and file edit. When it blocks something, the agent sees the reason and asks you instead.

| Always on | Opt-in via `.powerups.json` |
|---|---|
| Recursive delete of `/`, system folders, `~`, `$HOME`, `..` or `*` · force push, including `+branch` (`--force-with-lease` is allowed) · `reset --hard`, `clean -f`, discarding all changes, dropping stashes · destructive SQL · writes to disk devices · `chmod 777` · secrets in commits (including `commit -a` and `git add … && git commit`) · edits to `.env`, keys and certificates · scope lock | `protect_default_branch` · `uv_only` · `migration_lock` · `autoformat` |

```json
{ "guards": { "protect_default_branch": true, "autoformat": true } }
```

It is an accident net, not a security boundary. See [how the guard works](docs/HOW-IT-WORKS.md#4-the-safety-guard), or run `python3 plugins/core/hooks/guard.py --self-test`.

## Compatibility

| | Claude Code | Codex CLI | Antigravity (`agy`) | OpenCode |
|---|:---:|:---:|:---:|:---:|
| Skills | ✅ | ✅ | ✅ | ✅ |
| Sub-agents | ✅ | ✅ | ✅ | ✅ |
| Safety guard | ✅ | ✅ | planned | experimental |
| Manual-only skills enforced | ✅ | asks first | asks first | ✅ |

Install paths and formats per tool: [docs/COMPATIBILITY.md](docs/COMPATIBILITY.md).

## FAQ

<details>
<summary><b>Will 32 skills fill up my agent's context?</b></summary>

No. The agent sees only each skill's short description until a skill is used. The full instructions load on demand. [More on how skills load](docs/HOW-IT-WORKS.md#1-what-a-skill-is).
</details>

<details>
<summary><b>Can I install only some skills or tools?</b></summary>

Yes. Use `--pack core` or `--pack llm`, and `--tool claude|codex|agy|opencode`. With the Claude Code plugin, install only the plugin you want.
</details>

<details>
<summary><b>I already have a skill with the same name. Will it be overwritten?</b></summary>

No. The installer only replaces folders and files it created itself, which it recognises by a marker. Anything else is skipped and reported.
</details>

<details>
<summary><b>Does any skill commit or push without asking?</b></summary>

No skill pushes, and none commits to your current branch. `iterate` and `delegate` work on their own branches so that their changes can be reviewed or reverted. [Details](docs/HOW-IT-WORKS.md#6-files-the-skills-create-in-your-project).
</details>

<details>
<summary><b>How do I remove it?</b></summary>

`./install.sh --uninstall`, or `/plugin uninstall` in Claude Code. Your settings files are restored exactly as they were.
</details>

## Documentation

| Doc | What's in it |
|---|---|
| [Skill guide](docs/SKILLS.md) | Every skill and agent: how it works, what you get, examples |
| [How it works](docs/HOW-IT-WORKS.md) | Skill loading, sub-agents, the safety guard, the installer, files created |
| [Compatibility](docs/COMPATIBILITY.md) | Exact paths and formats for each tool, with sources |
| [Decisions](docs/DECISIONS.md) | Why the project is designed the way it is |
| [Contributing](CONTRIBUTING.md) | How to write a skill that passes review |

## Contributing

Ideas, fixes and new skills are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md), then check your change:

```bash
python3 scripts/validate.py && python3 plugins/core/hooks/guard.py --self-test
```

## Credits and license

Released under the [MIT License](LICENSE) by [quantum-shubham](https://github.com/quantum-shubham). Every file is written for this project. The people and projects whose ideas shaped it are thanked in [CREDITS.md](CREDITS.md).
