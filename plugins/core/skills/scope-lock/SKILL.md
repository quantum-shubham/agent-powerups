---
name: scope-lock
description: >-
  Restricts file edits for the rest of the session to one directory, so focused work
  can't spill into unrelated code. `scope-lock <dir>` turns it on, `scope-lock off` lifts it,
  `scope-lock status` shows it. Use when the user says "only touch this folder", "lock edits
  to", "freeze everything else", or "scope lock".
disable-model-invocation: true
---

# Scope lock

When debugging or refactoring one module, the riskiest edits are the "while I'm here" ones in other places. Scope lock writes the allowed directory to a small state file:
- In Claude Code and Codex, the agent-powerups guard hook blocks every file write outside that directory automatically. In OpenCode, the experimental guard plugin does the same.
- Antigravity and other tools have no hook, so you enforce it yourself.
- The guard always allows writes under `.powerups/`, so the lock itself can be changed or lifted.

It's an accident guard, not a security boundary. Shell commands can still write anywhere.

## Steps

Read the argument the user gave after the skill name.

### `scope-lock <dir>`: turn on
1. Resolve the project root (`git rev-parse --show-toplevel`, or the current directory if it isn't a git repo).
2. Resolve `<dir>` to an absolute path. If it doesn't exist, stop and tell the user.
3. Write that absolute path, with no trailing slash, as the only line of `<root>/.powerups/scope-lock`. Create the folder if needed.
4. Make sure `.powerups/` is in `.gitignore`, and offer to add it if it isn't.
5. Confirm to the user:
   - the locked directory
   - that reads, searches and shell commands are still allowed
   - how to lift it: `scope-lock off`

### `scope-lock off`: lift
Delete the single file `<root>/.powerups/scope-lock`, with your file tools or `rm <root>/.powerups/scope-lock`. Don't delete anything else. Confirm that edits are unrestricted again.

### `scope-lock status`
Print the locked directory, or "no scope lock active".

## While a lock is active
- Before every file write or edit, check that the target path is inside the locked directory. If it isn't, don't write it. Tell the user which file you need to change and why, and ask whether to lift the lock. Do this even when a hook would also block it.
- Don't route around the lock through shell redirects, `sed -i` or scripts.

## Rules
- Manual-only: start this skill only when the user invoked it by name. If you picked it up on your own, describe what it would do and ask before running anything.
- One locked directory at a time. Locking again replaces the old one.
- The lock file stays local to this machine. Never commit it.
