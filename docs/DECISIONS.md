# Decisions

Status: current · Owner: maintainer · Verified against code: 2026-11-30

Append new entries. Never rewrite old ones; mark them `reversed by D-NNN`.

## D-001 [2026-11-30] – Every skill is original and checked by a validator
- **Status**: live
- **Problem / trigger**: Agent skill collections often break when tools change, contradict their own docs, or carry text the authors can't relicense.
- **Chosen and why**: All 32 skills, 7 agents and the guard are written for this project, in one house style (`CONTRIBUTING.md`). `scripts/validate.py` enforces the mechanical rules in CI.
- **Pass/fail gate**: `scripts/validate.py` passes, and so does `guard.py --self-test`.
- **Where in code**: `plugins/`, `scripts/validate.py`, `.github/workflows/ci.yml`.

## D-002 [2026-11-30] – Two packs: `core` (any stack) and `llm` (LLM-app engineering)
- **Status**: live
- **Problem / trigger**: Stack-specific rules (one web framework, one package manager, one database) make a skill set useless for most people.
- **Options considered**: LLM-only; general-only; a general core plus an optional LLM pack.
- **Chosen and why**: A core plus an LLM pack. Core is language-neutral and detects the project's own commands. The LLM pack holds the specialist work.
- **Trade-offs accepted**: There are two plugins to version.
- **Where in code**: `plugins/core/`, `plugins/llm/`.

## D-003 [2026-11-30] – One SKILL.md per skill, shared by every agent tool
- **Status**: live
- **Problem / trigger**: The project must work in Claude Code, Codex CLI, Antigravity (`agy`) and OpenCode.
- **Chosen and why**: Follow the open Agent Skills format.
  - Frontmatter is limited to `name` and `description`, plus `disable-model-invocation` on four action skills. Tools that don't support that key ignore it.
  - Claude Code installs skills through the plugin marketplace. `scripts/install.py` copies the same folders into each other tool's skills directory and converts the agents.
  - Skill bodies never name a tool's internal API.
- **Trade-offs accepted**: Some features only work in some tools (hooks, sub-agent fan-out, manual-only skills). Every skill degrades gracefully, and the action skills ask before running.
- **Where in code**: `plugins/*/skills/`, `scripts/install.py`, `docs/COMPATIBILITY.md`.

## D-004 [2026-11-30] – Hooks: safety on by default, opinions opt-in
- **Status**: live
- **Chosen and why**: A single Python guard with no third-party dependencies.
  - Universal guards are on by default.
  - Opinionated ones are opt-in through `.powerups.json` in the project: protecting the default branch, uv-only, a migration lock, and auto-format.
  - A block exits with code 2 and writes the reason to stderr, so the agent sees it.
- **Trade-offs accepted**: Pattern-based guards are an accident net, not a security boundary.
- **Where in code**: `plugins/core/hooks/guard.py`, `plugins/core/hooks/hooks.json`.

## D-005 [2026-11-30] – No app template in the repo
- **Status**: live
- **Chosen and why**: A checked-in template goes stale. The `new-project` skill generates a scaffold when someone asks for one, and checks dependency versions against live docs at that point.
- **Where in code**: `plugins/core/skills/new-project/`.

## D-006 [2026-11-30] – No hard-coded model IDs, prices or versions in skills
- **Status**: live
- **Problem / trigger**: Model IDs and prices go stale within months.
- **Chosen and why**: Skills name capability tiers ("small/fast", "frontier") and tell the agent to check the provider's current list. External CLIs use their own default model unless the user names one. `validate.py` rejects known stale IDs.

## D-007 [2026-11-30] – Security hardening after review
- **Status**: live
- **Problem / trigger**: A security review of guard.py and install.py found several problems:
  - **Guard, classification and scanning:**
    - Reads (Codex and OpenCode send every tool) were treated as writes, so reading `.env` was blocked.
    - `git commit -a` skipped the secret scan.
    - Codex `apply_patch` edits bypassed the file checks.
  - **Guard, bypasses:**
    - Symlinks bypassed the scope lock.
    - `rm -r -f /`, `"$HOME"`, `~/*` and `push +ref` slipped past the regex checks.
  - **Installer:**
    - Settings writes were not atomic, and invalid JSON crashed the install halfway through.
    - Read-only agents became writable in OpenCode.
  - **CI:** the workflow ran with default token permissions.
