---
name: deep-review
description: >-
  Reviews a set of code changes through several independent lenses (correctness, security,
  performance, tests, simplicity, project conventions), verifies every finding before reporting
  it, and returns a severity-ranked list with file and line. Use when the user asks for a code
  review, "review my branch", "is this ready to merge", or before merging or deploying.
---

# Deep Review

Reviewers miss most when they read a diff once, looking for everything at once. They also waste the author's time when they report hunches as bugs. This skill reads the change several times, one lens per pass, then tries to disprove each finding before reporting it.

**Not for:** reviewing architecture without a diff (use `deepen`), or fixing a known bug (use `debug`).

## Steps

### 1. Pick the change set
By default, review the current branch against where it split from the default branch, **plus** any uncommitted changes:

```bash
for b in "$(git symbolic-ref --quiet --short refs/remotes/origin/HEAD 2>/dev/null)" origin/main origin/master main master; do
  [ -n "$b" ] && git rev-parse --verify --quiet "$b^{commit}" >/dev/null && { echo "base: $b"; echo "merge-base: $(git merge-base HEAD "$b")"; break; }
done
```

If nothing is printed, there is no recognisable default branch: stop and ask the user what to compare against. Otherwise reuse the **literal** merge-base hash it printed (shell variables don't survive between commands in most agent tools):

```bash
git diff <merge-base> --stat                 # committed and uncommitted changes since the branch point
git ls-files --others --exclude-standard     # new untracked files: review these too
```

If the user names a commit range, a pull request (fetch it with `gh pr diff <n>`) or specific paths, review that instead. If there is no diff, say so and stop.

### 2. Read the context, not just the diff
For every changed function, read its whole body, its callers, and the tests that cover it. Read the project's instruction files (`AGENTS.md`, `CLAUDE.md`, contributing guides), because their rules are part of the review.

### 3. Run the lenses
Each lens is a separate pass that produces candidate findings:

| Lens | Looks for |
|------|-----------|
| Correctness | logic errors, edge cases (empty, null, limits, unicode, time zones), error paths, race conditions, broken callers |
| Security | injection, missing authorization or authentication checks, secrets in code, unsafe deserialization, untrusted input reaching a shell, SQL, file paths or prompts |
| Performance | queries inside loops, blocking calls in async code, unbounded memory, missing pagination, repeated expensive work |
| Tests | changed behaviour with no test, tests that check implementation details, over-mocking, assertions that can't fail |
| Simplicity | dead code, needless abstraction, duplicated logic, code that could reuse an existing helper |
| Conventions | violations of the project's written rules, naming, and layering |

If your environment supports sub-agents, run the lenses in parallel. You can use the agent-powerups agents `bug-hunter`, `security-reviewer` and `performance-reviewer` for the first three. Otherwise, run the lenses one after another yourself.

### 4. Verify every finding
Try to disprove each candidate before keeping it:
- re-read the code path
- check whether a caller or a guard elsewhere already handles it
- run a quick test or command when that's cheap

Then label it:
- **confirmed:** you showed it happens
- **likely:** strong evidence, but not demonstrated
- **dropped:** disproved; leave it out of the report

### 5. Report
Rank the findings by severity:
- **blocker:** data loss, a security hole, or a crash on a main path
- **major:** wrong behaviour, or a significant performance cost
- **minor:** an edge case or maintainability issue
- **nit:** style; at most five of these

## Output

```
Verdict: ready | fix majors first | not ready
Scope: <base..head + uncommitted>, <N> files

[blocker] path/file.ext:42 — <what is wrong> → <concrete failure scenario> → <suggested fix>  (confirmed)
[major]   ...
Tests run: <commands and results, or "none">
Not checked: <anything skipped and why>
```

## Rules
- Never edit code during a review unless the user asks for fixes.
- Every finding names the file and line and describes a concrete failure. No vague "consider…" items.
- If nothing survives verification, say so plainly. Don't pad the report.
