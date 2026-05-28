#!/usr/bin/env python3
"""Initialize a Codex-native Paper Loop workspace."""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path


FOLDERS = [
    "data",
    "code",
    "latex",
    "latex/sections",
    "output",
    "references",
    "reviews",
    "logs",
    "shared",
]

SCOREBOARD = """| Round | Review A | Review B | Consensus | Delta | Decision |
|-------|----------|----------|-----------|-------|----------|
"""

WORKLOG = """# Worklog

"""


def find_plugin_root(script_path: Path) -> Path:
    for candidate in script_path.resolve().parents:
        if (candidate / "codex/templates/AGENTS.md").is_file() and (
            candidate / ".codex-plugin/plugin.json"
        ).is_file():
            return candidate
    raise SystemExit("Could not locate Paper Loop plugin root from script path.")


def copy_file(src: Path, dst: Path, force: bool, created: list[str], skipped: list[str]) -> None:
    if dst.exists() and not force:
        skipped.append(str(dst))
        return
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)
    created.append(str(dst))


def write_file(dst: Path, text: str, force: bool, created: list[str], skipped: list[str]) -> None:
    if dst.exists() and not force:
        skipped.append(str(dst))
        return
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(text, encoding="utf-8")
    created.append(str(dst))


def main() -> None:
    parser = argparse.ArgumentParser(description="Initialize a Paper Loop workspace.")
    parser.add_argument("target", nargs="?", default=".", help="Target workspace directory.")
    parser.add_argument("--force", action="store_true", help="Overwrite existing core files.")
    args = parser.parse_args()

    target = Path(args.target).expanduser().resolve()
    plugin_root = find_plugin_root(Path(__file__))
    templates = plugin_root / "codex/templates"

    target.mkdir(parents=True, exist_ok=True)

    created: list[str] = []
    skipped: list[str] = []

    for folder in FOLDERS:
        path = target / folder
        if not path.exists():
            path.mkdir(parents=True)
            created.append(str(path) + "/")

    copy_file(templates / "AGENTS.md", target / "AGENTS.md", args.force, created, skipped)
    copy_file(templates / "paper-spec.md", target / "paper-spec.md", args.force, created, skipped)
    copy_file(templates / "gitignore", target / ".gitignore", args.force, created, skipped)
    copy_file(
        plugin_root / "codex/shared/handoff_schemas.md",
        target / "shared/handoff_schemas.md",
        args.force,
        created,
        skipped,
    )

    write_file(target / "logs/worklog.md", WORKLOG, args.force, created, skipped)
    write_file(target / "reviews/scoreboard.md", SCOREBOARD, args.force, created, skipped)

    print(f"Paper workspace initialized: {target}")
    if created:
        print("Created or updated:")
        for item in created:
            print(f"- {item}")
    if skipped:
        print("Skipped existing files:")
        for item in skipped:
            print(f"- {item}")


if __name__ == "__main__":
    main()
