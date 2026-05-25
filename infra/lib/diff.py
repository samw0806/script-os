"""Version diff. Used by MCP diff_versions to produce a human-readable
summary of what changed between two versions of an artifact.
"""

from __future__ import annotations

import difflib
import json
from pathlib import Path
from typing import Any

from .artifact_store import ArtifactStore
from .paths import Paths


def diff_artifacts(
    paths: Paths,
    artifact_type: str,
    artifact_id: str,
    version_a: int,
    version_b: int,
) -> str:
    store = ArtifactStore(paths)
    a = store.load_artifact(artifact_type, artifact_id, version=version_a)
    b = store.load_artifact(artifact_type, artifact_id, version=version_b)

    text_a = _stringify(a)
    text_b = _stringify(b)

    diff = difflib.unified_diff(
        text_a.splitlines(keepends=True),
        text_b.splitlines(keepends=True),
        fromfile=f"{artifact_type}/{artifact_id}.v{version_a}",
        tofile=f"{artifact_type}/{artifact_id}.v{version_b}",
        n=3,
    )
    return "".join(diff) or "(no textual diff)"


def _stringify(payload: Any) -> str:
    if isinstance(payload, (dict, list)):
        return json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True)
    return str(payload)
