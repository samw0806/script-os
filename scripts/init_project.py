"""Initialize a new screenplay project.

    python -m scripts.init_project <slug> [--title "项目标题"] [--set-current]

Creates:
    projects/<slug>/
      ├── project.json
      ├── registry.json
      ├── audit.jsonl       (empty)
      ├── state/{analysis,characters,outline,episodes,trope_mapping,rewrite_seed,review}/
      ├── versions/
      └── _staging/

If --set-current is passed (or it's the first project), also writes
.current_project so MCP tools default to it.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone

from infra.lib import KNOWN_TYPES, Audit, Paths, Registry, repo_root, set_current_project


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def init_project(slug: str, title: str | None = None, force: bool = False) -> Paths:
    paths = Paths(slug)
    if paths.root.exists() and not force:
        raise SystemExit(f"project already exists: {paths.root}")

    paths.ensure_dirs()
    for atype in KNOWN_TYPES:
        if atype == "episode":
            (paths.state_dir / "episodes").mkdir(parents=True, exist_ok=True)
        else:
            paths.state_type_dir(atype).mkdir(parents=True, exist_ok=True)

    meta = {
        "slug": slug,
        "title": title or slug,
        "created_at": _now(),
    }
    paths.project_json.write_text(
        json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    Registry(paths).save({"slug": slug, "phase": "init", "artifacts": {}})
    Audit(paths).write("project_initialized", slug=slug, title=meta["title"])

    return paths


def main() -> None:
    parser = argparse.ArgumentParser(description="init a script-os project")
    parser.add_argument("slug", help="kebab-case project identifier")
    parser.add_argument("--title", help="human-readable title")
    parser.add_argument("--force", action="store_true", help="overwrite existing")
    parser.add_argument(
        "--set-current",
        action="store_true",
        help="write .current_project (default if no current set)",
    )
    args = parser.parse_args()

    paths = init_project(args.slug, args.title, args.force)
    print(f"[ok] initialized: {paths.root.relative_to(repo_root())}")

    current_file = repo_root() / ".current_project"
    if args.set_current or not current_file.exists():
        set_current_project(args.slug)
        print(f"[ok] .current_project -> {args.slug}")


if __name__ == "__main__":
    main()
