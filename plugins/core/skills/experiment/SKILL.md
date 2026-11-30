---
name: experiment
description: >-
  Manages parallel experiments as isolated git worktrees: `experiment new <name>` creates a
  branch, worktree, free ports and a hypothesis file; `experiment compare` puts results side
  by side; `experiment clean` lists stale experiments and removes them only on confirmation.
  Use when the user wants to try an alternative approach in parallel, A/B a config, or tidy
  up old experiment worktrees.
---

# Experiment

Trying an idea on the main branch muddles the results and puts the user's work at risk. Each experiment here lives in its own git worktree on its own branch, with its own environment file, ports and logs. It starts with a written hypothesis and the metrics that will judge it, so comparing experiments means reading numbers, not memories.

**Not for:** an automated "change → measure → keep or revert" loop on a single metric (use `iterate`).

Read the subcommand the user gave: `new <name>`, `compare [names…]`, or `clean`.

## `experiment new <name>`

1. **Check the name** is a lowercase slug and that the branch `exp/<name>` doesn't already exist.
2. **Find free ports**, if the app listens on any. For each default port the project uses (look in `.env.example`, compose files and config), probe upward until one is free:
   ```bash
   in_use() {  # use whichever probe exists; never assume a port is free just because a tool is missing
     if command -v lsof >/dev/null; then lsof -iTCP:"$1" -sTCP:LISTEN >/dev/null 2>&1
     elif command -v ss >/dev/null; then ss -ltn "sport = :$1" | grep -q LISTEN
     else python3 -c "import socket,sys; s=socket.socket(); sys.exit(0 if s.connect_ex(('127.0.0.1',$1))==0 else 1)"; fi
   }
   free_port() { p=$1; while in_use "$p"; do p=$((p+1)); done; echo "$p"; }
   ```
3. **Create the worktree** from the current commit. Leave the user's tree untouched, and never stash:
   ```bash
   git worktree add "$(git rev-parse --show-toplevel)/../exp-<name>" -b "exp/<name>"
   ```
   Uncommitted changes in the main tree are not carried over. Tell the user this.
4. **Isolate the environment** inside the worktree:
   - write the assigned ports to `ports.env` in the worktree (for example `API_PORT=8001`), not to `.env`, which holds secrets and is protected by the agent-powerups safety guard (it blocks edits to `.env` files). Tell the user to load it alongside their own `.env` (for example `set -a; . ./ports.env; set +a`, or an extra `env_file` entry in compose)
   - install dependencies with the project's own command
   - create a `logs/` folder that only this experiment writes to
   - if there's a compose file, use a distinct compose project name (`COMPOSE_PROJECT_NAME=exp-<name>`)
5. **Write `EXPERIMENT.md`** in the worktree root:
   ```markdown
   # Experiment: <name>
   Hypothesis: <what you expect and why>
   Change vs baseline: <what differs>
   Metrics: <how success is measured, with commands>
   Ports: <service: port>
   Status: running   ·   Started: <date>
   ## Results
   ```
   Ask the user for the hypothesis and metrics if they haven't given them.
6. **Report** the path, the branch, the ports and how to run it.

## `experiment compare [names…]`

1. List the experiments with `git worktree list --porcelain`, filtering to `exp/*` branches, plus the main tree as the baseline.
2. For each one, read `EXPERIMENT.md` (hypothesis and metrics). Then either run the metric commands it lists, or summarise its logs: request count, error rate, p50/p95 latency, cost, quality scores, whatever the project records.
3. Diff the configuration against the baseline: `git diff <base>...exp/<name> --stat`, plus the changed config values.
4. Present the results:
   ```
   | Metric        | baseline | exp-a        | exp-b        | Best  |
   |---------------|----------|--------------|--------------|-------|
   | p95 latency   | 4.2s     | 3.1s (−26%)  | 5.8s (+38%)  | exp-a |
   ```
   Then give a recommendation that weighs the trade-offs, and say how confident you are given the sample sizes.
5. If the user picks a winner, give them the merge steps but don't run them unprompted.

## `experiment clean`

1. For each `exp/*` worktree, collect:
   - age of the last commit
   - disk usage (`du -sh`)
   - uncommitted file count
   - whether its branch is merged (`git branch --merged <base>`)
   - whether any of its containers are running
2. Show a table, and mark as **stale** any experiment with no commits in 14 or more days, a clean tree and nothing running.
3. Ask the user which ones to remove. For each one confirmed:
   - stop its containers, if any
   - `git worktree remove <worktree-path>` (the exact path shown by `git worktree list`)
   - `git branch -d exp/<name>`. This refuses unmerged work. If it refuses, report that and leave the branch alone, unless the user explicitly says to delete unmerged work.
4. Show `git worktree list` afterwards.

## Rules
- Never stash, reset or switch branches in the user's main tree.
- Never remove a worktree or branch without the user's confirmation, and never delete a branch with unmerged commits unless they explicitly say so.
- Each experiment writes only to its own logs and ports.
