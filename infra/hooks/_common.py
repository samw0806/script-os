"""Shared utilities for pre/post state-write hooks."""

from __future__ import annotations

import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from infra.lib import repo_root

# Matches /<repo>/projects/<slug>/state/<type>/<id>.<ext>
_STATE_PATH_RE = re.compile(
    r"^projects/(?P<slug>[^/]+)/state/(?P<type>[^/]+)/(?P<id>[^/.]+)\.(?P<ext>json|md)$"
)

BANNED_FIELDS = ("camera", "lens", "framing", "storyboard_grammar", "shot_list")


@dataclass(frozen=True)
class StateTarget:
    slug: str
    artifact_type: str
    artifact_id: str
    ext: str
    abs_path: Path


def read_hook_payload() -> dict[str, Any]:
    """Claude Code pipes a JSON payload on stdin.

    Shape: {"session_id", "tool_name", "tool_input": {...}, "cwd", ...}
    """
    raw = sys.stdin.read()
    if not raw.strip():
        return {}
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return {}


def parse_state_target(file_path: str) -> StateTarget | None:
    """Return StateTarget if file_path is a state-managed artifact path; else None.

    Accepts either absolute or repo-relative paths.
    """
    p = Path(file_path)
    root = repo_root()
    try:
        rel = p.resolve().relative_to(root)
    except (ValueError, OSError):
        rel = p
    m = _STATE_PATH_RE.match(str(rel).replace("\\", "/"))
    if not m:
        return None
    return StateTarget(
        slug=m["slug"],
        artifact_type=m["type"],
        artifact_id=m["id"],
        ext=m["ext"],
        abs_path=(root / rel).resolve(),
    )


def boundary_check(payload: dict[str, Any]) -> list[str]:
    """Return list of boundary violations (banned field names present)."""
    if not isinstance(payload, dict):
        return []
    found = [k for k in BANNED_FIELDS if k in payload]
    return [f"banned field '{k}': screenplay-layer artifact must not contain visual-layer fields" for k in found]


def emit_block(reason: str) -> None:
    """Block the tool call and surface reason to the LLM via stderr."""
    sys.stderr.write(reason.rstrip() + "\n")
    sys.exit(2)


def emit_pass() -> None:
    sys.exit(0)
