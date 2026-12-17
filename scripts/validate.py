#!/usr/bin/env python3

import json
import re
from pathlib import Path
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugins/agent-rules"
SKILL_NAMES = {
    "session-recovery", "context-management", "command-output",
    "resource-awareness", "task-handoff", "scheduled-checks",
}


def require(condition, message):
    if not condition:
        raise SystemExit(f"ERROR: {message}")


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def validate_manifests():
    versions = set()
    for host, market_path in (
        ("claude", ".claude-plugin/marketplace.json"),
        ("codex", ".agents/plugins/marketplace.json"),
    ):
        manifest = load_json(PLUGIN / f".{host}-plugin/plugin.json")
        require(manifest["name"] == "agent-rules", f"{host} plugin name")
        require(re.fullmatch(r"\d+\.\d+\.\d+", manifest["version"]), f"{host} version")
        versions.add(manifest["version"])
        require(manifest["license"] == "MIT", f"{host} license")
        require(not set(manifest) & {"hooks", "mcpServers", "apps", "lspServers"},
                f"{host} plugin must contain only content")
        market = load_json(ROOT / market_path)
        require(market["name"] == "restartfu", f"{host} marketplace name")
        entry, = market["plugins"]
        require(entry["name"] == manifest["name"], f"{host} marketplace plugin name")
        if host == "codex":
            require(manifest["skills"] == "./skills/", "Codex skills directory")
            require(entry["source"]["source"] == "local", "Codex marketplace source type")
            source = entry["source"]["path"]
        else:
            source = entry["source"]
        require(source == "./plugins/agent-rules", f"{host} marketplace path")
    require(len(versions) == 1, "manifest versions differ")
    version, = versions
    require(f"## {version}\n" in (ROOT / "CHANGELOG.md").read_text(), "missing changelog version")
    require((PLUGIN / "LICENSE").read_bytes() == (ROOT / "LICENSE").read_bytes(), "license copies differ")
    require({p.name for p in PLUGIN.iterdir()} == {
        "skills", "LICENSE", ".claude-plugin", ".codex-plugin",
    }, "unexpected file in plugin root")


def validate_skills():
    skills = {entry.name for entry in (PLUGIN / "skills").iterdir()}
    require(skills == SKILL_NAMES, f"unexpected skill inventory: {sorted(skills)}")
    for name in skills:
        directory = PLUGIN / "skills" / name
        skill = directory / "SKILL.md"
        text = skill.read_text(encoding="utf-8")
        frontmatter = re.match(r"^---\nname: ([a-z-]+)\ndescription: ([^\n]+)\n---\n", text)
        require(frontmatter and frontmatter[1] == name, f"invalid frontmatter in {skill}")
        require(len(frontmatter[2]) <= 250 and ": " not in frontmatter[2],
                f"invalid description in {skill}")
        metadata = (directory / "agents/openai.yaml").read_text(encoding="utf-8")
        require(re.fullmatch(r'interface:\n  display_name: "[^"\n]+"\n'
                             r'  short_description: "[^"\n]{25,64}"\n', metadata),
                f"invalid Codex metadata in {directory}")


def validate_links():
    for file in sorted(ROOT.rglob("*.md")):
        if ".git" in file.relative_to(ROOT).parts:
            continue
        for url in re.findall(r"\]\(([^)\s]+)\)", file.read_text(encoding="utf-8")):
            target = urlsplit(url)
            if not target.scheme and not target.netloc and target.path:
                require((file.parent / unquote(target.path)).exists(),
                        f"broken link in {file.relative_to(ROOT)}: {url}")
    for path in (ROOT / "skills/agent-rules/scripts").iterdir():
        require(path.is_symlink() and path.is_file(), f"broken compatibility link: {path}")


if __name__ == "__main__":
    validate_manifests()
    validate_skills()
    validate_links()
    print(f"Validated both marketplaces and {len(SKILL_NAMES)} skills")
