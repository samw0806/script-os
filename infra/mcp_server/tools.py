"""Read + dry-run MCP tools. No persistence; that's runtime's job.

Every handler either resolves slug from arg or .current_project. None of these
write anything except log_decision (which is audit-only, not state).
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from infra.lib import (
    Audit,
    ArtifactStore,
    Paths,
    Registry,
    SchemaError,
    diff_artifacts,
    resolve_slug,
    validate,
)


# ----- helpers ----------------------------------------------------------------


def _project_meta(paths: Paths) -> dict[str, Any]:
    if not paths.project_json.exists():
        return {}
    with paths.project_json.open("r", encoding="utf-8") as f:
        return json.load(f)


# ----- tool handlers ----------------------------------------------------------


def get_project_status(slug: str | None = None) -> dict[str, Any]:
    """Return phase / registry overview / recent audit for the active project.

    `slug` is optional — defaults to .current_project.
    """
    slug = resolve_slug(slug)
    paths = Paths(slug)
    if not paths.root.exists():
        return {"error": f"project not initialized: {slug}"}
    return {
        "slug": slug,
        "project": _project_meta(paths),
        "registry": Registry(paths).load(),
        "recent_audit": Audit(paths).tail(20),
    }


def list_artifacts(slug: str | None = None, artifact_type: str | None = None) -> dict[str, Any]:
    """List artifacts (optionally filtered to one type)."""
    slug = resolve_slug(slug)
    paths = Paths(slug)
    return {
        "slug": slug,
        "filter": artifact_type,
        "artifacts": Registry(paths).list_artifacts(artifact_type),
    }


def load_artifact(
    artifact_type: str,
    artifact_id: str = "main",
    version: int | None = None,
    slug: str | None = None,
) -> dict[str, Any]:
    """Load latest (or specific) version of an artifact."""
    slug = resolve_slug(slug)
    paths = Paths(slug)
    try:
        content = ArtifactStore(paths).load_artifact(artifact_type, artifact_id, version)
    except FileNotFoundError as e:
        return {"error": str(e)}
    return {
        "slug": slug,
        "artifact_type": artifact_type,
        "artifact_id": artifact_id,
        "version": version,
        "content": content,
    }


def validate_draft(artifact_type: str, payload: Any) -> dict[str, Any]:
    """Dry-run validate a draft payload against the schema. Does not persist."""
    try:
        validate(artifact_type, payload)
    except SchemaError as e:
        return {"ok": False, "errors": e.errors}
    return {"ok": True, "errors": []}


def diff_versions(
    artifact_type: str,
    artifact_id: str,
    version_a: int,
    version_b: int,
    slug: str | None = None,
) -> dict[str, Any]:
    """Unified diff between two versions of an artifact."""
    slug = resolve_slug(slug)
    paths = Paths(slug)
    try:
        diff = diff_artifacts(paths, artifact_type, artifact_id, version_a, version_b)
    except FileNotFoundError as e:
        return {"error": str(e)}
    return {
        "slug": slug,
        "artifact_type": artifact_type,
        "artifact_id": artifact_id,
        "from": version_a,
        "to": version_b,
        "diff": diff,
    }


def log_decision(
    decision: str,
    reason: str,
    related_artifacts: list[dict[str, Any]] | None = None,
    slug: str | None = None,
) -> dict[str, Any]:
    """Append a creative-decision entry to audit.jsonl (NOT a state mutation).

    related_artifacts: optional list of {artifact_type, artifact_id, version}.
    """
    slug = resolve_slug(slug)
    paths = Paths(slug)
    Audit(paths).write(
        "decision",
        decision=decision,
        reason=reason,
        related_artifacts=related_artifacts or [],
    )
    return {"slug": slug, "logged": True}


# Registry of {tool_name: (handler, json_schema_for_args)}
TOOL_REGISTRY: dict[str, dict[str, Any]] = {
    "get_project_status": {
        "fn": get_project_status,
        "description": "Get current phase, registry overview, and recent audit for a project. slug defaults to .current_project.",
        "input_schema": {
            "type": "object",
            "properties": {"slug": {"type": "string"}},
        },
    },
    "list_artifacts": {
        "fn": list_artifacts,
        "description": "List artifacts in the active project (optionally filtered to one type).",
        "input_schema": {
            "type": "object",
            "properties": {
                "slug": {"type": "string"},
                "artifact_type": {"type": "string"},
            },
        },
    },
    "load_artifact": {
        "fn": load_artifact,
        "description": "Load an artifact (latest or specific version). artifact_id defaults to 'main'.",
        "input_schema": {
            "type": "object",
            "required": ["artifact_type"],
            "properties": {
                "slug": {"type": "string"},
                "artifact_type": {"type": "string"},
                "artifact_id": {"type": "string"},
                "version": {"type": "integer"},
            },
        },
    },
    "validate_draft": {
        "fn": validate_draft,
        "description": "Dry-run validate a draft payload against the schema. Returns {ok, errors}. Does not persist.",
        "input_schema": {
            "type": "object",
            "required": ["artifact_type", "payload"],
            "properties": {
                "artifact_type": {"type": "string"},
                "payload": {},
            },
        },
    },
    "diff_versions": {
        "fn": diff_versions,
        "description": "Unified diff between two versions of an artifact.",
        "input_schema": {
            "type": "object",
            "required": ["artifact_type", "artifact_id", "version_a", "version_b"],
            "properties": {
                "slug": {"type": "string"},
                "artifact_type": {"type": "string"},
                "artifact_id": {"type": "string"},
                "version_a": {"type": "integer"},
                "version_b": {"type": "integer"},
            },
        },
    },
    "log_decision": {
        "fn": log_decision,
        "description": "Append a creative-decision entry to the project audit log. NOT a state mutation.",
        "input_schema": {
            "type": "object",
            "required": ["decision", "reason"],
            "properties": {
                "slug": {"type": "string"},
                "decision": {"type": "string"},
                "reason": {"type": "string"},
                "related_artifacts": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "artifact_type": {"type": "string"},
                            "artifact_id": {"type": "string"},
                            "version": {"type": "integer"},
                        },
                    },
                },
            },
        },
    },
}