- **Chosen and why**:
  - **Guard:**
    - Tools are classified by name. Reads are never checked.
    - Shell commands are tokenised with shlex.
    - The paths in an `apply_patch` are parsed.
    - `realpath` is used for the scope lock, and `.powerups/` is exempt so the lock can be lifted.
    - `commit -a` scans `git diff HEAD`.
    - Config types are coerced.
    - The guard fails open, but says so on stderr.
  - **Installer:**
    - Settings are written atomically with `os.replace`.
    - Bad or unexpected settings are skipped with a message.
    - The guard path is shell-quoted.
    - Uninstall restores the file exactly.
    - Symlinked skills are skipped.
    - OpenCode read-only agents get `permission: edit: deny`.
  - **CI:** `permissions: contents: read`.
- **Evidence**:
  - `guard.py --self-test`: 34 shell cases plus normalise, patch, symlink, scope-lock and config cases.
  - Installer round trip in a throwaway HOME: bad JSON, a symlinked skill and an existing hook.
- **Trade-offs accepted**: The guard is still an accident net. Shell commands can write anywhere, and the Codex/OpenCode payload shapes come from docs, not from a live capture.
- **Where in code**: `plugins/core/hooks/guard.py` (`normalise`, `rm_danger`, `commit_args`, `check_write`), `scripts/install.py` (`read_settings`, `write_atomic`, `render_agent`).

## D-008 [2026-11-30] – Fixes from the pre-publication review
- **Status**: live
- **Problem / trigger**: An independent review before publishing found these problems:
  - **Guard:**
    - It blocked the experiment skill's own `.env.ports` file.
    - It missed secrets in `git add -A && git commit`, and missed `sudo git push -f`.
    - It falsely blocked `git rm -r --cached .`, and commit messages that mention `reset --hard`.
  - **Installer:**
    - Two agents could not be uninstalled, because the ownership tag sat past the first 400 characters.
    - `--uninstall` ignored `--tool` and `--project`.
    - Autoformat was never wired outside the plugin.
    - Files weren't read and written as UTF-8 on Windows.
    - `python3` was hard-coded.
  - **CI:** never tested Python 3.9.
- **Chosen and why**:
  - **Guard:** one `git_sub` token parser drives every git rule, so quoted text never triggers them. SQL rules stay text-based on purpose. A `git add` earlier in the same command makes the secret scan cover the worktree and new files. The experiment ports file is renamed `ports.env`.
  - **Installer:** the hooks are merged per event, and the PostToolUse autoformat hook is added. Uninstall is scoped to the selected tools. Files are read and written as UTF-8. The hook command falls back from `python3` to `python`. A settings file the installer created is removed on uninstall.
  - **CI:** the matrix runs Python 3.9, 3.14 and 3.15 on all three operating systems, with warnings treated as errors.
- **Evidence**: The guard self-test covers these cases with a real temporary git repo. Every check passes on Python 3.9.6, 3.14.6, 3.15.2 and 3.16.0a2 with `-W error`. Installer round trips ran in a throwaway HOME.
- **Where in code**: `guard.py` (`git_sub`, `git_danger`, `find_secret`), `install.py` (`guard_command`, `merge_hooks`, `unmerge_hooks`).

## D-009 [2026-11-30] – CI: drop Python 3.9 on Ubuntu; move to Node 24 actions
- **Status**: live
- **Problem / trigger**: The first CI run on GitHub failed one job of nine: `ubuntu-latest` is now Ubuntu 26.04, which has no Python 3.9 build ("The version '3.9' with architecture 'x64' was not found for Ubuntu 26.04"). GitHub also warned that `actions/checkout@v4` and `actions/setup-python@v5` target the deprecated Node.js 20.
- **Chosen and why**: Exclude only Ubuntu + 3.9. Python 3.9 stays covered on macOS, where it ships as the system Python, and on Windows. Move to `actions/checkout@v5` and `actions/setup-python@v6` (Node 24).
- **Evidence**: In that first run, all of our own checks passed on the 8 remaining combinations, including the first-ever Windows run.
- **Where in code**: `.github/workflows/ci.yml`.
