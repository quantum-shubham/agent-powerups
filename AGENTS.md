# Working on agent-powerups

This repo *is* a set of skills, sub-agents and hooks. Read before you change anything:

- [README.md](README.md): what ships and how it installs.
- [CONTRIBUTING.md](CONTRIBUTING.md): the skill format and writing rules. Follow them exactly.
- [docs/DECISIONS.md](docs/DECISIONS.md): why the repo is shaped this way. Append; never rewrite.
- [docs/COMPATIBILITY.md](docs/COMPATIBILITY.md): per-tool paths and formats.
- [docs/SKILLS.md](docs/SKILLS.md) and [docs/HOW-IT-WORKS.md](docs/HOW-IT-WORKS.md): the user-facing guide. When a skill's behaviour changes, update its section in the same change.

Layout: `plugins/core` and `plugins/llm` (each a Claude Code plugin with `skills/`, `agents/`, and in core also `hooks/`); `scripts/` (validator, installer); `integrations/` (per-tool adapters).

Before finishing any change, run:
```bash
python3 scripts/validate.py
python3 plugins/core/hooks/guard.py --self-test
python3 scripts/install.py --dry-run
```

Code wins over docs. If a doc disagrees with the code, fix the doc in the same change, or flag the disagreement.
