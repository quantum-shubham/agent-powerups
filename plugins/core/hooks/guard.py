#!/usr/bin/env python3
"""agent-powerups guard: one dependency-free safety hook for coding agents.

Usage:
  guard.py pre          # read a tool-call event as JSON on stdin; exit 2 + stderr reason to block
  guard.py post         # after a file write: run the opt-in auto-formatter
  guard.py --self-test  # run built-in checks

Input shapes accepted (normalised by `normalise`):
  Claude Code / Codex: {"tool_name": "Bash", "tool_input": {"command": "..."}}
                       {"tool_name": "Write", "tool_input": {"file_path": "...", "content": "..."}}
                       {"tool_name": "apply_patch", "tool_input": {"command": "*** Begin Patch ..."}}
  OpenCode plugin:     {"tool": "bash", "args": {"command": "..."}}  /  {"tool": "edit", "args": {"filePath": "..."}}

Project opt-ins live in <project>/.powerups.json, e.g.
  {"guards": {"protect_default_branch": true, "uv_only": true,
              "migration_lock": ["migrations/", "alembic/versions/"], "autoformat": true}}
Scope lock state lives in <project>/.powerups/scope-lock (one absolute directory path).

This is an accident net, not a security boundary: shell commands can still write anywhere.
It fails open (exit 0) on malformed input or internal errors so it never wedges the agent.
"""
from __future__ import annotations

import json
import os
import re
import shlex
import shutil
import subprocess
import sys

SHELL_TOOLS = {"bash", "shell", "exec_command", "local_shell", "run_shell_command", "run_command"}
WRITE_TOOLS = {"write", "edit", "multiedit", "notebookedit", "write_file", "replace", "patch", "apply_patch"}

# (regex, reason), matched against the whole command (SQL is usually quoted). rm and git use token logic below.
DANGEROUS_SHELL = [
    (r"\b(drop\s+(table|database|schema)|truncate\s+table)\b", "destructive SQL statement"),
    (r"\bdelete\s+from\s+\w+\s*(;|\"|'|$)", "DELETE without a WHERE clause"),
    (r"\bmkfs(\.\w+)?\b|\bdd\s+.*\bof=/dev/", "writes directly to a disk device"),
    (r"\bchmod\s+(-r\s+)?777\b", "world-writable permissions"),
    (r":\(\)\s*\{\s*:\|:&\s*\};:", "fork bomb"),
]
RM_DANGEROUS_TARGETS = {"/", "/*", "~", "~/", "~/*", "$home", "${home}", "$home/", "${home}/", "$home/*", "${home}/*",
                        ".", "./", "./*", "..", "../", "../*", "*"}

SECRET_PATTERNS = [
    (r"AKIA[0-9A-Z]{16}", "AWS access key"),
    (r"\b(sk-(proj-|ant-)?[A-Za-z0-9_\-]{20,})", "API secret key"),
    (r"\bgh[pousr]_[A-Za-z0-9]{36,}", "GitHub token"),
    (r"\bxox[abprs]-[A-Za-z0-9-]{10,}", "Slack token"),
    (r"-----BEGIN (RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----", "private key"),
    (r"(?i)\b(api[_-]?key|secret|password|token)\s*[:=]\s*['\"][^'\"\s]{12,}['\"]", "hard-coded credential"),
]

PROTECTED_FILE = re.compile(r"(^|/)(\.env(\.(?!example$|sample$|template$)[\w.-]+)?|[^/]+\.(pem|key|p12|pfx)|id_(rsa|ed25519|ecdsa))$")
PATCH_PATH = re.compile(r"^\*\*\* (?:Add|Update|Delete) File: (.+)$|^\*\*\* Move to: (.+)$", re.M)


def normalise(event: dict) -> tuple[str, str, list[str]]:
    """Return (kind, command, paths) where kind is 'shell', 'write' or 'other'. Reads are 'other'."""
    tool = str(event.get("tool_name") or event.get("tool") or "").lower()
    args = event.get("tool_input") or event.get("args") or event.get("input") or {}
    if isinstance(args, str):
        args = {"command": args}
    if not isinstance(args, dict):
        return "other", "", []
    command = args.get("command") or args.get("cmd") or args.get("patch") or ""
    if isinstance(command, list):  # Codex can pass argv arrays
        command = " ".join(str(c) for c in command)
    command = str(command)
    if tool == "apply_patch" or command.lstrip().startswith("*** Begin Patch"):
        return "write", "", [a or b for a, b in PATCH_PATH.findall(command)]
    path = args.get("file_path") or args.get("filePath") or args.get("path") or args.get("notebook_path") or ""
    if tool in SHELL_TOOLS or (not tool and command):
        return "shell", command, []
    if tool in WRITE_TOOLS and path:
        return "write", "", [str(path)]
    return "other", "", []


