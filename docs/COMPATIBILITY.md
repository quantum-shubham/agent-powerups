# Compatibility

Status: current · Verified against tool docs: 2026-11-30 · Recheck before each release, because these paths move often.

## Where each tool reads things

| | Claude Code | Codex CLI | Antigravity (`agy`) | OpenCode v2 |
|---|---|---|---|---|
| Skills, user | `~/.claude/skills/` (or `$CLAUDE_CONFIG_DIR/skills`) | `~/.agents/skills/` | `~/.gemini/config/skills/` | `~/.config/opencode/skills/` (also reads `~/.claude/skills`, `~/.agents/skills`) |
| Skills, project | `.claude/skills/` | `.agents/skills/` | `.agents/skills/` | `.agents/skills/`, `.opencode/skills/`, `.claude/skills/` |
| Agents | `~/.claude/agents/*.md` | `~/.codex/agents/*.toml` (`name`, `description`, `developer_instructions`) | `~/.gemini/config/agents/*.md` | `~/.config/opencode/agents/*.md` (`mode: subagent`) |
| Instructions file | `CLAUDE.md` | `AGENTS.md` | `AGENTS.md` / `GEMINI.md` | `AGENTS.md` (falls back to `CLAUDE.md`) |
| Pre-tool hook | `settings.json` `hooks.PreToolUse`; block = exit 2 + stderr | `~/.codex/hooks.json`, same schema; block = exit 2 + stderr; approve once via `/hooks` | `hooks.json`; block = `{"decision":"deny"}` on stdout | TypeScript plugin, `ctx.tool.hook("execute.before")`; block = throw |
| Manual-only skills | `disable-model-invocation: true` | not supported (the skill asks first) | not documented (the skill asks first) | `disable-model-invocation: true` |

## How agent-powerups maps onto them

- **Skills.** One folder per skill. The frontmatter has `name` and `description`, plus `disable-model-invocation` on four skills; other tools ignore it. `scripts/install.py` copies the folders into the paths above. The Claude Code plugin loads them straight from `plugins/*/skills`.
- **Agents.** They are written once in Claude format (`plugins/*/agents/*.md`), and the installer renders the Codex TOML, Antigravity and OpenCode versions.
- **Guard.** `plugins/core/hooks/guard.py` reads either input shape:
  - Claude/Codex: `tool_name` + `tool_input`
  - OpenCode: `tool` + `args`

  The Claude plugin wires it through `plugins/core/hooks/hooks.json`. The installer adds it to `~/.codex/hooks.json` and installs `integrations/opencode/agent-powerups` (experimental).
- **Not yet supported.** The Antigravity hooks. Their tool names (`run_command` and others) and argument fields aren't documented well enough to block reliably. Contributions with a verified payload sample are welcome.

## Sources
- Agent Skills spec: https://agentskills.io/specification
- Claude Code: https://code.claude.com/docs/en/skills.md, …/sub-agents.md, …/hooks.md, …/plugins/publish.md
- Codex: https://learn.chatgpt.com/docs/build-skills, …/agent-configuration/subagents.md, …/hooks
- Antigravity: https://antigravity.google/docs/skills, …/subagents, …/hooks
- OpenCode: https://opencode.ai/docs/skills/, …/agents/, …/build/plugins/server, …/migrate-v1/
