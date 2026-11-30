---
name: preflight
description: >-
  Runs a read-only readiness check before a merge or release: detects the stack, runs its
  tests, linter, type checker and build, scans staged changes for secrets and leftover debug
  code, checks migrations and container builds, and reports PASS/FAIL per check. Use when
  the user says "preflight", "ready to merge?", "pre-deploy check", "ship check", or before
  opening a PR.
---

# Preflight

A release checklist only helps if it runs the project's real commands. This skill reads the project files to work out which commands those are, runs each check, and reports one table. It changes nothing. It doesn't start services, apply migrations or push. If something fails, it says so plainly instead of "fixing" the check.

**Not for:** finding design or logic problems in the code (use `deep-review`), or fixing failures (use `debug` after this).

## Steps

### 1. Detect the stack and commands
Read the files that define the build, and prefer commands the project already declares:
- `package.json` scripts: `test`, `lint`, `typecheck`/`tsc`, `build`. Detect the package manager from the lockfile.
- `pyproject.toml` or `setup.cfg`: pytest, ruff/flake8, mypy/pyright. Use `uv run` if there's a `uv.lock`.
- `Cargo.toml` → `cargo test`, `cargo clippy`, `cargo build`.
- `go.mod` → `go test ./...`, `go vet ./...`, `go build ./...`.
- `Makefile`, `justfile`, `Taskfile.yml`: targets with these names take priority.
- CI config (`.github/workflows/*`, `.gitlab-ci.yml`): if it exists, mirror the commands CI runs.

List the commands you plan to run and tell the user before you run them.

### 2. Run the code checks
Run each one, record pass or fail, and capture the last ~15 lines of any failure:
1. Tests
2. Lint
3. Type check (if the stack has one)
4. Build

Run each check even if an earlier one failed, unless a step can't run without it.

### 3. Run the hygiene checks
- **Secrets in changes.** Find `<base>` by trying `origin/HEAD`, `origin/main`, `origin/master`, `main`, then `master` with `git rev-parse --verify --quiet`, and use the first that exists (if none does, scan only `git diff --cached` and say so). Scan `git diff --cached` and `git diff <base>...HEAD` for private keys, cloud keys, tokens and `password=`/`api_key=` literals. Report the file and pattern, never the secret itself.
- **Env files tracked.** Run `git ls-files | grep -E '(^|/)\.env($|\.)' | grep -vE 'example|sample|template'`.
- **Leftover debug code** in changed files: `console.log`, `debugger`, `print(` in non-CLI code, `breakpoint()`, `pdb`, `dbg!`, `fmt.Println` used for debugging, focused tests (`.only(`, `fit(`, `@pytest.mark.only`).
- **TODO/FIXME added in this change.** List them, without failing.
- **Migrations.** If the project has a migrations folder, check whether model or schema files changed without a matching new migration, and whether existing migration files were edited.
- **Containers.** Find the Dockerfile and compose files (`git ls-files | grep -iE 'dockerfile|compose.*\.ya?ml$'`). Don't assume they're in the repo root. Build them with `docker build -f <path> .` or `docker compose -f <path> build`. Don't run `up` unless the user asks.

### 4. Report

```
Preflight — <branch> vs <base> — <date>

| Check            | Result | Detail                              |
|------------------|--------|-------------------------------------|
| Tests            | PASS   | 212 passed                          |
| Lint             | FAIL   | 3 errors in src/api/user.ts         |
| Type check       | PASS   |                                     |
| Build            | PASS   |                                     |
| Secrets          | PASS   |                                     |
| Debug leftovers  | WARN   | console.log in src/app.ts:41        |
| Migrations       | N/A    |                                     |
| Container build  | PASS   | docker/Dockerfile                   |

Verdict: NOT READY — fix: lint (3)
```

The verdict is **READY** only when every check is PASS, WARN or N/A. Any FAIL or SKIPPED check means **NOT READY**.

## Rules
- Read-only. Running checks is fine. Never edit files, apply migrations, start services, push or deploy.
- Never print a secret value, even partly.
- A check you couldn't run is reported as `SKIPPED` with the reason. Never report it as `PASS`.
