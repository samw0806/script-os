"""Switch active project.

    python -m scripts.use_project <slug>

Writes the slug to .current_project so MCP tools and advisor default to it.
"""

from __future__ import annotations

import argparse
import sys

from infra.lib import Paths, repo_root, set_current_project


def main() -> None:
    parser = argparse.ArgumentParser(description="set active script-os project")
    parser.add_argument("slug", help="kebab-case project identifier")
    args = parser.parse_args()

    paths = Paths(args.slug)
    if not paths.root.exists():
        print(f"[err] project not initialized: {paths.root}", file=sys.stderr)
        print(f"      run: python -m scripts.init_project {args.slug}", file=sys.stderr)
        sys.exit(1)

    set_current_project(args.slug)
    print(f"[ok] .current_project -> {args.slug}")


if __name__ == "__main__":
    main()