def segments(cmd: str) -> list[list[str]]:
    """Split a shell command into simple-command token lists (quotes removed, no expansion)."""
    out = []
    for part in re.split(r"&&|\|\||[;|\n]", cmd):
        try:
            toks = shlex.split(part, posix=True)
        except ValueError:  # unbalanced quotes: fall back to whitespace split
            toks = part.split()
        if toks:
            out.append(toks)
    return out


def git_sub(toks: list[str]) -> tuple[str, list[str]] | None:
    """Return (subcommand, args) for `[sudo|env …] git [global opts] <sub> …`, else None."""
    names = [os.path.basename(t) for t in toks]
    if "git" not in names:
        return None
    i = names.index("git") + 1
    while i < len(toks) and toks[i].startswith("-"):
        i += 2 if toks[i] in ("-C", "-c", "--git-dir", "--work-tree", "--namespace") else 1
    return (toks[i], toks[i + 1:]) if i < len(toks) else None


def git_danger(toks: list[str]) -> str | None:
    """Destructive git subcommands, judged on tokens so quoted commit messages never trigger them."""
    g = git_sub(toks)
    if g is None:
        return None
    sub, args = g
    short = "".join(a[1:] for a in args if re.fullmatch(r"-[a-zA-Z]+", a))
    if sub == "reset" and "--hard" in args:
        return "git reset --hard discards uncommitted work"
    if sub == "clean" and ("f" in short or "--force" in args):
        return "git clean -f deletes untracked files"
    if sub in ("checkout", "restore") and "." in args:
        return "discards all uncommitted changes"
    if sub == "stash" and args[:1] in (["drop"], ["clear"]):
        return "deletes stashed work"
    if sub == "push" and (any(a in ("--force", "-f") for a in args) or "f" in short
                          or any(a.startswith("+") and len(a) > 1 for a in args)):
        return "force push (use --force-with-lease on your own branch)"
    return None


def rm_danger(toks: list[str]) -> bool:
    if git_sub(toks) is not None or "rm" not in [os.path.basename(t) for t in toks]:
        return False  # `git rm` only touches the index/worktree of tracked files
    i = [os.path.basename(t) for t in toks].index("rm")
    flags = [t for t in toks[i + 1:] if t.startswith("-")]
    targets = [t for t in toks[i + 1:] if not t.startswith("-")]
    recursive = any(f == "--recursive" or (not f.startswith("--") and ("r" in f or "R" in f)) for f in flags)
    risky = any(t.lower().rstrip() in RM_DANGEROUS_TARGETS or re.fullmatch(r"/[^/]+/?", t) for t in targets)
    return recursive and risky


def commit_args(toks: list[str]) -> list[str] | None:
    """Return the arguments after `git [global opts] commit`, or None if this is not a commit."""
    g = git_sub(toks)
    return g[1] if g and g[0] == "commit" else None


def project_root(event: dict) -> str:
    root = os.environ.get("CLAUDE_PROJECT_DIR") or event.get("cwd") or os.getcwd()
    top = git(str(root), "rev-parse", "--show-toplevel").strip()
    return top or str(root)


def load_config(root: str) -> dict:
    try:
        with open(os.path.join(root, ".powerups.json")) as f:
            cfg = json.load(f).get("guards", {})
    except (OSError, ValueError, AttributeError):
        return {}
    if not isinstance(cfg, dict):
        return {}
    lock = cfg.get("migration_lock")
    cfg["migration_lock"] = [lock] if isinstance(lock, str) else [x for x in lock or [] if isinstance(x, str)] \
        if isinstance(lock, (list, str, type(None))) else []
    return cfg


def git(root: str, *args: str) -> str:
    try:
        return subprocess.run(["git", "-C", root, *args], capture_output=True, text=True,
                              encoding="utf-8", errors="replace", timeout=10).stdout
    except (OSError, subprocess.SubprocessError):
        return ""


def check_shell(cmd: str, root: str, cfg: dict) -> str | None:
    low = cmd.lower()
    for pattern, reason in DANGEROUS_SHELL:
        if re.search(pattern, low):
            return f"Blocked: {reason}. Ask the user to run it themselves if it is really intended."
    segs = segments(cmd)
    # `git add …` earlier in the same command stages files only after this hook runs.
    adds_first = any((git_sub(t) or ("",))[0] == "add" for t in segs)
    for toks in segs:
        reason = git_danger(toks)
        if reason:
            return f"Blocked: {reason}. Ask the user to run it themselves if it is really intended."
        if rm_danger(toks):
            return "Blocked: recursive delete of a root, system, home, parent or wildcard path. Ask the user to run it themselves."
        if cfg.get("uv_only") and re.match(r"(pip3?|python3?\s+-m\s+pip)\s+install\b", " ".join(toks).lower()):
            return "Blocked: this project uses uv. Use `uv add <pkg>` or `uv sync`."
        args = commit_args(toks)
        if args is not None:
            # `commit -a` (or a preceding `git add`) stages changes after this hook runs: scan the worktree too.
            stage_all = adds_first or any(a == "--all" or (re.fullmatch(r"-[a-zA-Z]+", a) and "a" in a) for a in args)
            label = find_secret(root, include_worktree=stage_all)
            if label:
                return f"Blocked commit: changes contain what looks like a {label}. Move it to an env var or secret store."
    return None


