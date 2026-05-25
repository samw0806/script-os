"""Path resolution. Single source of truth for where things live on disk.

Does NOT do schema, versioning, or creative logic.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


def repo_root() -> Path:
    """Return the script-os repo root.

    Resolution order:
      1. SCRIPT_OS_ROOT environment variable
      2. Walk up from this file until we hit a directory containing pyproject.toml
    """
    env = os.environ.get("SCRIPT_OS_ROOT")
    if env:
        return Path(env).resolve()
    here = Path(__file__).resolve()
    for parent in [here, *here.parents]:
        if (parent / "pyproject.toml").exists() and (parent / "infra").is_dir():
            return parent
    raise RuntimeError("Could not locate script-os repo root.")


def project_root(slug: str) -> Path:
    return repo_root() / "projects" / slug


def current_project_file() -> Path:
    return repo_root() / ".current_project"


def current_project_slug() -> str | None:
    """Read the active project slug from .current_project. Returns None if unset."""
    f = current_project_file()
    if not f.exists():
        return None
    val = f.read_text(encoding="utf-8").strip()
    return val or None


def set_current_project(slug: str) -> None:
    current_project_file().write_text(slug + "\n", encoding="utf-8")


def resolve_slug(slug: str | None = None) -> str:
    """Caller passed a slug or wants the current one. Raise if neither resolves."""
    if slug:
        return slug
    current = current_project_slug()
    if current is None:
        raise RuntimeError(
            "no active project. either pass slug= or set one via "
            "`python -m scripts.use_project <slug>`"
        )
    return current


@dataclass(frozen=True)
class Paths:
    """All paths for a single project."""

    slug: str

    @property
    def root(self) -> Path:
        return project_root(self.slug)

    @property
    def project_json(self) -> Path:
        return self.root / "project.json"

    @property
    def registry_json(self) -> Path:
        return self.root / "registry.json"

    @property
    def audit_log(self) -> Path:
        return self.root / "audit.jsonl"

    @property
    def state_dir(self) -> Path:
        return self.root / "state"

    @property
    def versions_dir(self) -> Path:
        return self.root / "versions"

    @property
    def staging_dir(self) -> Path:
        return self.root / "_staging"

    def state_type_dir(self, artifact_type: str) -> Path:
        return self.state_dir / artifact_type

    def versions_type_dir(self, artifact_type: str) -> Path:
        return self.versions_dir / artifact_type

    def artifact_file(self, artifact_type: str, artifact_id: str, ext: str = "json") -> Path:
        """Live (latest) artifact path that LLM writes through."""
        return self.state_type_dir(artifact_type) / f"{artifact_id}.{ext}"

    def versioned_file(self, artifact_type: str, artifact_id: str, version: int, ext: str = "json") -> Path:
        return self.versions_type_dir(artifact_type) / f"{artifact_id}.v{version}.{ext}"

    def schema_for(self, artifact_type: str) -> Path:
        return repo_root() / "schemas" / f"{artifact_type}.json"

    def episode_md(self, episode_id: str) -> Path:
        return self.state_type_dir("episodes") / f"{episode_id}.md"

    def ensure_dirs(self) -> None:
        for d in (self.root, self.state_dir, self.versions_dir, self.staging_dir):
            d.mkdir(parents=True, exist_ok=True)
