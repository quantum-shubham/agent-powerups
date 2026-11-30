#!/usr/bin/env python3
"""Install agent-powerups skills, agents and the safety guard into Claude Code, Codex,
Antigravity (agy) and OpenCode. Stdlib only; Python 3.9+; macOS, Linux and Windows.

  python3 scripts/install.py                       # all tools, all packs, user-level
  python3 scripts/install.py --tool codex opencode # only some tools
  python3 scripts/install.py --pack core           # only the core pack
  python3 scripts/install.py --project             # into the current project instead of ~
  python3 scripts/install.py --uninstall           # remove only what we installed (honours --tool/--project)
  python3 scripts/install.py --dry-run             # show what would happen

Paths follow each tool's docs as of 2026-11 (see docs/COMPATIBILITY.md).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shlex
import shutil
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
HOME = Path.home()
CLAUDE_HOME = Path(os.environ.get("CLAUDE_CONFIG_DIR") or HOME / ".claude").expanduser()
CODEX_HOME = Path(os.environ.get("CODEX_HOME") or HOME / ".codex").expanduser()
OPENCODE_PLUGIN = HOME / ".config/opencode/plugins/agent-powerups"
MARKER = ".agent-powerups"  # dropped in every skill folder we install, so updates/uninstall never touch foreign files
GUARD_HOME = HOME / ".agent-powerups"
UTF8 = {"encoding": "utf-8"}

# tool -> (user-level path, project-level path)
SKILL_DIRS = {
    "claude":   (CLAUDE_HOME / "skills",            Path(".claude/skills")),
    "codex":    (HOME / ".agents/skills",            Path(".agents/skills")),
    "agy":      (HOME / ".gemini/config/skills",     Path(".agents/skills")),
    "opencode": (HOME / ".config/opencode/skills",   Path(".agents/skills")),
}
AGENT_DIRS = {
    "claude":   (CLAUDE_HOME / "agents",            Path(".claude/agents")),
    "codex":    (CODEX_HOME / "agents",             Path(".codex/agents")),
    "agy":      (HOME / ".gemini/config/agents",     Path(".agents/agents")),
    "opencode": (HOME / ".config/opencode/agents",   Path(".opencode/agents")),
}
AGENT_TAG = "<!-- installed by agent-powerups -->"
TOML_TAG = "# installed by agent-powerups"
# (event, Claude matcher, Codex matcher, guard mode)
HOOKS = [("PreToolUse", "Bash|Write|Edit|MultiEdit|NotebookEdit", ".*", "pre"),
         ("PostToolUse", "Write|Edit|MultiEdit", ".*", "post")]


def guard_command(mode: str) -> str:
    path = str(GUARD_HOME / "guard.py")
    if os.name == "nt":
        return f'python "{path}" {mode}'
    q = shlex.quote(path)  # prefer python3, fall back to python (common on Windows/Git Bash and some Linux images)
    return f"if command -v python3 >/dev/null 2>&1; then exec python3 {q} {mode}; else exec python {q} {mode}; fi"


def parse_agent(path: Path) -> tuple[dict[str, str], str]:
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", path.read_text(**UTF8), re.S)
    if m is None:
        raise SystemExit(f"{path}: agent file has no frontmatter (run scripts/validate.py)")
    meta = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip().strip("'\"")
    return meta, m.group(2).strip()


def render_agent(tool: str, meta: dict[str, str], body: str) -> tuple[str, str]:
    """Return (filename, content) in the tool's own agent format. The ownership tag always comes first."""
    name, desc = meta["name"], meta["description"]
    if tool == "codex":
        esc = body.replace("\\", "\\\\").replace('"""', '\\"\\"\\"')
        return f"{name}.toml", (f'{TOML_TAG}\nname = "{name}"\ndescription = {json.dumps(desc)}\n'
                                f'developer_instructions = """\n{esc}\n"""\n')
    if tool == "claude":
        fields = "\n".join(f"{k}: {v}" for k, v in meta.items())
        return f"{name}.md", f"---\n{fields}\n---\n{AGENT_TAG}\n\n{body}\n"
    if tool == "agy":
        return f"{name}.md", f"---\nname: {name}\ndescription: {json.dumps(desc)}\n---\n{AGENT_TAG}\n\n{body}\n"
    # OpenCode enforces edit denial; Codex/agy have no equivalent field, so read-only there is advisory (in the prompt).
    read_only = not ({"Write", "Edit"} & {t.strip() for t in meta.get("tools", "Write").split(",")})
    perm = "permission:\n  edit: deny\n" if read_only else ""
    return f"{name}.md", f"---\ndescription: {json.dumps(desc)}\nmode: subagent\n{perm}---\n{AGENT_TAG}\n\n{body}\n"


