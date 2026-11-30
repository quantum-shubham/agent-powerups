---
name: teardown
description: >-
  Studies an external repository and sorts what it does into keep, adapt, or skip for the
  current project, with reasons. Use when the user shares a GitHub repo URL and asks what to
  learn from it, says "take inspiration from", "how does X do it", or "should we copy this".
---

# Teardown

Borrowing from another repo pays off only when you understand why its choices work and whether those reasons apply here. This skill checks the repo's health first, so you don't learn from an abandoned project, then judges each pattern against this project's real constraints. It works on GitHub repositories, through the GitHub API and raw file URLs; for other hosts, clone the repo locally and read the files instead.

**Not for:** general research on a topic (use `research`), or reviewing your own code (use `deep-review`).

## Steps

### 1. Parse the request
The user's text after the skill name holds a repo URL and, optionally, a focus area such as "their hook setup". If the URL is missing or isn't a repository, ask for it. Without a focus area, do a broad pass.

### 2. Check health before reading code
Fetch `https://api.github.com/repos/<owner>/<repo>` and record:
- stars, forks, open issues, primary language, license
- the last push date, and whether it is archived

If the repo is archived, inactive for a long time with little adoption, or built on an unrelated stack, tell the user and ask whether to continue before spending more effort. Also note the license. It decides whether code can be copied, or only ideas.

### 3. Read this project first
Read the local README, the agent instruction files (`AGENTS.md`, `CLAUDE.md` or similar) and any architecture or decision docs. Note the stack, scale and stated goals. If none exist, say so: every fit judgment that follows is then an assumption.

### 4. Read the repo selectively
List the tree first (`/repos/<owner>/<repo>/contents/<path>` or `/git/trees/<branch>?recursive=1`), and never guess paths. Then fetch files through `https://raw.githubusercontent.com/<owner>/<repo>/<default-branch>/<path>`, in this order. Stop as soon as the focus area is covered:
1. README and the dependency manifest
2. Files in the focus area: config, agent setup, CI, build files
3. Two or three representative source files: an entry point, a core abstraction, a test
4. Open issues and recent pull requests that mention "remove", "migrate", "replace" or "regret". A pattern the maintainers are moving away from belongs in skip.

Cap the reading at about 15 files. If a fetch returns 404, note it and move on.

### 5. Judge each notable pattern
Rate each one on three questions:
- **Fit:** does it suit this project's stack, scale and goals?
- **Quality:** is it well made, and does the repo's health back that up?
- **Cost:** what does adopting it cost, both at first and in ongoing maintenance?

Watch for novelty bias. "Clever" or "new" is not a reason to adopt something.

### 6. Map to the current plan (if one exists)
If a plan or spec is active in the conversation or in `docs/`, link each keep item to the plan step it improves. When a finding exposes a real gap, propose a new step, label it clearly as added scope, and let the user decide.

## Output

```markdown
# Teardown: <owner/repo>
Health: <stars> stars · last push <date> · <open issues> open issues · archived: <yes/no> · license: <id>
Project context: <found | not found — fit is assumed>

## What it is
<2–4 sentences>

## Keep (adopt as is)
| Pattern | Where | Why it works | How to adopt |

## Adapt (good idea, needs changes)
| Pattern | Where | Core insight | Change needed |

## Skip (wrong fit here)
| Pattern | Reason (wrong fit / over-built / unmaintained / license / stack) |

## Top 3 takeaways
1. ...
**Next step:** <one concrete action>
```

## Rules
- The skip table has at least two entries. If you can't find two, explain why this repo has none for this project.
- Every keep item states *why* it works, not just what it is.
- Respect the license. If it is missing or restrictive, recommend reusing ideas only and reimplementing in your own words.
