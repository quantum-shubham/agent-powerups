---
name: cross-check
description: >-
  Gets an independent, read-only opinion from a different AI coding CLI installed on this
  machine (Codex, Claude Code, Gemini, OpenCode or Antigravity) and compares it with your own
  findings. Use when the user asks for a "second opinion", "cross-check", "another model's
  view", an adversarial review before merging, or a sanity check on a risky decision.
---

# Cross-check

One model reviewing its own work tends to repeat its own blind spots. A second model that sees the same material but none of your reasoning tends to fail differently. When both flag the same issue, take it seriously. When only one does, that is worth a closer look. This skill runs another installed CLI in read-only mode, then reconciles its findings with yours.

**Not for:** a full review by this agent alone (use `deep-review`), or brainstorming options with several models (use `council`).

## Steps

### 1. Find the other CLIs
Check which CLIs are installed:

```bash
for c in codex claude gemini opencode agy; do command -v "$c" >/dev/null 2>&1 && echo "found: $c"; done
```

Leave out the CLI you are running inside, if you can tell which one it is. If more than one remains, ask the user which to use. If none remain, say so, list how to install any one of them, and stop.

### 2. Learn the current flags
CLI flags change between releases. Before building a command, run `<cli> --help` and look at the help for its non-interactive subcommand. You need three things:
- **Non-interactive mode**: a flag that takes a prompt and prints the answer, then exits.
- **Read-only mode**: a sandbox or permission flag that stops the CLI from editing files or running write commands.
- **Working directory**: a flag that points it at the repo root.

Known starting points. Check each one with `--help` before using it:

| CLI | Non-interactive | Read-only |
|---|---|---|
| codex | `codex exec -` (prompt on stdin) | `--sandbox read-only` |
| claude | `claude -p` (prompt on stdin) | `--permission-mode plan` |
| gemini | `gemini -p` | `--approval-mode default` plus a "do not edit" instruction |
| opencode | `opencode run` | an agent or permission config with edit and bash denied |
| agy | check `agy --help` | check `agy --help` |

If you can't find a read-only flag for a CLI, put "Do not modify any files or run commands that change state" at the top of the prompt, and tell the user the guard is only advisory for that CLI.

### 3. Pick the mode
Read what the user gave after the skill name:
- **review** (default when there is a diff): find bugs, security issues and broken behaviour in the changes.
- **challenge**: act as an attacker or chaos engineer and list concrete ways this change fails in production.
- **ask `<question>`**: get the other model's independent answer to a design or debugging question.

### 4. Build the prompt in a temp file
Never pass a whole diff as a command-line argument. Large arguments get truncated or overflow the shell.

```bash
mktemp -d                                    # prints the run directory; note the literal path
for b in "$(git symbolic-ref --quiet --short refs/remotes/origin/HEAD 2>/dev/null)" origin/main origin/master main master; do
  [ -n "$b" ] && git rev-parse --verify --quiet "$b^{commit}" >/dev/null && { echo "base: $b"; echo "merge-base: $(git merge-base HEAD "$b")"; break; }
done
```

Shell variables don't survive between commands in most agent tools, so reuse the **literal** run directory and merge-base hash printed above. If no base was printed, stop and ask the user what to compare against. Then:

```bash
git diff <merge-base> > <run-dir>/diff.patch                               # committed + uncommitted since branch point
git ls-files --others --exclude-standard | while read -r f; do git diff --no-index /dev/null "$f" || true; done >> <run-dir>/diff.patch   # untracked files
```

Write `<run-dir>/prompt.md`. It contains:
1. Read-only instructions.
2. The task for the chosen mode.
3. The required output format: one finding per line, `[P1|P2|P3] path:line - problem - why it matters`. P1 means security, data loss or silent corruption. P2 means wrong behaviour or a crash. P3 means minor.
4. The diff, or the question.
5. Tell the CLI to ignore agent configuration folders (`.claude/`, `.codex/`, `.gemini/`, `.opencode/`, `.agents/`). Those are instructions for other tools, not project code.

Do not include your own findings. The value comes from independence.

### 5. Run it
Pipe the prompt in on stdin, or point the CLI at the file. Let the output stream so the user can watch, and allow up to about 5 minutes. If the CLI fails, show its error, and offer a different CLI or a smaller diff.

### 6. Reconcile
Form your own view of the same diff or question, or reuse one from earlier in the session. Then compare:

```
Both found:      <findings that match>   → high confidence
Only <cli>:      <findings>              → verify each one in the code before believing it
Only this agent: <findings>              → note why the other model may have missed it
Verdict:         BLOCK (any confirmed P1) | FIX FIRST (confirmed P2) | OK
```

Check every finding from the other model against the actual code before you repeat it. Models can make up line numbers.

## Rules
- Read-only from start to finish. Neither you nor the other CLI edits files during this skill.
- Delete the temp directory when you're done. Nothing goes into the repo unless the user asks to save the report.
- If the other model's output talks about skill files or agent configs instead of the code, it got distracted. Warn the user and run it again with a tighter prompt.