def is_ours(path: Path) -> bool:
    if path.is_symlink():
        return False
    if path.is_dir():
        return (path / MARKER).exists()
    try:
        text = path.read_text(**UTF8)
    except (OSError, UnicodeDecodeError):
        return False
    return AGENT_TAG in text or text.startswith(TOML_TAG)


class Installer:
    def __init__(self, dry: bool):
        self.dry = dry

    def log(self, msg: str) -> None:
        print(("[dry-run] " if self.dry else "") + msg)

    def put_dir(self, src: Path, dst: Path) -> None:
        if dst.is_symlink() or (dst.exists() and not is_ours(dst)):  # symlinks belong to other installers
            self.log(f"skip   {dst} (exists and is not ours)")
            return
        self.log(f"{'update' if dst.exists() else 'add   '} {dst}")
        if not self.dry:
            if dst.exists():
                shutil.rmtree(dst)
            shutil.copytree(src, dst, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
            (dst / MARKER).write_text("installed by agent-powerups; safe to delete with --uninstall\n", **UTF8)

    def put_file(self, dst: Path, content: str) -> None:
        if dst.exists() and not is_ours(dst):
            self.log(f"skip   {dst} (exists and is not ours)")
            return
        self.log(f"{'update' if dst.exists() else 'add   '} {dst}")
        if not self.dry:
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_text(content, **UTF8)

    def remove(self, path: Path) -> None:
        if path.exists() and is_ours(path):
            self.log(f"remove {path}")
            if not self.dry:
                shutil.rmtree(path) if path.is_dir() else path.unlink()

    def read_settings(self, settings: Path) -> dict | None:
        try:
            data = json.loads(settings.read_text(**UTF8)) if settings.exists() else {}
        except (ValueError, UnicodeDecodeError) as exc:
            self.log(f"skip   {settings}: not valid JSON ({exc}); add the guard by hand (see README)")
            return None
        hooks = data.get("hooks", {}) if isinstance(data, dict) else None
        if not isinstance(hooks, dict) or not all(isinstance(v, list) for v in hooks.values()):
            self.log(f"skip   {settings}: unexpected hooks layout; add the guard by hand (see README)")
            return None
        return data

    @staticmethod
    def write_atomic(path: Path, text: str) -> None:
        tmp = path.with_name(path.name + ".agent-powerups.tmp")
        tmp.write_text(text, **UTF8)
        os.replace(tmp, path)  # atomic on POSIX and Windows: never leaves a half-written settings file

    @staticmethod
    def is_our_block(block: object) -> bool:
        return isinstance(block, dict) and any(
            isinstance(h, dict) and "agent-powerups" in str(h.get("command", "")) for h in block.get("hooks", []) or [])

    def merge_hooks(self, settings: Path, tool: str) -> None:
        """Add our Pre/PostToolUse entries to a Claude/Codex-style hooks JSON file, keeping everything else."""
        data = self.read_settings(settings)
        if data is None:
            return
        created = not settings.exists()
        changed = False
        for event, claude_matcher, codex_matcher, mode in HOOKS:
            blocks = data.setdefault("hooks", {}).setdefault(event, [])
            if any(self.is_our_block(b) for b in blocks):
                continue
            matcher = claude_matcher if tool == "claude" else codex_matcher
            blocks.append({"matcher": matcher, "hooks": [{"type": "command", "command": guard_command(mode),
                                                          "timeout": 20 if mode == "pre" else 60}]})
            changed = True
        if not changed:
            self.log(f"ok     {settings} already has the agent-powerups guard")
            return
        self.log(f"hook   {settings} (+PreToolUse guard, +PostToolUse opt-in autoformat)")
        if not self.dry:
            settings.parent.mkdir(parents=True, exist_ok=True)
            if created:
                (settings.parent / (settings.name + ".created-by-agent-powerups")).write_text("", **UTF8)
            else:
                shutil.copy2(settings, settings.with_name(settings.name + ".bak"))
            self.write_atomic(settings, json.dumps(data, indent=2) + "\n")

    def unmerge_hooks(self, settings: Path) -> None:
        if not settings.exists():
            return
        data = self.read_settings(settings)
        if data is None:
            return
        hooks = data.get("hooks", {})
        removed = False
        for event in list(hooks):
            kept = [b for b in hooks[event] if not self.is_our_block(b)]
            removed |= len(kept) != len(hooks[event])
            if kept:
                hooks[event] = kept
            else:
                del hooks[event]
        if not removed:
            return
        self.log(f"unhook {settings}")
        if self.dry:
            return
        if not hooks:
            data.pop("hooks", None)
        flag = settings.parent / (settings.name + ".created-by-agent-powerups")
        if not data and flag.exists():  # we created this file; leave no trace
            settings.unlink()
            flag.unlink()
        else:
            self.write_atomic(settings, json.dumps(data, indent=2) + "\n")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tool", nargs="+", choices=[*SKILL_DIRS, "all"], default=["all"])
    ap.add_argument("--pack", nargs="+", choices=["core", "llm", "all"], default=["all"])
    ap.add_argument("--project", action="store_true", help="install into the current directory's project folders")
    ap.add_argument("--no-hooks", action="store_true", help="skip the safety guard")
    ap.add_argument("--uninstall", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    tools = list(SKILL_DIRS) if "all" in a.tool else a.tool
    packs = ["core", "llm"] if "all" in a.pack else a.pack
    scope = 1 if a.project else 0
    inst = Installer(a.dry_run)
    skills = [s for p in packs for s in sorted((REPO / "plugins" / p / "skills").iterdir()) if (s / "SKILL.md").exists()]
    agents = [x for p in packs for x in sorted((REPO / "plugins" / p / "agents").glob("*.md"))]

    seen_skill_dirs: set[Path] = set()
    for tool in tools:
        sdir = SKILL_DIRS[tool][scope].expanduser().resolve()
        if sdir not in seen_skill_dirs:  # codex/agy/opencode share .agents/skills in project scope
            seen_skill_dirs.add(sdir)
            for s in skills:
                inst.remove(sdir / s.name) if a.uninstall else inst.put_dir(s, sdir / s.name)
        adir = AGENT_DIRS[tool][scope].expanduser().resolve()
        for x in agents:
            meta, body = parse_agent(x)
            fname, content = render_agent(tool, meta, body)
            inst.remove(adir / fname) if a.uninstall else inst.put_file(adir / fname, content)

    # The guard is user-level only, and only for the tools selected with --tool.
    hook_tools = [] if a.project or a.no_hooks else [t for t in tools if t in ("claude", "codex", "opencode")]
    settings_for = {"claude": CLAUDE_HOME / "settings.json", "codex": CODEX_HOME / "hooks.json"}
    if a.uninstall:
        for t in hook_tools:
            inst.unmerge_hooks(settings_for[t]) if t in settings_for else inst.remove(OPENCODE_PLUGIN)
        def references_guard(p: Path) -> bool:
            hooks = (inst.read_settings(p) or {}).get("hooks", {}) if p.exists() else {}
            return any(inst.is_our_block(b) for blocks in hooks.values() for b in blocks)
        still_used = any(references_guard(p) for p in settings_for.values()) or OPENCODE_PLUGIN.exists()
        if hook_tools and GUARD_HOME.exists() and not still_used:  # keep it while any tool still calls it
            inst.log(f"remove {GUARD_HOME}")
            if not a.dry_run:
                shutil.rmtree(GUARD_HOME)
    elif hook_tools:
        inst.log(f"add    {GUARD_HOME / 'guard.py'}")
        if not a.dry_run:
            GUARD_HOME.mkdir(exist_ok=True)
            shutil.copy2(REPO / "plugins/core/hooks/guard.py", GUARD_HOME / "guard.py")
        for t in hook_tools:
            inst.merge_hooks(settings_for[t], t) if t in settings_for else \
                inst.put_dir(REPO / "integrations/opencode/agent-powerups", OPENCODE_PLUGIN)

    print("\nDone." if not a.dry_run else "\nDry run complete; nothing changed.")
    if not a.uninstall:
        print("Restart your agent tool so it picks up the new skills.")
        if "claude" in tools:
            print("Claude Code: if you installed the agent-powerups plugin, use `--tool codex agy opencode` instead,"
                  " or skills and the guard will load twice.")
        if "codex" in hook_tools:
            print("Codex: run /hooks once and approve the agent-powerups hooks (Codex asks before running new hooks).")
        if "agy" in tools and not a.project and not a.no_hooks:
            print("Antigravity (agy): skills and agents are installed; the safety guard is not wired for agy yet.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