def find_secret(root: str, include_worktree: bool) -> str | None:
    diff = git(root, "diff", "HEAD" if include_worktree else "--cached", "-U0")
    added = [l[1:] for l in diff.splitlines() if l.startswith("+") and not l.startswith("+++")]
    if include_worktree:  # brand-new files are not in `git diff HEAD`
        for rel in git(root, "ls-files", "--others", "--exclude-standard").splitlines()[:200]:
            try:
                with open(os.path.join(root, rel), encoding="utf-8", errors="replace") as f:
                    added.append(f.read(1_000_000))
            except OSError:
                continue
    text = "\n".join(added)
    for pattern, label in SECRET_PATTERNS:
        if re.search(pattern, text):
            return label
    return None


def check_write(path: str, root: str, cfg: dict) -> str | None:
    real = os.path.realpath(os.path.join(root, path))
    if PROTECTED_FILE.search(real.replace(os.sep, "/")) or PROTECTED_FILE.search(path.replace(os.sep, "/")):
        return f"Blocked: {os.path.basename(path)} holds secrets. Edit it yourself, or change .env.example instead."
    lock_file = os.path.join(root, ".powerups", "scope-lock")
    own_state = os.path.normcase(real).startswith(os.path.join(os.path.normcase(os.path.realpath(root)), ".powerups", ""))
    if os.path.isfile(lock_file) and not own_state:  # the lock must stay editable so it can be replaced or lifted
        with open(lock_file) as f:
            locked = f.read().strip()
        allowed = os.path.join(os.path.normcase(os.path.realpath(locked)), "") if locked else ""
        if allowed and not os.path.normcase(real).startswith(allowed):
            return f"Blocked by scope lock: edits are limited to {locked}. Run the scope-lock skill with 'off' to lift it."
    rel = os.path.relpath(real, os.path.realpath(root)).replace(os.sep, "/")
    for folder in cfg.get("migration_lock") or []:
        if rel.startswith(folder.strip("/") + "/") and os.path.exists(real):
            return f"Blocked: existing migrations under {folder} are immutable. Create a new migration instead."
    if cfg.get("protect_default_branch"):
        branch = git(root, "branch", "--show-current").strip()
        if branch in {"main", "master", "trunk"}:
            return f"Blocked: you are on {branch}. Create a branch first (git switch -c feat/<name>)."
    return None


def autoformat(path: str) -> None:
    """Opt-in. Uses only formatters already on PATH (never installs anything)."""
    path = os.path.abspath(path)
    ext = os.path.splitext(path)[1]
    formatters = {".py": ["ruff", "format", path], ".go": ["gofmt", "-w", path], ".rs": ["rustfmt", path]}
    for js_ext in (".js", ".jsx", ".ts", ".tsx", ".json", ".css", ".md", ".html"):
        formatters[js_ext] = ["npx", "--no-install", "prettier", "--write", path]
    argv = formatters.get(ext)
    if argv and shutil.which(argv[0]):
        subprocess.run(argv, capture_output=True, timeout=60)


def evaluate(event: dict) -> str | None:
    kind, cmd, paths = normalise(event)
    if kind == "other":
        return None
    root = project_root(event)
    cfg = load_config(root)
    if kind == "shell":
        return check_shell(cmd, root, cfg)
    for p in paths:
        reason = check_write(p, root, cfg)
        if reason:
            return reason
    return None


def main(argv: list[str]) -> int:
    if argv[1:2] == ["--self-test"]:
        return self_test()
    try:
        event = json.load(sys.stdin)
        if not isinstance(event, dict):
            return 0
        if argv[1:2] == ["post"]:
            kind, _, paths = normalise(event)
            if kind == "write" and load_config(project_root(event)).get("autoformat"):
                for p in paths:
                    autoformat(p)
            return 0
        reason = evaluate(event)
    except Exception as exc:  # fail open, but say so
        print(f"agent-powerups guard skipped this check: {exc!r}", file=sys.stderr)
        return 0
    if reason:
        print(reason, file=sys.stderr)
        return 2
    return 0


