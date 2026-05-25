"""Runtime门面 — the *only* thing that actually persists artifacts.

Skills never call this directly. Either:
  - LLM writes a draft via Claude Code's Write tool to state/<type>/<id>.{json,md},
    PostToolUse hook calls ArtifactStore.commit_existing(...) to version-bump it.
  - MCP server uses it internally (e.g. promote_to_release).

Guarantees on every commit:
  1. Schema validation (json artifacts) — SchemaError propagates if invalid
  2. Atomic copy to versions/<type>/<id>.v<n>.<ext>
  3. Registry update (latest_version, updated_at, status defaults to draft)
  4. Audit log entry

Markdown artifacts (episodes/E01.md) are persisted as-is; we record
the byte hash for diff purposes but skip schema validation.
"""

from __future__ import annotations

import hashlib
import json
import shutil
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .audit import Audit
from .paths import Paths
from .registry import Registry
from .schema import SchemaError, validate


@dataclass(frozen=True)
class CommitResult:
    artifact_type: str
    artifact_id: str
    version: int
    versioned_path: Path
    sha256: str


class ArtifactStore:
    def __init__(self, paths: Paths):
        self.paths = paths
        self.registry = Registry(paths)
        self.audit = Audit(paths)

    # --- public api -------------------------------------------------------

    def commit_existing(
        self,
        artifact_type: str,
        artifact_id: str,
        actor: str = "claude-code",
        skill: str | None = None,
    ) -> CommitResult:
        """Promote whatever currently sits at state/<type>/<id>.{json,md}
        into a new version, update registry, append audit.
        """
        live = self._locate_live(artifact_type, artifact_id)
        ext = live.suffix.lstrip(".")
        payload = self._load_for_validation(live, ext)

        if ext == "json":
            validate(artifact_type, payload)

        version = self.registry.bump_version(artifact_type, artifact_id)
        target = self.paths.versioned_file(artifact_type, artifact_id, version, ext)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(live, target)

        digest = _sha256(target)
        self.audit.write(
            "artifact_committed",
            artifact_type=artifact_type,
            artifact_id=artifact_id,
            version=version,
            sha256=digest,
            actor=actor,
            skill=skill,
        )

        return CommitResult(
            artifact_type=artifact_type,
            artifact_id=artifact_id,
            version=version,
            versioned_path=target,
            sha256=digest,
        )

    def load_artifact(
        self,
        artifact_type: str,
        artifact_id: str,
        version: int | None = None,
    ) -> dict[str, Any] | str:
        """Read a specific version (or latest if None)."""
        live_candidates = [
            self.paths.artifact_file(artifact_type, artifact_id, "json"),
            self.paths.artifact_file(artifact_type, artifact_id, "md"),
        ]
        if version is None:
            for live in live_candidates:
                if live.exists():
                    return self._read(live, live.suffix.lstrip("."))
            raise FileNotFoundError(
                f"no live artifact: {artifact_type}/{artifact_id}"
            )

        for ext in ("json", "md"):
            candidate = self.paths.versioned_file(artifact_type, artifact_id, version, ext)
            if candidate.exists():
                return self._read(candidate, ext)
        raise FileNotFoundError(
            f"version {version} not found: {artifact_type}/{artifact_id}"
        )

    def promote(self, artifact_type: str, artifact_id: str) -> None:
        self.registry.promote(artifact_type, artifact_id)
        self.audit.write(
            "promotion", artifact_type=artifact_type, artifact_id=artifact_id
        )

    # --- internals --------------------------------------------------------

    def _locate_live(self, artifact_type: str, artifact_id: str) -> Path:
        for ext in ("json", "md"):
            p = self.paths.artifact_file(artifact_type, artifact_id, ext)
            if p.exists():
                return p
        raise FileNotFoundError(
            f"no live artifact found at state/{artifact_type}/{artifact_id}.{{json,md}}"
        )

    def _load_for_validation(self, path: Path, ext: str) -> Any:
        if ext == "json":
            with path.open("r", encoding="utf-8") as f:
                return json.load(f)
        return path.read_text(encoding="utf-8")

    def _read(self, path: Path, ext: str) -> dict[str, Any] | str:
        if ext == "json":
            with path.open("r", encoding="utf-8") as f:
                return json.load(f)
        return path.read_text(encoding="utf-8")


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


__all__ = ["ArtifactStore", "CommitResult", "SchemaError"]
