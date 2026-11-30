---
name: delegate
description: >-
  Hands a well-scoped coding task to another installed agent CLI that works in its own git
  worktree and branch, then reviews the resulting diff with the user before anything is
  merged. Use when the user says "delegate", "offload", "send this to codex/gemini/opencode",
  or wants work done in parallel without touching their current working tree.
disable-model-invocation: true
---

# Delegate

This skill sends a bounded task to another agent and lets it work out of the user's way. The other agent gets a fresh worktree on a new branch, so it never touches the user's checkout, stash or uncommitted work. When it finishes, you review its diff with the user and they choose what happens to it.

**Not for:** getting an opinion with no code changes (use `cross-check`), or tasks too vague to finish without back-and-forth. Write the task more precisely first.

## Steps

### 1. Pin down the task
Write a task brief the other agent can finish without asking anything:
- **Goal**: one sentence describing the outcome.
- **Files or areas in scope**, and what must not be touched.
- **Done when**: the test, command or behaviour that proves it works.
- **Project conventions** you already know: test command, style, commit format.

If you can't fill in "done when", ask the user before going on.

### 2. Pick the CLI and check its flags
Find the installed CLIs with `for c in codex claude gemini opencode agy; do command -v $c; done`. Run `<cli> --help` and look for a non-interactive mode, a working-directory flag, and a mode that lets it edit files inside its directory without stopping for approval. If the CLI has no such mode, tell the user it may pause for approvals.

### 3. Create an isolated worktree
Shell variables do not survive between separate commands in most agent tools, so print everything and reuse the **literal** values afterwards:
```bash
git branch --show-current                 # empty output = detached HEAD: stop and ask the user which branch to base on
echo "$(cd "$(git rev-parse --show-toplevel)/.." && pwd)/delegate-<slug>"   # absolute worktree path
```
Write down the base branch name and the absolute path it printed, then:
```bash
git worktree add "<abs-worktree-path>" -b "delegate/<slug>"
```
If the user's tree has uncommitted changes, leave them alone. The worktree starts from the last commit. Tell the user that uncommitted edits won't be visible to the other agent.

### 4. Run the other agent
Write the brief to a temp file and pass it in on stdin or by file path. Don't pass a long prompt as a command-line argument. Add these lines to the brief:
- "Work only inside this directory. Commit your changes with clear messages before you finish."
- "Don't modify secrets, lock files or existing migrations unless the task requires it."
- "Ignore agent config folders such as `.claude/`, `.codex/`, `.gemini/`, `.opencode/` and `.agents/`."

Let the output stream so the user can watch, and allow up to about 10 minutes.

### 5. Collect the result
```bash
git -C "<abs-worktree-path>" status --short                     # anything left uncommitted?
git -C "<abs-worktree-path>" log --oneline "<base-branch>"..HEAD
git -C "<abs-worktree-path>" diff "<base-branch>"...HEAD --stat
```
Use `git -C` rather than `cd`, so later commands still run in the user's checkout.
If the agent left changes uncommitted, read them first. Commit them in the worktree only if they look correct, and say that you did.

### 6. Review, then let the user decide
Read the full diff. Run the "done when" check inside the worktree. Present the result to the user:
- what changed, file by file
- whether the check passed
- anything that looks wrong or out of scope

Then ask the user which of these they want:
- **Merge**: in the user's checkout, switch to (or confirm they are on) `<base-branch>`, run `git merge --no-ff "delegate/<slug>"`, then `git worktree remove "<abs-worktree-path>"` and `git branch -d "delegate/<slug>"`.
- **Keep**: leave the worktree and branch so they, or you, can improve it.
- **Discard**: only after they explicitly confirm. Run `git worktree remove --force "<abs-worktree-path>"` and `git branch -D "delegate/<slug>"`.

## Output
```
Delegated to: <cli>   Branch: delegate/<slug>   Worktree: <abs-worktree-path>
Check:        <done-when command> → PASS|FAIL
Changes:      <N files, +A -D> — <one-line summary>
Decision:     merged | kept | discarded
```

## Rules
- Manual-only: start this skill only when the user invoked it by name. If you picked it up on your own, describe what it would do and ask before running anything.
- Never stash, reset or switch branches in the user's working tree.
- Never merge or delete anything without the user's choice.
- If a merge conflicts, stop and show the conflicts. Never resolve them by picking a whole side.