def self_test() -> int:
    import tempfile
    blocked = [
        "rm -rf /", "rm -rf ~", "sudo rm -fr .. ", "rm -rf *", "rm -r -f /", "rm -rf \"$HOME\"", "rm -rf ~/*",
        "rm -rf /usr", "cd x && rm -rf ..", "git push --force origin main", "git push -f", "git push -fu origin x", "sudo git push -f", "/usr/bin/git push --force", "git -C repo reset --hard",
        "git push origin +main", "git reset --hard HEAD~1", "git clean -fdx", "git checkout -- .", "git restore .",
        "psql -c 'DROP TABLE users'", "sqlite3 db 'DELETE FROM users;'", "dd if=/dev/zero of=/dev/sda", "chmod -R 777 .",
    ]
    allowed = [
        "rm -rf node_modules", "rm -rf ./build/", "rm -r dist", "rm file.txt", "git push --force-with-lease",
        "git push origin feat/x", "git reset --soft HEAD~1", "git checkout -b feat/x", "git restore src/a.py",
        "perform task", "psql -c 'DELETE FROM users WHERE id = 3'", "echo update users set", "ls -la", "git rm -r --cached .", "git commit -m \"docs: never git reset --hard\"", "git stash list", "git clean -n",
    ]
    failures = [f"should block: {c}" for c in blocked if not check_shell(c, os.getcwd(), {})]
    failures += [f"should allow: {c}" for c in allowed if check_shell(c, os.getcwd(), {})]
    cases = [
        ({"tool_name": "Bash", "tool_input": {"command": "ls"}}, ("shell", "ls", [])),
        ({"tool": "edit", "args": {"filePath": "a.py"}}, ("write", "", ["a.py"])),
        ({"tool_name": "shell", "tool_input": {"command": ["git", "status"]}}, ("shell", "git status", [])),
        ({"tool": "read", "args": {"filePath": ".env"}}, ("other", "", [])),          # reads are never blocked
        ({"tool_name": "Read", "tool_input": {"file_path": ".env"}}, ("other", "", [])),
        ({"tool_name": "apply_patch", "tool_input": {"command": "*** Begin Patch\n*** Update File: src/a.py\n"
                                                                 "+DROP TABLE x\n*** Add File: .env\n*** End Patch"}},
         ("write", "", ["src/a.py", ".env"])),
    ]
    failures += [f"normalise {ev} -> {normalise(ev)}" for ev, want in cases if normalise(ev) != want]
    for p, expect in [(".env", True), ("config/.env.production", True), (".env.example", False),
                      ("certs/server.pem", True), ("src/env.py", False), ("keyboard.py", False)]:
        if bool(PROTECTED_FILE.search("/repo/" + p)) != expect:
            failures.append(f"protected-file mismatch: {p}")
    if check_shell("pip install x", os.getcwd(), {"uv_only": True}) is None:
        failures.append("uv_only should block pip install")
    for toks, want in [(["git", "commit", "-am", "x"], ["-am", "x"]), (["git", "-C", "d", "commit"], []),
                       (["git", "log"], None)]:
        if commit_args(toks) != want:
            failures.append(f"commit_args {toks}")
    with tempfile.TemporaryDirectory() as root:
        os.makedirs(os.path.join(root, ".powerups"))
        os.makedirs(os.path.join(root, "src"))
        os.makedirs(os.path.join(root, "docs"))
        os.symlink(os.path.join(root, "docs"), os.path.join(root, "src", "link"))
        with open(os.path.join(root, ".powerups", "scope-lock"), "w") as f:
            f.write(os.path.join(root, "src"))
        for rel, expect_block in [("src/a.py", False), ("docs/b.md", True), ("srcx/c.py", True), ("src/link/x.md", True),
                                  (".powerups/scope-lock", False)]:
            if bool(check_write(os.path.join(root, rel), root, {})) != expect_block:
                failures.append(f"scope-lock mismatch: {rel}")
        with open(os.path.join(root, ".powerups.json"), "w") as f:
            json.dump({"guards": {"migration_lock": "migrations/"}}, f)
        if load_config(root)["migration_lock"] != ["migrations/"]:
            failures.append("migration_lock string not coerced to list")
    if shutil.which("git"):
        with tempfile.TemporaryDirectory() as repo:
            run = lambda *a: subprocess.run(["git", "-C", repo, *a], capture_output=True)  # noqa: E731
            run("init", "-q")
            run("-c", "user.email=t@example.com", "-c", "user.name=t", "commit", "-q", "--allow-empty", "-m", "base")
            with open(os.path.join(repo, "config.py"), "w") as f:
                f.write('AWS = "AKIA' + "ABCDEFGHIJKLMNOP" + '"\n')  # split so this file never matches itself
            if not check_shell("git add -A && git commit -m wip", repo, {}):
                failures.append("secret in an untracked file staged by `git add -A &&` was not caught")
            if check_shell("git commit -m wip", repo, {}):
                failures.append("nothing staged: plain commit should be allowed")
    for f in failures:
        print("FAIL", f)
    print("self-test:", "OK" if not failures else f"{len(failures)} failure(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
