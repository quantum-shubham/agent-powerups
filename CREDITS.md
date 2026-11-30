# Credits

Every file in agent-powerups is written for this project. No prose is copied from any of the sources below. Good ideas still deserve thanks. These are the people and projects whose thinking shaped ours.

## Ideas we built on

| Idea | Our skills | Thanks to |
|---|---|---|
| The project this one grew out of: an LLM-engineering skill pack, safety hooks, a multi-model brainstorm panel, keep/adapt/discard repo analysis, and worktree experiments | `council`, `teardown`, `experiment`, `brainstorm`, `research`, `preflight`, the `llm` pack, `guard.py` | [arjunfzk/claude-code-custom-power-setup](https://github.com/arjunfzk/claude-code-custom-power-setup) |
| Questioning a plan one decision at a time; specs from conversation; thin vertical-slice tickets; feedback-loop-first debugging; throwaway prototypes; zooming out; handoff notes | `interrogate`, `write-spec`, `slice`, `debug`, `spike`, `map`, `handoff`, `test-first`, `deepen` | Matt Pocock: [mattpocock/skills](https://github.com/mattpocock/skills) |
| Deep modules: a lot of behaviour behind a small interface | `deepen` | John Ousterhout, *A Philosophy of Software Design* |
| Red, green, refactor | `test-first` | Kent Beck, *Test-Driven Development: By Example* |
| An autonomous loop that keeps a change only if a metric improves | `iterate` | Andrej Karpathy: [karpathy/autoresearch](https://github.com/karpathy/autoresearch) |
| A directory edit lock; a second opinion from another model's CLI; handing work to another agent | `scope-lock`, `cross-check`, `delegate` | Garry Tan: [garrytan/gstack](https://github.com/garrytan/gstack) |
| A low-token reply mode | `terse` | Julius Brussee: [JuliusBrussee/caveman](https://github.com/JuliusBrussee/caveman) |
| Turning session discoveries into lasting knowledge | `learn` | The Claudeception project |

## Standards and tools we build on

| What | How we use it |
|---|---|
| [Agent Skills](https://agentskills.io) open format | The format of every `SKILL.md` |
| [Claude Code](https://code.claude.com/docs) plugins, hooks and sub-agents (Anthropic) | The plugin, marketplace and hook formats |
| [Codex CLI](https://github.com/openai/codex) (OpenAI), [Antigravity](https://antigravity.google) (Google), [OpenCode](https://opencode.ai) | Target tools. The installer writes their native skill and agent formats |
| Python standard library | The guard, installer and validator need no other dependencies |
| GitHub Actions | CI |

If your work influenced this project and is missing here, or you'd like it described differently, please open an issue.
