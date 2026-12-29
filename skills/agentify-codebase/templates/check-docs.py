#!/usr/bin/env python3
"""Machine-verifiable documentation & agent-context integrity gate (<50ms, stdlib only).

Prevents stale paths, missing routes, dead `just` recipes, or unindexed docs from
poisoning coding-agent context in AGENTS.md / CLAUDE.md / docs/.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

# Adapt to your repository's agent context & index files:
CHECKED_DOCS: tuple[str, ...] = (
    "AGENTS.md",
    "CONTRIBUTING.md",
    "docs/README.md",
    "docs/FEATURE_MAP.md",
)

# Optional: map a routes directory to the doc that must mention every route file.
ROUTE_DOC_CHECKS: tuple[tuple[str, str], ...] = (
    # Example: ("web/app/routes", "web/AGENTS.md"),
)

BACKTICK_TOKEN_RE = re.compile(r"`([^`\n]+)`")
MD_LINK_RE = re.compile(r"\[[^\]]+\]\(([^)\s]+)\)")
JUST_CMD_RE = re.compile(r"\bjust\s+([a-z][a-z0-9_-]*)\b")
JUST_RECIPE_DEF_RE = re.compile(r"^([a-z][a-z0-9_-]*)\s*:", re.MULTILINE)

TOP_LEVEL_PREFIXES: tuple[str, ...] = (
    "api/",
    "web/",
    "src/",
    "packages/",
    "docs/",
    "scripts/",
    "docker/",
    "deploy/",
    ".agents/",
    ".githooks/",
    ".github/",
)

IGNORED_SEGMENTS: tuple[str, ...] = (
    "/.env",
    "/.venv",
    "/node_modules",
    "/.output",
    "/dist",
    "/build",
    "/worktrees/",
)


def _resolve_candidate_path(raw_token: str) -> Path | None:
    token = raw_token.strip()
    if not token or any(ch in token for ch in (" ", "*", "<", "{")):
        return None
    if token.startswith(("http://", "https://", "/", "~", "$", "@", "#", ".env")):
        return None
    clean = token.split("#", 1)[0].split(":", 1)[0].rstrip("/")
    if not clean or clean in {".", ".."}:
        return None
    if any(seg in f"/{clean}" for seg in IGNORED_SEGMENTS):
        return None
    if clean in {
        "Justfile",
        "Makefile",
        "AGENTS.md",
        "CLAUDE.md",
        "CONTRIBUTING.md",
        "README.md",
        ".gitignore",
    }:
        return REPO_ROOT / clean
    if clean.startswith(TOP_LEVEL_PREFIXES):
        return REPO_ROOT / clean
    return None


def check_docs() -> list[str]:
    errors: list[str] = []
    justfile = REPO_ROOT / "Justfile"
    valid_recipes = (
        set(JUST_RECIPE_DEF_RE.findall(justfile.read_text(encoding="utf-8")))
        if justfile.exists()
        else set()
    )

    for doc_rel in CHECKED_DOCS:
        doc_path = REPO_ROOT / doc_rel
        if not doc_path.exists():
            continue
        content = doc_path.read_text(encoding="utf-8")

        # 1. Verify backticked repo paths & `just <recipe>` commands
        for match in BACKTICK_TOKEN_RE.finditer(content):
            raw = match.group(1)
            resolved = _resolve_candidate_path(raw)
            if resolved is not None and not resolved.exists():
                line = content.count("\n", 0, match.start()) + 1
                errors.append(f"{doc_rel}:{line} references missing path `{raw}`")
            if valid_recipes:
                for jmatch in JUST_CMD_RE.finditer(raw):
                    recipe = jmatch.group(1)
                    if recipe not in valid_recipes and not recipe.startswith("-"):
                        line = content.count("\n", 0, match.start()) + 1
                        errors.append(
                            f"{doc_rel}:{line} references unknown Justfile recipe `just {recipe}`"
                        )

        # 2. Verify relative markdown links
        for match in MD_LINK_RE.finditer(content):
            target = match.group(1).strip()
            if not target or target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            clean_target = target.split("#", 1)[0]
            if clean_target and not (doc_path.parent / clean_target).resolve().exists():
                line = content.count("\n", 0, match.start()) + 1
                errors.append(f"{doc_rel}:{line} broken markdown link `{target}`")

    # 3. Verify every live route file is documented
    for routes_rel, doc_rel in ROUTE_DOC_CHECKS:
        routes_dir = REPO_ROOT / routes_rel
        doc_path = REPO_ROOT / doc_rel
        if routes_dir.exists() and doc_path.exists():
            doc_text = doc_path.read_text(encoding="utf-8")
            for route_file in sorted(routes_dir.iterdir()):
                if route_file.is_file() and route_file.suffix in {".ts", ".tsx", ".py"}:
                    if route_file.name not in doc_text:
                        errors.append(
                            f"{doc_rel} omits live route `{routes_rel}/{route_file.name}`"
                        )

    # 4. Verify every root doc in docs/ is indexed in docs/README.md
    docs_dir = REPO_ROOT / "docs"
    docs_readme = docs_dir / "README.md"
    if docs_readme.exists():
        readme_text = docs_readme.read_text(encoding="utf-8")
        for entry in sorted(docs_dir.iterdir()):
            if (
                entry.is_file()
                and entry.name != "README.md"
                and entry.suffix in {".md", ".html"}
            ):
                if entry.name not in readme_text:
                    errors.append(f"docs/README.md omits root doc `docs/{entry.name}`")

    return errors


def main() -> int:
    errors = check_docs()
    if errors:
        print(f"check-docs failed with {len(errors)} error(s):", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1
    print("check-docs: all agent context paths, links, routes, and recipes verified.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
