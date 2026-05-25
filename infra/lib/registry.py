"""Project-level artifact index.

registry.json shape:
{
  "slug": "hongguo-fucheng-zhansi",
  "phase": "drafting",
  "artifacts": {
    "<artifact_type>": {
      "<artifact_id>": {
        "latest_version": 3,
        "status": "draft" | "release_ready",
        "updated_at": "2026-05-25T16:08:13Z"
      }
    }
  }
}
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .paths import Paths


class Registry:
    def __init__(self, paths: Paths):
        self.paths = paths

    # --- io ---------------------------------------------------------------

    def load(self) -> dict[str, Any]:
        if not self.paths.registry_json.exists():
            return {"slug": self.paths.slug, "phase": "init", "artifacts": {}}
        with self.paths.registry_json.open("r", encoding="utf-8") as f:
            return json.load(f)

    def save(self, data: dict[str, Any]) -> None:
        self.paths.registry_json.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.paths.registry_json.with_suffix(".json.tmp")
        with tmp.open("w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        tmp.replace(self.paths.registry_json)

    # --- queries ----------------------------------------------------------

    def status(self) -> dict[str, Any]:
        return self.load()

    def latest_version(self, artifact_type: str, artifact_id: str) -> int:
        reg = self.load()
        return (
            reg.get("artifacts", {})
            .get(artifact_type, {})
            .get(artifact_id, {})
            .get("latest_version", 0)
        )

    def get_status(self, artifact_type: str, artifact_id: str) -> str:
        reg = self.load()
        return (
            reg.get("artifacts", {})
            .get(artifact_type, {})
            .get(artifact_id, {})
            .get("status", "draft")
        )

    def list_artifacts(self, artifact_type: str | None = None) -> dict[str, Any]:
        reg = self.load()
        if artifact_type is None:
            return reg.get("artifacts", {})
        return reg.get("artifacts", {}).get(artifact_type, {})

    # --- mutators ---------------------------------------------------------

    def bump_version(self, artifact_type: str, artifact_id: str) -> int:
        reg = self.load()
        atypes = reg.setdefault("artifacts", {})
        bucket = atypes.setdefault(artifact_type, {})
        entry = bucket.setdefault(
            artifact_id, {"latest_version": 0, "status": "draft", "updated_at": _now()}
        )
        entry["latest_version"] = int(entry.get("latest_version", 0)) + 1
        entry["updated_at"] = _now()
        entry.setdefault("status", "draft")
        self.save(reg)
        return entry["latest_version"]

    def promote(self, artifact_type: str, artifact_id: str) -> None:
        reg = self.load()
        entry = reg.get("artifacts", {}).get(artifact_type, {}).get(artifact_id)
        if not entry:
            raise KeyError(f"unknown artifact: {artifact_type}/{artifact_id}")
        entry["status"] = "release_ready"
        entry["updated_at"] = _now()
        self.save(reg)

    def set_phase(self, phase: str) -> None:
        reg = self.load()
        reg["phase"] = phase
        self.save(reg)


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
