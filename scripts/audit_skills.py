"""Offline check of the reviewed user skills. Does not import or run installed code."""

import hashlib
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
INVENTORY = REPO / "docs/skill-maintenance/inventory.json"


def digest(folder):
    """Fingerprint skill files, including relative names and executable bits."""
    result = hashlib.sha256()
    for file in sorted(folder.rglob("*")):
        if file.name in {".DS_Store", ".ctx-skill.json"} or file.name.endswith(".lock"):
            continue
        if file.is_symlink() and not file.is_file():
            raise ValueError(f"unexpected link {file}")
        if file.is_file():
            result.update(file.relative_to(folder).as_posix().encode() + b"\0")
            result.update(bytes([bool(file.stat().st_mode & 0o111)]))
            result.update(hashlib.sha256(file.read_bytes()).digest())
    return result.hexdigest()


def audit(home, repo, inventory, disabled, off, lock):
    problems = []
    roots = {k: home / f".{k}/skills" for k in ("agents", "claude", "codex")}
    expected = inventory["skills"]
    for rel, dest in inventory.get("links", {}).items():
        link = repo / rel
        if not link.is_symlink() or not link.exists() or link.resolve() != (home / dest).resolve():
            problems.append(f"project link missing or redirected {rel}")
    for name, item in expected.items():
        if "lock_tree" in item:
            entry = lock.get(name, {})
            fields = {"lock_tree": "skillFolderHash", "source": "source",
                      "revision": "commit", "release": "ref"}
            if any(item[k] != entry.get(v) for k, v in fields.items() if k in item):
                problems.append(f"lock metadata changed {name}")
        for key, want in item["copies"].items():
            p = roots[key] / name
            md = p / "SKILL.md"
            if key == "claude":
                if (name in off) != item.get("claude_off", False):
                    problems.append(f"Claude disabled state changed {name}")
            elif (md in disabled) != (key in item.get("disabled", [])):
                problems.append(f"Codex disabled state changed {md}")
            if not md.is_file():
                problems.append(f"missing file or broken link {md}")
            if want.startswith("link:"):
                target = roots[want.split(":")[1]] / name
                if not p.is_symlink() or p.resolve() != target.resolve():
                    problems.append(f"redirected link {p}")
            elif md.is_file() and digest(p.resolve()) != want:
                problems.append(f"changed contents {p}")

    seen = {}
    for key, root in roots.items():
        if not root.is_dir():
            continue
        for p in sorted(root.iterdir()):
            if p.name.startswith("."):
                continue
            md = p / "SKILL.md"
            if p.is_symlink() and not p.exists():
                problems.append(f"broken link {p}")
            if not md.is_file() or (key != "claude" and md in disabled):
                continue
            if key not in expected.get(p.name, {}).get("copies", {}):
                problems.append(f"unexpected skill {md}")
            if key == "claude" and p.name in off:
                continue
            text = md.read_text().split("\n---", 1)[0]
            match = re.search(r"^name:\s*(.+?)\s*$", text, re.M)
            name = match[1].strip("\"'") if match else p.name
            identity = ("claude" if key == "claude" else "codex", name)
            previous = seen.setdefault(identity, md.resolve())
            if previous != md.resolve():
                problems.append(f"duplicate {identity[0]} skill {name} at {previous} and {md}")
    return problems


def plugin_checks(plugins, codex, settings, installed):
    issues = []
    for name, item in plugins.items():
        key = f"{name}@{item['marketplace']}"
        if "codex" in item["agents"]:
            if not codex.get("plugins", {}).get(key, {}).get("enabled"):
                issues.append(f"Codex plugin disabled or missing {key}")
        if "claude" in item["agents"]:
            if not settings.get("enabledPlugins", {}).get(key):
                issues.append(f"Claude plugin disabled or missing {key}")
            entries = installed.get(key, [])
            pins = [(e.get("version"), e.get("gitCommitSha")) for e in entries]
            if pins != [(item["version"], item["revision"])]:
                issues.append(f"Claude plugin installation changed {key}")
        for agent, expected in item.get("cache", {}).items():
            folder = Path.home() / f".{agent}/plugins/cache" / item["marketplace"]
            skills = folder / name / item["version"] / "skills"
            if not skills.is_dir() or digest(skills) != expected:
                issues.append(f"{agent} plugin cache changed or missing {key}")
    return issues


def main():
    import tomllib

    home = Path.home()
    inventory = json.loads(INVENTORY.read_text())
    codex = tomllib.loads((home / ".codex/config.toml").read_text())
    entries = codex.get("skills", {}).get("config", [])
    disabled = {Path(e["path"]).expanduser() for e in entries if e.get("enabled") is False and "path" in e}
    settings = json.loads((home / ".claude/settings.json").read_text())
    off = {k for k, v in settings.get("skillOverrides", {}).items() if v == "off"}
    lock = json.loads((home / ".agents/.skill-lock.json").read_text())["skills"]
    problems = audit(home, REPO, inventory, disabled, off, lock)
    installed = json.loads((home / ".claude/plugins/installed_plugins.json").read_text())
    plugins = inventory["plugins"]
    problems.extend(plugin_checks(plugins, codex, settings, installed["plugins"]))
    for problem in problems:
        print(problem)
    print(f"{len(inventory['skills'])} skill names and {len(plugins)} plugins checked locally. "
          f"{len(problems)} findings.")
    return int(bool(problems))


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, RuntimeError) as error:
        sys.exit(f"Audit incomplete: {error}")
