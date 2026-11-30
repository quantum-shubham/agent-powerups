#!/usr/bin/env python3
"""Validate every skill, agent and manifest in the repo. Stdlib only. Exit 1 on any error."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
# Tool-specific or stale words that break portability (see CONTRIBUTING.md).
BANNED = [
    "AskUserQuestion", "WebSearch", "WebFetch", "TodoWrite", "Task tool", "get-library-docs",
    "gpt-4", "gpt-3.5", "claude-3", "o4-mini", "gemini-2", "argument-hint:", "allowed-tools:", "context: fork",
]
MAX_SKILL_LINES = 250


def frontmatter(text: str) -> dict[str, str] | None:
    """Parse the simple YAML subset we allow: `key: value` and folded `key: >-` blocks."""
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        return None
    data: dict[str, str] = {}
    key = None
    for line in m.group(1).splitlines():
        kv = re.match(r"^([A-Za-z][\w-]*):\s*(.*)$", line)
        if kv:
            key, value = kv.group(1), kv.group(2).strip()
            data[key] = "" if value in (">-", ">", "|", "|-") else value.strip("'\"")
        elif key and line.startswith((" ", "\t")):
            data[key] = (data[key] + " " + line.strip()).strip()
    return data


def check_skill(path: Path, errors: list[str]) -> None:
    text = path.read_text(encoding="utf-8")
    rel = path.relative_to(ROOT)
    fm = frontmatter(text)
    if fm is None:
        errors.append(f"{rel}: missing frontmatter")
        return
    name, desc = fm.get("name", ""), fm.get("description", "")
    if name != path.parent.name:
        errors.append(f"{rel}: name '{name}' must equal folder '{path.parent.name}'")
    if not NAME_RE.match(name) or len(name) > 64:
        errors.append(f"{rel}: invalid name '{name}'")
    if not 20 <= len(desc) <= 1024:
        errors.append(f"{rel}: description length {len(desc)} not in 20..1024")
    if not re.search(r"\buse (when|before|after|for|while|if)\b", desc.lower()):
        errors.append(f"{rel}: description should say when to use it ('Use when ...')")
    if text.count("\n") > MAX_SKILL_LINES:
        errors.append(f"{rel}: {text.count(chr(10))} lines > {MAX_SKILL_LINES}; move detail to references/")
    for word in BANNED:
        for f in [path, *path.parent.rglob("references/*.md")]:
            if word in f.read_text(encoding="utf-8"):
                errors.append(f"{f.relative_to(ROOT)}: contains non-portable/stale term '{word}'")


def check_agent(path: Path, errors: list[str]) -> None:
    fm = frontmatter(path.read_text(encoding="utf-8"))
    rel = path.relative_to(ROOT)
    if fm is None or not fm.get("name") or not fm.get("description"):
        errors.append(f"{rel}: agent needs name and description")
    elif fm["name"] != path.stem:
        errors.append(f"{rel}: name '{fm['name']}' must equal file name")


def main() -> int:
    errors: list[str] = []
    skills = sorted(ROOT.glob("plugins/*/skills/*/SKILL.md"))
    agents = sorted(ROOT.glob("plugins/*/agents/*.md"))
    for s in skills:
        check_skill(s, errors)
    for a in agents:
        check_agent(a, errors)
    names = [s.parent.name for s in skills]
    for dup in {n for n in names if names.count(n) > 1}:
        errors.append(f"duplicate skill name across packs: {dup}")
    # Docs must cover every skill and agent, so the guide never drifts from what ships.
    guide = (ROOT / "docs/SKILLS.md").read_text(encoding="utf-8")
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for n in names + [a.stem for a in agents]:
        if f"### `{n}`" not in guide:
            errors.append(f"docs/SKILLS.md: no section for `{n}`")
    for n in names:
        if f"(docs/SKILLS.md#{n})" not in readme:
            errors.append(f"README.md: skill `{n}` is not listed with a link to docs/SKILLS.md#{n}")
    for j in [*ROOT.glob("**/*.json")]:
        if ".git" in j.parts:
            continue
        try:
            json.loads(j.read_text(encoding="utf-8"))
        except ValueError as e:
            errors.append(f"{j.relative_to(ROOT)}: invalid JSON ({e})")
    market = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))
    for p in market["plugins"]:
        manifest = json.loads((ROOT / p["source"] / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
        if manifest["name"] != p["name"]:
            errors.append(f"marketplace entry {p['name']} != plugin.json name {manifest['name']}")
    for e in errors:
        print("ERROR", e)
    print(f"{len(skills)} skills, {len(agents)} agents checked: {'OK' if not errors else f'{len(errors)} error(s)'}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
