# Skill guide

Status: current · Verified against the skill files: 2026-11-30

Every skill and sub-agent in agent-powerups, explained for people. The agent follows each skill's own `SKILL.md`; this guide tells *you* what it does, when to reach for it, and what you will get back. For the mechanics (loading, sub-agents, the safety guard, the installer), see [HOW-IT-WORKS.md](HOW-IT-WORKS.md).

**Calling a skill:** describe your task and the agent picks the right skill, or call it by name — `/agent-powerups:debug` (Claude Code plugin), `/debug` (installer), `$debug` (Codex). Details per tool: [HOW-IT-WORKS.md](HOW-IT-WORKS.md#2-how-a-skill-gets-used).

## Contents

- **[Think](#think)**: [`brainstorm`](#brainstorm) · [`interrogate`](#interrogate) · [`research`](#research) · [`teardown`](#teardown) · [`council`](#council)
- **[Plan](#plan)**: [`write-spec`](#write-spec) · [`slice`](#slice) · [`spike`](#spike)
- **[Build](#build)**: [`test-first`](#test-first) · [`reuse-scan`](#reuse-scan) · [`new-project`](#new-project) · [`iterate`](#iterate) · [`experiment`](#experiment)
- **[Fix and understand](#fix-and-understand)**: [`debug`](#debug) · [`map`](#map) · [`deepen`](#deepen)
- **[Check](#check)**: [`deep-review`](#deep-review) · [`cross-check`](#cross-check) · [`preflight`](#preflight)
- **[Hand off and remember](#hand-off-and-remember)**: [`delegate`](#delegate) · [`handoff`](#handoff) · [`learn`](#learn) · [`sync-docs`](#sync-docs)
- **[Control](#control)**: [`scope-lock`](#scope-lock) · [`terse`](#terse)
- **[LLM pack](#llm-pack)**: [`agent-design`](#agent-design) · [`llm-standards`](#llm-standards) · [`llm-cost`](#llm-cost) · [`llm-logs`](#llm-logs) · [`rag-tune`](#rag-tune) · [`prompt-tune`](#prompt-tune) · [`agent-eval`](#agent-eval)
- **[Sub-agents](#sub-agents)**: [`bug-hunter`](#bug-hunter) · [`security-reviewer`](#security-reviewer) · [`performance-reviewer`](#performance-reviewer) · [`test-writer`](#test-writer) · [`architect`](#architect) · [`llm-architect`](#llm-architect) · [`eval-analyst`](#eval-analyst)

---

## Think

Explore a problem before committing to a solution.

### `brainstorm`

Turns a fuzzy idea into 3 to 5 genuinely different approaches, each with effort and risk, and ends with one firm recommendation. It works by pinning down the problem and surveying real prior art before generating options, then making a decision instead of presenting a menu.

**Use it when:** you want to explore options ("how should we build this", "what are our options"), or you are about to start something without a chosen approach.
**Not for:** stress-testing a plan that is already chosen (use `interrogate`), or turning a settled discussion into a document (use `write-spec`).

**How it works**
1. Reads the code, README, docs and conversation first, then asks only what is still unknown, one question per message, each with a suggested answer. It covers the desired outcome, hard constraints and what has been tried or ruled out, until the problem fits in two sentences you agree with.
2. Surveys prior art: maintained open-source projects, failure and migration write-ups, and anything similar already in the codebase. Without web access, it says so and marks those claims as unverified.
3. Writes 3 to 5 options that differ in shape (data flow, build vs buy, sync vs async), each with idea, fits when, effort (S/M/L), main risk and where it has been seen. The cheapest option that could work is always included.
4. Recommends exactly one option against your constraints, says what would make it switch to the runner-up, and names the first thing to build and the cheapest experiment that would prove or kill the choice.
5. Saves the result and offers a next skill: `interrogate`, `spike` or `write-spec`.

**You get:** a Markdown brainstorm (problem, constraints, prior art, options table, recommendation) saved to `docs/brainstorms/<short-slug>.md`.

**Try it:**
> "brainstorm how we should add full-text search to the docs site"

**Good to know:** Every factual claim about a library or project comes from something read in the session, or is marked as unverified.

### `interrogate`

Pressure-tests a plan or design by questioning you one decision at a time, with a recommended answer for each, until every branch is resolved. It treats the plan as a tree of decisions and settles the root decisions, the ones others depend on, first.

**Use it when:** you say "grill me", "poke holes" or "stress-test this plan", or before committing to a significant design.
**Not for:** generating options from scratch (use `brainstorm`), or writing the final document (use `write-spec`).

**How it works**
1. Reads the plan and related code or docs, and privately lists the open decisions and their dependencies.
2. Asks one question per message: the decision in one sentence, its recommended answer with a reason, and what changes downstream if you choose differently. If the code or docs can answer a question, it looks there instead of asking.
3. Pushes on weak answers: proposes precise terms for vague ones, quotes earlier answers back when they contradict, checks claims about current behaviour against the code, and tests boundaries with concrete scenarios (empty input, two actors at once, partial failure, retry).
4. In docs mode, records settled terms in `docs/GLOSSARY.md` and costly, surprising decisions with a rejected alternative in `docs/DECISIONS.md`.
5. Stops when every branch is answered or you stop it, then summarises and offers `write-spec`.

**You get:** a closing summary in chat listing settled decisions, deferred questions (with who decides and when) and risks surfaced. In docs mode, also entries in `docs/GLOSSARY.md` and `docs/DECISIONS.md`.

**Try it:**
> "grill me on this plan to move background jobs from cron to a queue, docs mode"

**Good to know:** Plain mode (the default) asks questions only and writes nothing. Docs mode is used when you ask for it, or when the plan touches domain language or hard-to-reverse decisions. It creates the two doc files only when there is something to write, never rewrites earlier decision entries, and marks reversed decisions with a new entry. It does not accept "it depends" as an answer; it asks what it depends on.

### `research`

Researches a technical question in rounds across the web, official docs and the local codebase, then writes a cited report. Each round it scores its confidence per sub-question and searches for both how to do something and the known problems with it, stopping when confidence is high or after five rounds.

**Use it when:** you ask to "research", "investigate options" or "find the best way to", want to compare libraries or approaches, or need current facts that may have changed since the model's training.
**Not for:** a question the codebase alone can answer (just read the code), or designing your own solution from scratch (use `brainstorm`).

**How it works**
1. Restates the question in one sentence and splits it into 3 to 6 sub-questions, each with what a good answer looks like. Existing beliefs are marked unverified, and project code or config is read first if the question depends on it.
2. Each round, searches official docs, the web and the codebase, running a "how to X" query and a "problems with X" / "X vs Y" / "X alternatives" query per sub-question, then reads the 2 to 5 best sources in full and notes their date and author.
3. Scores each sub-question high (two or more independent, credible, current sources agree), medium (one good source) or low. Overall confidence is the lowest score among the sub-questions that matter.
4. Continues with refined queries until confidence is high, or synthesizes after round 5 and lists the gaps. It reports progress in one line per round.
5. Weighs the evidence, preferring primary and recent sources, stating disagreements, and checking that any recommended library is still maintained.

**You get:** a report (answer, findings with citations, optional options table, known problems, gaps, recommendation, numbered sources) saved to `docs/research/<slug>.md`, or in chat only if you prefer.

**Try it:**
> "research the best way to rate-limit our public API per tenant"

**Good to know:** Every factual claim cites a source or is marked "unverified". Gaps are never filled with guesses, and version numbers, limits and prices are quoted only from sources actually read, with their date.

### `teardown`

Studies an external GitHub repository and sorts what it does into keep, adapt or skip for your project, with reasons. It checks the repo's health before reading any code, then judges each pattern against your project's real constraints rather than on novelty.

**Use it when:** you share a GitHub repo URL and ask what to learn from it, say "take inspiration from" or "how does X do it", or ask "should we copy this".
**Not for:** general research on a topic (use `research`), or reviewing your own code (use `deep-review`). It reads GitHub repositories through the GitHub API; for other hosts, clone the repo locally and point the agent at the files.

**How it works**
1. Reads the repo URL and an optional focus area (for example "their hook setup") from your request. It asks for the URL if it is missing, and does a broad pass if no focus is given.
2. Checks health through the GitHub API: stars, forks, open issues, language, license, last push date and archived status. If the repo is archived, long inactive with little adoption, or on an unrelated stack, it asks before continuing.
3. Reads your project first (README, `AGENTS.md` or `CLAUDE.md`, architecture and decision docs) to learn its stack, scale and goals.
4. Lists the repo tree, then reads at most about 15 files in order: README and dependency manifest, focus-area files, two or three representative source files, and issues or pull requests about removing, migrating or replacing things.
5. Rates each notable pattern on fit, quality and cost.
6. If a plan or spec is active, links each keep item to the plan step it improves, and proposes any new step clearly labelled as added scope for you to decide on.

**You get:** a reply in chat with a health line, a short description, Keep / Adapt / Skip tables, top 3 takeaways and one next step.

**Try it:**
> "teardown https://github.com/<owner>/<repo>, focus on their CI setup"

**Good to know:** The skip table always has at least two entries, or an explanation of why there are none. If the license is missing or restrictive, it recommends reusing ideas only and reimplementing them. If your project has no docs, it says so and treats every fit judgment as an assumption.

### `council`

Runs a structured brainstorm across several AI models: this agent plus any other agent CLIs installed on the machine. Each model proposes alone, everyone critiques the same neutral summary, and disagreements are recorded rather than smoothed over. Models are referred to only as M1, M2 and so on, so no model defers to another's reputation.

**Use it when:** you want several AI models to weigh in on a decision, or a decision where one model's bias is a risk.
**Not for:** a review of existing code (use `cross-check`), or a quick list of options from one model (use `brainstorm`).

**How it works**
1. Restates the topic and finds participants: this agent is M1, and each other installed agent CLI (such as Codex, Claude Code, OpenCode or Antigravity, excluding the one it runs in) becomes M2, M3 and so on. It writes a task packet into a temporary run directory outside the repo.
2. Round 1: M1 writes its proposal first and never changes it, then every other participant gets the packet and returns its own proposal as JSON. Participants that still fail after one retry are dropped and named in the report.
3. Writes a neutral moderator summary: distinct approaches, agreements, disagreements with who holds each position, open questions and what each model flagged as easy to miss.
4. Round 2: each participant critiques that summary, seeing only the packet, the summary and its own Round 1 answer.
5. Optional Round 3 (when you ask for a deeper council, or Round 2 leaves a sharp split): each participant ranks its final recommendations and lists disagreements it still holds.
6. Writes a synthesis: recommendation, options with who backed them, unresolved disagreements, risks only one model raised, next step, and the model mapping at the bottom.

**You get:** the council report in chat, or saved to `docs/council/<slug>.md` if you want it kept.

**Try it:**
> "/council should we split the monolith's billing module into its own service?"

**Good to know:** Manual-only: it runs only when you invoke it by name. It shows a rough count of the calls it will make before starting and reports progress after each round. If no other CLI is installed, it uses fresh sub-agents, or labels the result "single-model council (lower independence)".

---

## Plan

Turn a decision into work you can ship in small pieces.

### `write-spec`

Writes a product and engineering spec from what has already been discussed, without interviewing you again. A spec records decisions already made; it turns the conversation and the codebase into one document a teammate or a fresh agent session could build from.

**Use it when:** you say "write this up", "make a PRD" or "turn this into a spec", or after a `brainstorm` or `interrogate` session.
**Not for:** reaching decisions (use `interrogate` first), or splitting the work into tickets (use `slice` afterwards).

**How it works**
1. Re-reads the conversation, any brainstorm or decision docs, and the code the feature touches, using the project's own vocabulary and glossary terms if they exist.
2. If an important decision is missing, lists it under Open questions and suggests `interrogate` instead of asking you.
3. Sketches the modules to add or change and what each exposes, favouring a few modules with small interfaces, and checks that sketch with you in one message.
4. Writes the spec at decision level: interfaces, data shapes and behaviour, with no file paths or code except a small snippet (a state machine, schema or type) when it pins a decision down better than prose.
5. Points you to `slice` to break the spec into buildable slices.

**You get:** a spec (problem, solution, user stories, decisions, testing, out of scope, open questions) saved to `docs/specs/<feature-slug>.md`, with status "draft".

**Try it:**
> "turn what we just agreed about team invitations into a spec"

**Good to know:** It never invents requirements to fill a section; empty sections stay empty and the gap goes to Open questions. Every user story must be testable as written.

### `slice`

Breaks a spec or plan into thin, end-to-end vertical slices that can each be built, demoed and merged on their own. A slice that cuts through every layer, even very thinly, proves the design works, which horizontal slices such as "all the DB work" cannot.

**Use it when:** you say "break this down", "make tickets" or "create issues", or have a spec ready to build.
**Not for:** writing the spec itself (use `write-spec`).

**How it works**
1. Loads the spec or plan you point to (a path, an issue or the current conversation) and skims the code it touches if the area is unfamiliar.
2. Drafts slices that each take one narrow path through every layer they need (data, logic, interface, tests) and have a clear "done" check. The first slice is the tracer: the simplest end-to-end path, even if hard-coded.
3. Tags each slice **auto** (an agent can build and verify it) or **human** (needs a design call, credentials or a manual check), splitting slices so that as much as possible is auto.
4. Shows you a numbered list with title, tag, blockers and covered user stories, and revises granularity, blockers, merges, splits and tags until you approve.
5. Writes one file per slice, numbered so blockers come first.

**You get:** one Markdown file per slice at `docs/issues/<feature-slug>/NN-<slug>.md`, each with a tag, parent link, what to build, "done when" checkboxes and blockers.

**Try it:**
> "slice docs/specs/team-invitations.md into issues"

**Good to know:** It creates tracker issues (for example with `gh issue create`) only when you explicitly ask, blockers first. A slice that touches only one layer is allowed only if it truly stands alone, such as a migration with its own verification.

### `spike`

Builds deliberately throwaway code to answer one design question fast, then records the answer. A spike is an experiment, not an early draft of the product, and it is finished when its question is answered.

**Use it when:** you say "prototype", "spike", "mock this up" or "try it out", or are unsure whether a model or layout will work.
**Not for:** production features (use `test-first`), or comparing options on paper (use `brainstorm`).

**How it works**
1. Writes the question as one sentence at the top of the spike's main file. If it can't be phrased as a question, it isn't a spike.
2. Picks a branch: logic (state, rules, data flow) or UI (layout, hierarchy, interaction).
3. Logic spike: a small pure module (plain data in, plain data out) wrapped in a throwaway terminal driver that applies keypresses or commands and prints the full state, with in-memory state only and no database or network.
4. UI spike: 3 variants by default (at most 5) that differ in structure, not colour or copy, on one route behind a `?variant=` switcher with previous/next controls and arrow keys. It uses the project's existing components, and the switcher is kept out of production builds.
5. Makes it runnable with one command through the project's existing task runner, and prints that command.
6. After you try it, records the answer in one or two lines (in the decision log or spec if one exists, otherwise a short `NOTES.md` or a note for your commit message; the skill never commits), then deletes the spike or moves only the pure logic module into production code.

**You get:** runnable throwaway code in files named like `spike_*` or a `spikes/` folder, plus a one- or two-line recorded answer.

**Try it:**
> "spike whether an order can be partially refunded without breaking the inventory count"

**Good to know:** Writes files into your project. Spikes get no tests, abstractions or polish, and are never promoted to production unchanged.

---

## Build

Write code with evidence and a way back.

### `test-first`

Builds a feature or fix through red-green-refactor, one behaviour at a time. Each test is written just before the code it covers and must fail once for the right reason, so the tests capture behaviour you actually need rather than guesses.

**Use it when:** you ask for TDD, "test first" or "red-green-refactor", or you are changing logic that must not regress.
**Not for:** finding the cause of an existing bug (use `debug`, which ends with a regression test) or throwaway exploration (use `spike`).

**How it works**
1. Works out how the project runs tests from its own files (`package.json` scripts, `pyproject.toml` or `pytest.ini`, `go.mod`, `Cargo.toml`, `Makefile` or `justfile` targets, existing test folders), runs the suite once and notes anything already failing.
2. Agrees with you on the public interface and an ordered list of behaviours, from the simplest happy path out to edge and error cases.
3. Red: writes one test for one behaviour through the public interface and confirms it fails for the expected reason. A typo or import error does not count.
4. Green: writes the least code that makes the test pass, then runs the whole related suite. It never has two failing tests at once.
5. Refactors only on green, running the tests after every step and undoing any step that breaks a test.

**You get:** a one-line report after each pass (`behaviour → red (reason) → green → suite OK`), and at the end a list of the behaviours covered and the ones deliberately left out. The tests and code are written into your project.

**Try it:**
> "Add an expiry check to token validation, test first."

**Good to know:** Tests mock only true system boundaries (network APIs, paid or slow external services, the clock, randomness). Needing to mock a module you own is treated as a sign the interface should change. It never weakens or deletes an assertion to reach green, and failures that existed before it started are reported, not silently fixed.

### `reuse-scan`

Searches the codebase and its installed dependencies for code that already solves, or nearly solves, a task before any new code is written. The idea is that the cheapest code is code that already exists, so it runs a short, structured search instead of writing a fresh helper.

**Use it when:** you are about to implement a feature or helper, or you ask "do we already have", "don't reinvent" or "search first".
**Not for:** understanding how an area of the code works (use `map`).

**How it works**
1. States the needed capability in one line and lists 3 to 6 search terms: likely function names, domain nouns, the library you would reach for, and synonyms.
2. Searches with `rg` (or `grep -rn`), limited to the project's languages and excluding vendored and build folders.
3. Covers five angles: definitions, usage and call sites, shared folders (`utils`, `helpers`, `common`, `lib`, `shared`, `core`), the dependency manifest, and test names.
4. Sorts each hit into Reuse (does the job as is or with a small extension), Follow (sets a pattern to copy) or Ignore (with a reason).
5. Reports the findings, then continues the original task using what it found.

**You get:** a short report in chat with `Reuse`, `Follow`, `Installed`, `New` and `Searched` lines, naming code as `file::symbol`.

**Try it:**
> "Before you write a retry-with-backoff helper, check whether we already have one."

**Good to know:** It never writes a competing version of something it found; it extends it or explains why it does not fit. An empty result is still reported, to show the search was done. It will not add a new dependency to replace a few lines, or when an installed library already covers the need.

### `new-project`

Scaffolds a new project for whatever stack you choose. It keeps no template: it looks up the stack's current official starter and versions at run time, runs it, and adds the few things every project needs from day one.

**Use it when:** you say "new project", "scaffold", "start an app", "bootstrap a repo" or "set up a <stack> project".
**Not for:** adding a feature to an existing repo, or choosing the stack in the first place (use `brainstorm` or `research` first).

**How it works**
1. Asks for anything you have not said (stack, kind of project, location and name, extras such as Docker, CI or a database), offering a recommended default for each. Extras default to none, and the target folder must be empty or not exist yet.
2. Checks the official docs, through a docs tool or a web search, for the recommended init command and current stable versions of the framework, test runner and linter, and tells you which source it used.
3. Runs the official init command, then adds a test runner with one real passing test, a standard linter or formatter, a `.gitignore` (including `.env`, build output and `.powerups/`), a `.env.example` if the app reads configuration, a `README.md`, an `AGENTS.md`, and `docs/DECISIONS.md` with entry D-001 recording the stack choice.
4. If you work mainly in one tool, also creates that tool's file as a one-line import, for example a `CLAUDE.md` containing `@AGENTS.md`.
5. Runs install, test, lint and dev or build, and fixes anything that fails before reporting.
6. Runs `git init` only if the folder is not already inside a git repo, then offers to make the first commit.

**You get:** the new project at the path you chose, and a summary in chat with the versions and their source, the run commands, the files created and the check results.

**Try it:**
> "Start a new TypeScript CLI project called csv-tools in ~/code."

**Good to know:** It keeps the project minimal: no auth, database, Docker, CI or UI libraries unless you ask. It never creates a real `.env` with secrets, leaves no placeholder text, and never nests a repo inside an existing one. For projects that call LLM APIs it also applies the `llm-standards` skill from the `llm` pack, if that pack is installed.

### `iterate`

Runs a bounded improvement loop toward a goal that a command can measure. Each iteration makes one small change, verifies it, measures it, and keeps it only if the number moved the right way; the measurement decides, not the agent's opinion.

**Use it when:** you want to "iterate until" or "keep improving" toward a number, such as raising test coverage or cutting latency or bundle size.
**Not for:** goals no command can measure (use `brainstorm` or `deep-review`), or a single known fix (just make it).

**How it works**
1. Agrees the setup with you: goal, editable scope, a metric command that prints one number, direction (`higher` or `lower`), a verify command, an optional guard command, max iterations (default 20) and an optional target.
2. Requires a clean working tree, creates the branch `iterate/<slug>`, confirms verify passes, records the baseline metric, and creates the log file.
3. Each iteration: reviews the log and recent history, picks one small change inside the scope, commits only the touched files, then runs verify, guard and the metric.
4. Keeps the change if checks pass and the metric improved. Reverts it with `git revert` if the metric is the same or worse. If verify or guard fails, it gets up to 2 quick fix attempts, then the whole iteration is reverted.
5. Logs every attempt and prints progress every 5 iterations. Stops at the iteration limit, when the target is met, after 5 iterations in a row without improvement (and suggests a different approach), or when you interrupt.

**You get:** a branch `iterate/<slug>` with every attempt in its history, a log at `.powerups/iterate-<slug>.tsv`, and a chat summary of baseline, best result, kept versus total, and top wins.

**Try it:**
> "/iterate raise line coverage in src/ to 85%, verify with npm test."

**Good to know:** Manual-only: it starts only when you invoke it by name; if the agent picks it up on its own, it describes the plan and asks first. It never stashes your changes, never uses `git reset --hard` or `git add -A`, never edits outside the agreed scope, and never merges the branch for you.

### `experiment`

Manages parallel experiments as isolated git worktrees, each on its own branch with its own ports, logs and written hypothesis. Because every experiment states up front how it will be judged, comparing them means reading numbers rather than memories.

**Use it when:** you want to try an alternative approach in parallel, A/B a configuration, or tidy up old experiment worktrees.
**Not for:** an automated "change, measure, keep or revert" loop on a single metric (use `iterate`).

**How it works**
1. `experiment new <name>`: checks the name is a lowercase slug, finds free ports above each port the project uses, and creates a worktree at `../exp-<name>` (beside the repo root) on branch `exp/<name>` from the current commit.
2. Inside the worktree it writes assigned ports to `ports.env`, installs dependencies, creates a `logs/` folder for that experiment only, sets a distinct compose project name if there is a compose file, and writes `EXPERIMENT.md` with the hypothesis, change, metrics, ports and status.
3. `experiment compare [names…]`: reads each experiment's `EXPERIMENT.md`, runs its metric commands or summarises its logs, diffs it against the main tree as baseline, and presents a side-by-side table with a recommendation and a confidence level.
4. `experiment clean`: lists each experiment's last-commit age, disk use, uncommitted files, merge status and running containers, and marks as stale any with no commits in 14 or more days, a clean tree and nothing running.
5. Removes only the experiments you confirm, using `git worktree remove` and `git branch -d`, then shows `git worktree list`.

**You get:** a worktree with `ports.env`, `logs/` and `EXPERIMENT.md` for `new`; a comparison table in chat for `compare`; a status table and confirmed removals for `clean`.

**Try it:**
> "experiment new redis-cache: try caching search results and measure p95 latency."

**Good to know:** Uncommitted changes in your main tree are not carried into the new worktree, and the skill tells you so. It never stashes, resets or switches branches in your main tree. Ports go in `ports.env`, not `.env`; you load it alongside your own `.env`. It gives merge steps for a winning experiment but does not run them, and never deletes a branch with unmerged commits unless you explicitly say so.

---

## Fix and understand

Find root causes and learn unfamiliar code.

### `debug`

Finds the root cause of a bug by first building a fast, repeatable pass/fail signal, then testing ranked hypotheses against it one at a time. The idea is to stop guessing: once a single command says broken or fixed, the evidence chooses the cause.

**Use it when:** something is broken, a test fails, behaviour is wrong or flaky, or you say "debug", "why is this failing" or "it worked yesterday".
**Not for:** designing new behaviour (use `brainstorm`), or a slow system with no bug (use `deep-review`, or `llm-logs` for LLM apps).

**How it works**
1. Builds the cheapest signal that reproduces your symptom: an existing failing test, a new minimal test, a one-line command, a throwaway repro script, a tagged log line, `git bisect` for regressions, or a repeated loop for flaky bugs. It checks the failure matches what you reported.
2. Writes 3 to 5 falsifiable hypotheses, each with a claim, a prediction and a cheap kill test, ranked by likelihood and cost to test, and shows you the list if you are around.
3. Tests the top hypothesis with the smallest probe (a tagged log, an assert or a breakpoint), changing one thing per run and re-ranking after each result.
4. Fixes at the root: if the signal from step 1 is already a failing test at a public interface, that test becomes the regression test; otherwise it writes one first and watches it fail. Then it makes the smallest change that fixes the cause and runs the regression test, the original signal and the surrounding suite.
5. Removes every `[dbg-…]` probe and throwaway script, and names what would have caught the bug earlier.

**You get:** a summary in chat with the root cause (file and function), the signal command with before and after results, the fix, the regression test name and a prevention note.

**Try it:**
> "Debug why the checkout test fails on CI but passes locally."

**Good to know:** No fix is made without a signal; if one cannot be built, it says so and names the evidence it relies on instead. Before bisecting it requires a clean working tree (or uses a separate worktree) and always runs `git bisect reset` afterwards. It will not suppress errors, loosen assertions or add retries to hide a symptom. If there is no clean place for a regression test, it notes that as an architecture finding for `deepen`.

### `map`

Produces a read-only map of an unfamiliar part of a codebase: its entry points, the modules involved, who calls what, and how data moves, all named by file and function. It builds the picture one layer above the code from the code itself, and changes nothing.

**Use it when:** you say "zoom out", "how does this fit together" or "where does X happen", or you are new to an area and about to change it.
**Not for:** proposing refactors (use `deepen`) or fixing a bug (use `debug`).

**How it works**
1. Scopes the area to the files, feature or symbol you mentioned. If the request is vague, it picks the narrowest scope that answers the question and says what it chose.
2. Finds what triggers the area: routes and handlers, CLI commands, scheduled jobs (with their schedules), queue consumers, event listeners, exported functions and UI actions.
3. Traces two or three main paths down from each entry point to storage, an external service or a returned result, and searches up for callers that would break if the key functions changed.
4. Notes where the important data comes from, how it changes shape, and where it ends up.

**You get:** a Markdown map in chat with sections for entry points, main paths, what depends on this, data flow and notes, plus a small mermaid flowchart only when the paths branch too much for prose.

**Try it:**
> "Map how an uploaded invoice gets from the API to the database."

**Good to know:** Strictly read-only; it edits no files. It names files and functions, never line numbers, uses the project's own terms (following a glossary if one exists), and marks any link it inferred but did not trace as "unverified".

### `deepen`

Finds places where many thin, chatty modules should become fewer deep ones, with more behaviour behind a smaller interface, and works through the redesign with you. The goal is code where each important idea lives behind one small, stable interface that can be tested at its edge.

**Use it when:** you want to improve architecture, find refactoring opportunities, make code easier to test, or you say the codebase is "hard to change".
**Not for:** finding a specific bug (use `debug`) or reviewing a diff (use `deep-review`).

**How it works**
1. Reads any glossary and decision docs, then traces two or three real features from entry point down, looking for concepts spread across many small files, interfaces nearly as big as their code, modules reaching into each other's internals, and code that cannot be tested without mocking things you own.
2. Presents numbered candidates, each with the files involved, the friction today, the proposed merge or move, and the payoff. It flags any candidate that contradicts a recorded decision, and asks which one to explore.
3. For the chosen candidate, works through one question at a time: what the deep module owns, its interface, and its seams, classifying each dependency to decide whether it needs a seam, a local stand-in or a mock.
4. Plans the tests: they move to the new interface, and old tests of the shallow internal pieces are deleted rather than kept alongside.

**You get:** a numbered list of candidates in chat, then a design note for the chosen one covering the interface, what it hides, seams and adapters, the test plan and ordered migration steps.

**Try it:**
> "This codebase is hard to change. Find where the architecture could be deepened."

**Good to know:** It never refactors before you pick a candidate. It applies a deletion test (would inlining the module make anything harder?) and a two-adapter test (a seam needs two real implementations, with production plus tests counting as two). If you want alternatives and your agent supports sub-agents, it can sketch interfaces in parallel and recommend one. When you reject a candidate for a lasting reason, it offers to record why so it is not proposed again.

---

## Check

Catch problems before they reach main.

### `deep-review`

Reviews a set of code changes in several separate passes, one concern per pass, then tries to disprove every finding before reporting it. Reading the diff once per lens catches more, and the verification step keeps hunches out of the report.

**Use it when:** you want a code review, ask "review my branch" or "is this ready to merge", or are about to merge or deploy.
**Not for:** reviewing architecture without a diff (use `deepen`), or fixing a bug you already know about (use `debug`).

**How it works**
1. Picks the change set: by default the current branch against its merge-base with the default branch, plus uncommitted and new untracked files. You can name a commit range, a pull request (`gh pr diff <n>`) or specific paths instead. If no default branch is found, it asks what to compare against; if there is no diff, it stops.
2. Reads the full body, callers and tests of every changed function, plus the project's instruction files (`AGENTS.md`, `CLAUDE.md`, contributing guides).
3. Runs six lenses: correctness, security, performance, tests, simplicity and project conventions. Where sub-agents are supported they run in parallel, and the bundled `bug-hunter`, `security-reviewer` and `performance-reviewer` agents can take the first three.
4. Tries to disprove each candidate by re-reading the code path, looking for guards elsewhere, or running a cheap test. Each one is labelled confirmed or likely; disproved findings are dropped.
5. Ranks what survives as blocker, major, minor or nit (at most five nits).

**You get:** a reply in chat: a verdict (`ready`, `fix majors first` or `not ready`), the scope, one line per finding with file, line, failure scenario, suggested fix and confidence, the tests that were run, and anything not checked.

**Try it:**
> review my branch before I open the PR

**Good to know:** It does not edit code unless you ask for fixes. Every finding must name a file and line and describe a concrete failure. If nothing survives verification, the report says so instead of padding.

### `cross-check`

Gets an independent, read-only opinion from a different AI coding CLI installed on your machine and compares it with this agent's own view. A second model that sees the material but none of the first model's reasoning tends to fail in different ways, so agreement raises confidence and disagreement points to what needs a closer look.

**Use it when:** you want a second opinion, an adversarial review before merging, or a sanity check on a risky decision.
**Not for:** a full review by this agent alone (use `deep-review`), or brainstorming options with several models (use `council`).

**How it works**
1. Looks for `codex`, `claude`, `gemini`, `opencode` and `agy` on the PATH, leaving out the one it is running inside. If several remain it asks which to use; if none, it tells you how to install one and stops.
2. Runs `<cli> --help` to confirm the current flags for non-interactive mode, read-only mode and working directory.
3. Picks a mode from what you typed after the skill name: `review` (default when there is a diff), `challenge` (list concrete ways the change fails in production), or `ask <question>`.
4. Writes the diff (committed, uncommitted and untracked changes since the merge-base) and a prompt to a temp directory. The prompt asks for findings as `[P1|P2|P3] path:line - problem - why it matters` and deliberately leaves out this agent's own findings.
5. Runs the other CLI with the prompt on stdin, streaming its output, for up to about 5 minutes.
6. Checks every finding from the other model against the code, then reconciles both views.

**You get:** a reply in chat grouped as "Both found", "Only <cli>", "Only this agent", with a verdict of `BLOCK` (any confirmed P1), `FIX FIRST` (confirmed P2) or `OK`.

**Try it:**
> cross-check challenge: how could this retry change break in production?

**Good to know:** Requires at least one other supported CLI installed. Neither agent edits files. If a CLI has no read-only flag, the guard is only an instruction in the prompt, and you are told so. The temp directory is deleted afterwards and nothing is saved to the repo unless you ask.

### `preflight`

Runs a read-only readiness check before a merge or release. It works out the project's real test, lint, type-check and build commands from its own files, runs them along with hygiene checks, and reports one PASS/FAIL table.

**Use it when:** you say "preflight", "ready to merge?", "pre-deploy check" or "ship check", or before opening a PR.
**Not for:** finding design or logic problems (use `deep-review`), or fixing failures (use `debug` afterwards).

**How it works**
1. Detects the stack and its declared commands from `package.json`, `pyproject.toml`/`setup.cfg`, `Cargo.toml`, `go.mod`, `Makefile`/`justfile`/`Taskfile.yml` targets, and CI config, mirroring CI when it exists. It lists the commands and tells you before running them.
2. Runs tests, lint, type check (if the stack has one) and build, continuing past failures and capturing the last ~15 lines of each failure.
3. Runs hygiene checks: secrets in staged and branch changes, tracked `.env` files, leftover debug code and focused tests, newly added TODO/FIXME (listed, never failing), migrations missing or edited, and container builds via `docker build` or `docker compose build`.
4. Produces the report. The verdict is READY only if every check is PASS, WARN or N/A; any FAIL or SKIPPED check means NOT READY.

**You get:** a reply in chat: a table with one row per check (PASS, FAIL, WARN, N/A or SKIPPED, plus detail) and a `Verdict: READY` or `NOT READY — fix: ...` line.

**Try it:**
> preflight this branch before I open the PR

**Good to know:** It never edits files, applies migrations, starts services, pushes or deploys, and runs `docker compose up` only if you ask. Secret findings show the file and pattern, never the value. A check it could not run is reported as SKIPPED with the reason, never as PASS.

---

## Hand off and remember

Share work across agents and sessions.

### `delegate`

Hands a well-scoped coding task to another installed agent CLI, which works in its own git worktree on a new branch. Your checkout, stash and uncommitted work are never touched, and nothing is merged until you have reviewed the diff and chosen what happens to it.

**Use it when:** you want to offload a bounded task ("send this to codex") or have work done in parallel without disturbing your working tree.
**Not for:** an opinion with no code changes (use `cross-check`), or tasks too vague to finish without back-and-forth; write the task more precisely first.

**How it works**
1. Writes a task brief: goal, files in and out of scope, a "done when" check, and known project conventions. If "done when" cannot be filled in, it asks you first.
2. Finds the installed CLIs (`codex`, `claude`, `gemini`, `opencode`, `agy`) and checks `--help` for non-interactive mode, a working-directory flag and an edit-without-approval mode.
3. Creates a worktree next to your repo at `delegate-<slug>` on branch `delegate/<slug>`, starting from the last commit. It stops on a detached HEAD.
4. Runs the other agent with the brief passed by file or stdin, telling it to work only in that directory, commit its changes, and leave secrets, lock files and existing migrations alone. Allows up to about 10 minutes.
5. Collects the result with `git -C` (status, log, diff stat), reads the full diff and runs the "done when" check inside the worktree.
6. Shows you the changes file by file and asks you to choose: merge (it switches your checkout to the base branch, merges the delegate branch with `--no-ff`, then removes the worktree and branch), keep, or discard (only after you confirm).

**You get:** a summary in chat: CLI used, branch, worktree path, check result (PASS/FAIL), change size and your decision.

**Try it:**
> /delegate send the CSV export pagination fix to codex

**Good to know:** Manual-only: it runs only when you invoke it by name. Your uncommitted edits are not visible to the other agent. It never stashes, resets or switches branches in your tree, never merges or deletes without your choice, and discards only after explicit confirmation. On a merge conflict it stops and shows you the conflicts.

### `handoff`

Writes a short note so a fresh session, or another person, can pick up the current work without re-reading the conversation. It records only what exists nowhere else and links to existing specs, diffs and decision logs instead of copying them.

**Use it when:** you say "handoff", "wrap up" or "save progress", are about to clear or end the session, or the context window is nearly full.
**Not for:** lessons that outlast one task (use `learn`), or project documentation (use `sync-docs`).

**How it works**
1. Reviews the conversation for what is done, in progress and blocked, and runs `git status --short`, `git log --oneline -10` and `git branch --show-current` to note uncommitted work.
2. Finds existing artifacts to link: specs, PRDs, ADRs or `DECISIONS.md`, issues, research notes, PR links.
3. Keeps only what the next session would otherwise have to rediscover: unrecorded decisions, rejected approaches and why, unchecked assumptions, and the exact next action. If you name the next session's focus, that comes first.
4. Writes the note and shows you its path and the "Next action" line.

**You get:** a Markdown file at `docs/handoffs/<YYYY-MM-DD>-<slug>.md` with sections for where things stand, next action, decisions made, tried and rejected, open questions, read first, and suggested skills.

**Try it:**
> wrap up and write a handoff, next session focuses on the billing webhook

**Good to know:** Writes one file but does not commit it unless you ask. It aims for one screen, names files and functions rather than line numbers, and keeps secrets, tokens and customer data out. For decisions made in chat, it also offers to add them to `DECISIONS.md`.

### `learn`

Captures the few genuinely non-obvious lessons from the current session and saves each one where future sessions will read it. It would rather save nothing than save generic advice.

**Use it when:** you say "learn", "remember this" or "save what we learned", or after a hard-won fix or surprising discovery.
**Not for:** a status note for the next session (use `handoff`), or recording a design decision (add it to `docs/DECISIONS.md`).

**How it works**
1. Looks for candidates: non-obvious root causes, undocumented behaviour, conventions found by trial and error, traps you fell into. If none stand out, it asks you what the key insight was.
2. Keeps a lesson only if it is non-obvious to a competent newcomer, reusable, and not already written in the instruction file, docs or existing skills.
3. Chooses a destination: project-wide rules go to the instruction file (`AGENTS.md`, `CLAUDE.md` or `GEMINI.md`, preferring the one the others import); file-specific rules go to a path-scoped rules file such as `.claude/rules/<topic>.md` if the project uses them; debugging traps and library quirks go to `docs/GOTCHAS.md`; design reasons go to `docs/DECISIONS.md`; repeatable procedures become a new skill folder, drafted and shown to you first.
4. Writes each entry as a short dated block with a title, the rule or fact, why it matters, and a concrete example.
5. Checks nearby entries for contradictions, asking which wins if one exists, then shows you every file changed and what was added.

**You get:** short dated entries added to the files above, and a summary in chat of each change.

**Try it:**
> remember this: the test DB must be reset before running the migration tests

**Good to know:** Edits files but never commits. It never saves secrets, credentials or personal data, and updates an existing entry rather than adding a near-duplicate.

### `sync-docs`

Brings project docs back in line with the code. It treats each concrete claim in a doc as something to verify against the source, then fixes it, leaves it, or flags it as unverified.

**Use it when:** you say "sync docs", "update docs", "update context" or "docs are stale", or after a significant change.
**Not for:** writing new long-form documentation, or recording a new decision; append that to `DECISIONS.md` directly.

**How it works**
1. Finds the docs from the index (`README.md`, `docs/README.md`, or what `AGENTS.md`/`CLAUDE.md`/`GEMINI.md` points to), usually `docs/FLOW.md`, `docs/DECISIONS.md`, `docs/ARCHITECTURE.md`, `docs/LIVE_STATE.md`, the README's setup and command sections, and `@path` imports.
2. Gathers the real state: recent git history (and changes since a doc's last verified commit, if recorded), entry points, real commands from `package.json`, `pyproject.toml`, `Makefile` and similar, and env vars and feature flags with their defaults.
3. Checks every path, function name, command, route, flag, default and "X calls Y" claim. Correct claims stay; wrong ones with a clear correct value are fixed in place; ones the code cannot confirm get a `> ⚠ unverified (<date>): <why>` marker.
4. In `DECISIONS.md` it only updates Status lines, and only when the code clearly shows the change. In `FLOW.md` it names functions and files, never line numbers.
5. Stamps each verified doc with `Verified against code: <YYYY-MM-DD> (<short commit>)` and checks that every `@import` and linked path in the instruction file still resolves.

**You get:** edited docs plus a report in chat listing what was fixed, what is unverified, broken references, and what was left unchanged.

**Try it:**
> sync docs, we just moved the auth routes into a separate module

**Good to know:** Edits files but does not commit; it shows you the diff. It never invents facts, does not add sections or docs unless asked, and proposes moving obsolete docs to `docs/archive/` with a "superseded" banner instead of deleting them. Missing decisions are added only after you confirm the reasoning.

---

## Control

Change how the agent behaves for the rest of the session.

### `scope-lock`

Restricts file edits for the rest of the session to one directory, so focused work cannot spill into unrelated code. It stores the allowed directory in a small local state file that a guard hook, where installed, checks on every file write.

**Use it when:** you are debugging or refactoring one module and want to "only touch this folder", "lock edits to" a path, or "freeze everything else".

**How it works**
1. `scope-lock <dir>` resolves the project root (`git rev-parse --show-toplevel`, or the current directory outside git) and the directory's absolute path, stopping if the directory does not exist.
2. It writes that absolute path as the only line of `<root>/.powerups/scope-lock`, checks that `.powerups/` is in `.gitignore` (offering to add it), and confirms the locked directory.
3. While the lock is active, the agent checks every file write or edit target first. For a file outside the lock, it does not write; it tells you which file it needs and why and asks whether to lift the lock.
4. `scope-lock status` prints the locked directory or "no scope lock active". `scope-lock off` deletes only `<root>/.powerups/scope-lock`.

**You get:** the lock file `<root>/.powerups/scope-lock` and a confirmation in chat.

**Try it:**
> /scope-lock src/billing

**Good to know:** Manual-only: it runs only when you invoke it by name. Enforcement differs by tool. In Claude Code and Codex the guard hook (`plugins/core/hooks/guard.py`) blocks file-write tools whose target, after resolving symlinks, falls outside the locked directory; OpenCode gets the same check through an experimental plugin. In tools without the hook, such as Antigravity and Gemini CLI, the agent enforces the lock itself. The hook does not check shell commands, so this is an accident guard, not a security boundary; the agent is told not to route around it with redirects, `sed -i` or scripts. Files under `.powerups/` are exempt so the lock can always be changed or lifted. Reads, searches and shell commands stay allowed. Only one directory can be locked at a time, and the lock file is never committed.

### `terse`

Switches replies to a compact engineering-notes style that cuts filler but keeps full technical precision. It stays on until you switch it off.

**Use it when:** you say "terse", "be brief", "shorter answers", "save tokens" or "no fluff".

**How it works**
1. Leads every reply with the answer, fix or decision; context follows only if needed.
2. Drops greetings, restated questions, narration of what it is about to do, closing offers, and hedges unless the uncertainty is real.
3. Prefers fragments, short lists and symbols such as `→`, `≠`, `✓`/`✗` and `~`, with one idea per line and findings as `path:line — problem → fix`.
4. Keeps identifiers, file paths, commands, error messages, numbers, units and versions exact, and leaves code blocks unchanged.
5. Writes in full when warning about security risks, data loss or irreversible actions, when step order matters, or when you ask for clarification, then returns to terse style.

**You get:** shorter replies in chat for the rest of the session; no files are written.

**Try it:**
> terse. why is the worker leaking memory?

**Good to know:** It stays on for every reply until you say "normal mode", "stop terse" or "verbose". Brevity applies to prose only, never to code.

---

## LLM pack

Install `agent-powerups-llm` (plugin) or use `--pack llm` (installer).

### `agent-design`

Designs an LLM agent or multi-step AI workflow before any code is written, and saves the result as a spec with a diagram. It starts from the smallest design that meets the requirements and adds autonomy only where a concrete requirement pays for it.

**Use it when:** you want to build an agent, chatbot, AI pipeline, tool-using assistant or multi-agent system, or you are asking how to architect an AI feature.
**Not for:** model choice, caching and cost budgets on their own (use the `llm-architect` agent or `llm-cost`); testing or improving an agent that already exists (use `agent-eval`, then `prompt-tune`).

**How it works**
1. Pins the requirements: example inputs and outputs (including one to refuse or escalate), the caller, tools and data, latency/cost/error budgets, and the stakes. It infers what it can and asks one question at a time for the rest.
2. Walks a pattern ladder (single call, fixed chain, router, orchestrator-workers, loop with exit, evaluator-optimizer, plus human-in-the-loop) and stops at the first rung that works, noting why each simpler rung fails. It reads the chosen framework's current docs.
3. Draws a mermaid graph with every node and edge, including error edges, the loop exit and the escalation path.
4. Defines a typed state schema and a node table (purpose, tools, model tier, timeout, failure behaviour, retry safety).
5. Places guardrails at every trust boundary: validation, prompt-injection posture, gates on irreversible actions.
6. Sets observability fields and numeric eval targets, then orders the build so each step is runnable and testable.

**You get:** a spec saved to `docs/agent-specs/<name>.md` with sections for requirements, pattern, diagram, state, nodes, guardrails, observability, eval targets, build order and open questions. The diagram and open questions are shown to you for approval.

**Try it:**
> "Design an agent that answers support tickets from our docs and can issue refunds under 50 dollars."

**Good to know:** every loop must have a hard cap and a recorded stop reason, every irreversible action needs a gate, and a second agent is added only after one agent with better tools has been shown to fall short.

### `llm-standards`

A set of 20 engineering rules for code that calls LLM, embedding or vector-store APIs, in any language or framework. The idea is that LLM calls fail in ways ordinary calls do not (slow, rate-limited, billed per token, off-schema, silent), so every call must be bounded, retried safely, validated and logged.

**Use it when:** writing or reviewing any code that calls an LLM, embedding model or vector store.
**Not for:** designing the overall agent (use `agent-design`); cutting spend on a working system (use `llm-cost`).

**How it works**
1. Applies the rules by area: configuration (models, limits and keys from config or env), every call (max tokens, timeout, safe retries, structured output, token budgeting), prompts (files with version headers, untrusted content as data, prompt caching), observability (one structured record per call), streaming, RAG, agents and tests.
2. Loads only the reference file for the language or area you are working in.
3. When used as a review checklist, reports one line per violation in the form `file:function — rule # — problem — fix`, ordered by security, data loss, cost, then reliability.

**References**
- `references/python.md`: config, client setup with built-in retries, token counting per provider, structured output with one corrective retry, prompt loading without template injection, per-call logging, `asyncio.TaskGroup` for background work.
- `references/typescript.md`: the same rules in TypeScript/Node, with zod config and validation, token counting and agent step limits.
- `references/streaming.md`: SSE endpoints (FastAPI and a Next.js/Vercel AI SDK route) that stop on client disconnect, send generic error events and log usage.
- `references/rag.md`: one chunk config versioned with the index, batched embeddings, retrieval logging, context packing within a token budget, measured thresholds.

**You get:** code that follows the rules, or, in review mode, a ranked list of violations in chat.

**Try it:**
> "Review src/services/summarize.py against the LLM standards."

**Good to know:** model IDs and parameters must be checked against current provider docs, never copied from memory; unit tests must never call real model APIs.

### `llm-cost`

Audits an LLM application's spend, or designs a new pipeline to be cost-efficient. It finds where the money goes before proposing anything, and every savings estimate shows its arithmetic and assumptions.

**Use it when:** you want to cut LLM or token costs, the bill is too high, you need a cost budget, or you are choosing models per task.
**Not for:** debugging failures or quality problems (use `llm-logs`); designing the agent itself (use `agent-design`).

**How it works**
1. Inventories every model and embedding call site: operation, model, max output tokens, streaming, prompt caching and how often it runs.
2. Measures real usage from call logs or traces, the provider's usage export, or a short instrumented run, and looks up current prices with the date and source recorded. With no data, it says so and estimates with explicit assumptions.
3. Ranks operations by daily cost and checks levers on the top ones: right-size the model, prompt caching, response cache, trim input, cap output, batch API, avoid the call, and embedding reuse.
4. Ships a cheaper path only if it passes a quality gate defined before the run, and reports the result even when it fails.
5. For new pipelines, writes a routing table per task, model IDs in config keyed by tier, and per-operation cost logging with a daily spend alert.

**You get:** a cost report in chat: a per-operation table, opportunities ranked by monthly savings (with assumption, quality gate and effort), and a "not recommended" list.

**Try it:**
> "Our OpenAI bill doubled this month. Find out where the money is going and what we can cut."

**Good to know:** prices and volumes are never invented; tiers and prices live in config files, not code.

### `llm-logs`

Analyses LLM call and trace logs to find failures, slow calls, cost spikes, wasted tokens and ungrounded answers. It compares the current window with the previous one, so you see what got worse and not only what is bad.

**Use it when:** you want a health report on your LLM app, you see errors or latency spikes, or you ask it to check the LLM logs.
**Not for:** cost-reduction design (use `llm-cost`); retrieval-quality tuning (use `rag-tune`).

**How it works**
1. Finds the logs (local JSON/JSONL such as `logs/llm/`, a tracing tool's export, or provider usage exports) and maps records onto a fixed set of fields, reporting any that are missing.
2. Picks a current window (default: last 24 hours or latest N records) and a baseline of the same length, and aggregates them with a throwaway script.
3. Builds a health table per operation and model: calls, error rate, latency percentiles, token sizes, cost and cached-token share.
4. Hunts problems: failures grouped by error type with example trace ids, latency outliers, waste (truncation, duplicates, charged failures), regressions over 20% or new error types, and a grounding spot-check of 5–10 answers when prompts and responses are logged.
5. Ties each problem to a checkable cause and marks it confirmed or suspected.

**You get:** a health report in chat: a comparison table, problems ranked CRITICAL or WARN with counts, trace ids, likely cause and fix, and a grounding sample result.

**Try it:**
> "Check the LLM logs and tell me why latency went up since yesterday's deploy."

**Good to know:** it never pastes prompts or responses containing personal data or secrets into the report. The analysis script is deleted, or kept as `scripts/llm_health.*` if you ask.

### `rag-tune`

Diagnoses and improves retrieval quality in a RAG system with measurements instead of guesses. It builds a small labelled query set first, then lets the numbers decide each change.

**Use it when:** answers miss information that exists in the documents, retrieval looks irrelevant, or you want to tune or evaluate a RAG pipeline.
**Not for:** generation-side prompt problems once retrieval is good (use `prompt-tune`); overall LLM health (use `llm-logs`).

**How it works**
1. Maps the current pipeline from code and config: splitter, chunk size and overlap, embedding model, vector store and metric, `k`, filters, hybrid search, reranker and query rewriting. An index/query embedding-model mismatch is fixed first.
2. Builds 20–50 real queries labelled with the chunk or document ids that should be retrieved, covering easy, multi-hop, exact-term and no-answer cases.
3. Runs the retriever alone to get a baseline: recall@k, recall@2k, MRR, and how often no-answer queries still score high.
4. Inspects each miss and groups failures by cause: chunking, vocabulary mismatch, ranking, missing data or filters.
5. Changes one thing per run (structure-aware splitting, hybrid search, reranker, query rewriting, or fixing ingestion), re-runs the eval, and keeps it only if recall improves with no regressions.
6. Recommends the winning configuration with its cost and latency impact.

**You get:** the eval set saved to `evals/retrieval/queries.jsonl`, and a report in chat with a per-run results table, remaining misses by cause, and the recommended config as a diff.

**Try it:**
> "Our RAG bot can't find the refund policy even though it's in the handbook. Tune retrieval."

**Good to know:** about 20% of queries are held out to catch overfitting, and no change is accepted without a before-and-after number on the same query set.

### `prompt-tune`

Improves a prompt by measurement. It fixes an eval set first, scores every prompt version against it, and keeps an edit only if the score goes up.

**Use it when:** a prompt gives inconsistent, wrong or badly formatted output, you want to optimise or shorten a prompt, or before switching to a cheaper model.
**Not for:** retrieval problems (use `rag-tune`); deciding the agent's structure (use `agent-design`).

**How it works**
1. Agrees on what good output means and turns it into deterministic checks where possible, or 2–4 pass/fail rubric criteria for an LLM judge that is spot-checked against 10 human labels.
2. Gathers 20–60 real inputs (including the failing ones and edge cases) into `evals/<prompt-name>/cases.jsonl`, holding out about 25% as a final test.
3. Scores the current prompt with the production model and temperature, repeating noisy cases three times.
4. Iterates one hypothesis per version: target the most common failure, make one edit, re-run, keep it only if the pass rate improves without new failure types. Stops at the target or after three rounds with no gain.
5. Confirms the winner on the held-out cases and rolls back if the edits overfit.
6. Writes the winning prompt to its file with a version header the loader strips (for example a Jinja `{# ... #}` comment).

**You get:** an updated prompt file, the eval cases file, and a report in chat: a version table (change, pass rate, tokens, kept), the final prompt diff, the held-out result and open failure types.

**Try it:**
> "The invoice extraction prompt keeps dropping the currency code. Tune it."

**Good to know:** every version runs on the same cases, model and settings; LLM-judge scores are reported separately from human labels.

### `agent-eval`

Evaluates how an LLM agent behaves, not only its final answer: its tool-call trajectory, loop termination, handling of tool failures, guardrails, grounding, cost and latency. It writes the missing tests using scripted fake models.

**Use it when:** you want to test, evaluate, harden or audit an agent or tool-using workflow, or before shipping one.
**Not for:** designing the agent (use `agent-design`); tuning a single prompt (use `prompt-tune`).

**How it works**
1. Reads the agent's code and lists its graph or loop, tools, stop conditions, caps, guardrails and error propagation. Each missing cap or guard is reported as a finding.
2. Writes deterministic behaviour tests with a scripted fake model and recording tools (or the framework's own test model), covering trajectory, termination, tool failure, guardrails including injection through tool output, and the output contract.
3. Runs an opt-in live eval of 15–40 realistic tasks against the real model, recording task success, tool-selection accuracy, groundedness, steps, tokens, cost and latency.
4. Compares results with the targets in the agent's spec, or proposes targets with you if none exist, and flags misses with example traces.

**You get:** new behaviour tests in the project, and an eval report in chat: structural findings, tests added and passing, a live-eval metrics table against targets, and top fixes.

**Try it:**
> "Audit our research agent before we ship it: does it always stop, and can a fetched web page make it send email?"

**Good to know:** behaviour tests never call real model APIs and assert on recorded tool calls and state, not model wording. The live eval is kept out of the default test run because it costs money and is not deterministic.

---

## Sub-agents

Focused helpers with their own instructions and limited access. Ask for one by name ("use the security-reviewer agent on src/auth"), or let `deep-review` run them for you.

### `bug-hunter`
Finds correctness and logic bugs in a diff (or `git diff` against the default branch's merge base) and proves each one with a concrete failure scenario. Style and naming are out of scope.
**Access:** read-only.
**Used by:** `deep-review`.
**Returns:** findings, most severe first, each tagged CONFIRMED or PLAUSIBLE with `path:line`, the scenario, and the smallest fix; or a plain statement that nothing was found.

### `security-reviewer`
Audits code in any language for exploitable flaws by tracing untrusted input to dangerous sinks, including injection, access control, secrets, SSRF, path traversal and prompt injection in LLM features. It runs the ecosystem's dependency audit tool when available.
**Access:** read-only.
**Used by:** `deep-review`.
**Returns:** findings grouped by severity with `path:line`, vulnerability class, attack path and fix, plus a verdict of SAFE TO SHIP, FIX FIRST or DO NOT SHIP. Secret values are never printed.

### `performance-reviewer`
Finds code that will be slow or exhaust resources at realistic scale (N+1 queries, blocking I/O on async paths, unbounded growth, missing batching or pagination, and LLM-call waste) and estimates the impact.
**Access:** read-only.
**Used by:** `deep-review`.
**Returns:** one line per finding rated HIGH, MEDIUM or LOW with `path:function`, cost as a function of N, a fix, and whether it was measured or estimated, ending with the single change that buys the most.

### `test-writer`
Writes behaviour-focused tests in the project's existing framework and style, mocking only at system boundaries (network, LLM APIs, clock, randomness), and runs them one at a time.
**Access:** can edit (has Write and Edit).
**Used by:** call it directly.
**Returns:** the files added or changed, the behaviours covered, the command run with pass/fail counts, and any behaviour it could not test cleanly with the reason.

### `architect`
A design advisor that reads the code and recorded decisions, then produces 2–3 genuinely different design options (one always the simplest) with a recommendation. It checks library claims against current documentation.
**Access:** read-only (no Write or Edit tools; it never edits files).
**Used by:** call it directly.
**Returns:** a design write-up with context, options compared on effort, risk, reversibility and fit, a recommendation with "revisit if" conditions, a mermaid diagram, and the first slice to build.

### `llm-architect`
Designs the LLM infrastructure layer: model tiers per task, routing and fallbacks, caching, throughput limits, observability and cost and latency budgets. It looks up model names, prices and limits in current provider docs every time and cites them.
**Access:** read-only.
**Used by:** referenced by `agent-design` (as the place to go for model choice, caching and cost budgets); otherwise call it directly.
**Returns:** a mermaid call-flow diagram, routing, caching and budget tables, risks, a migration plan if the system already exists, and the sources checked with dates.

### `eval-analyst`
Compares an LLM candidate against a baseline (two runs, prompt versions, models or time windows) using eval results, call logs or traces, and reports quality, cost, latency and reliability changes with evidence and an honest significance check.
**Access:** read-only (may write throwaway scripts only under the system temp directory and deletes them).
**Used by:** call it directly.
**Returns:** a comparison table with deltas and verdicts, pass-to-fail regressions grouped by cause with case ids, fail-to-pass improvements, and a SHIP, SHIP WITH WATCH or HOLD recommendation.
