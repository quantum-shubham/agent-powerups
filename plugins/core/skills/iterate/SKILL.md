---
name: iterate
description: >-
  Runs a bounded, metric-driven improvement loop: make one small change, verify it, measure
  it, keep it if the number improved and revert it if not, logging every attempt. Use when
  the user wants to "iterate until", "keep improving", raise coverage, cut latency or bundle
  size, or optimise any goal that a command can measure.
disable-model-invocation: true
---

# Iterate

When "better" is a number, the agent shouldn't judge its own changes. The measurement decides. Each iteration makes one atomic change on a dedicated branch and runs the verify command, then the metric command. The change survives only if the number moves the right way. Every attempt is committed and logged, so the git history records what was tried and what worked.

**Not for:** goals with no command that measures them (use `brainstorm` or `deep-review`), or a single known fix (just do it).

## Steps

### 1. Agree the setup
Get every field below before starting. Ask the user for anything that's missing.

| Field | Example |
|---|---|
| Goal | "line coverage ≥ 85%" |
| Scope | globs you may edit, such as `src/**` |
| Metric command | prints one number, e.g. `npm test -- --coverage \| grep -oE 'All files[^0-9]*[0-9.]+' \| grep -oE '[0-9.]+$'` |
| Direction | `higher` or `lower` |
| Verify command | must exit 0 for a change to count, e.g. the test suite |
| Guard command (optional) | must also stay green, e.g. the linter |
| Max iterations | default **20**; never unbounded unless the user explicitly asks |
| Target (optional) | stop early when the metric reaches it |

### 2. Prepare
1. Check that the working tree is clean (`git status --porcelain`). If it isn't, stop and ask the user to commit or move their changes. Never stash them yourself.
2. Create the branch: `git switch -c iterate/<slug>`.
3. Establish the baseline. Run verify and stop if it already fails. Run the metric command and confirm it prints a single number. Record that number as iteration 0.
4. Create `.powerups/iterate-<slug>.tsv` with this header: `iter	commit	metric	delta	status	change`.

### 3. The loop (each iteration)
1. **Review.** Read the TSV log and `git log --oneline -15`. Don't repeat a change that was already reverted.
2. **Pick one change.** One idea, as small as possible, inside the scope only. Prefer simple changes.
3. **Apply and commit** only the files you touched:
   ```bash
   git add <exact files>   # never `git add -A`
   git commit -m "iterate(<n>): <what changed>"
   ```
   Immediately record the new commit's literal hash (`git rev-parse --short HEAD`) for this iteration's TSV row. A revert range must use recorded hashes, never a shell variable.
4. **Verify**, then **guard**, then **measure**.
5. **Decide**:

| Result | Action | Log status |
|---|---|---|
| Verify and guard pass, metric improved | keep; this becomes the new best | `keep` |
| Metric the same or worse | `git revert --no-edit HEAD` | `discard` |
| Verify or guard fails | up to 2 quick fix attempts in follow-up commits, then revert the whole run of commits: `git revert --no-edit <first-commit-of-this-iteration>^..HEAD`, using the literal hash you logged | `revert` |

6. **Log** one TSV row for every iteration, whatever the outcome.
7. Every 5 iterations, print a progress line: baseline, current best, kept/total.

### 4. Stop when
- the max iteration count is reached,
- the target is met,
- **5 iterations in a row** don't improve the metric (stop and suggest a different approach to the user),
- or the user interrupts.

## Output
```
Iterate: <goal>   branch iterate/<slug>
Baseline <x>  →  Best <y> (<delta>, iteration <n>)
Kept <k>/<total>  ·  log: .powerups/iterate-<slug>.tsv
Top wins: <change> (+d), <change> (+d)
Next: review the branch, then merge or squash it into your working branch.
```

## Rules
- Manual-only: start this skill only when the user invoked it by name. If you picked it up on your own, describe what it would do and ask before running anything.
- The number decides. Your opinion of a change never overrides the metric.
- Only edit inside the scope. Leave unrelated changes alone.
- Undo with `git revert`, never `git reset --hard`. History is the memory of the loop.
- Never merge the iterate branch yourself. That's the user's call.
