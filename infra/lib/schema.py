"""JSON schema layer. Decides only whether an artifact is *legal*,
never whether it is good. Creative judgement lives in skills, not here.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import jsonschema
from jsonschema import Draft202012Validator

from .paths import repo_root

KNOWN_TYPES: tuple[str, ...] = (
    "analysis",
    "characters",
    "outline",
    "episode",
    "trope_mapping",
    "rewrite_seed",
    "review",
)


class SchemaError(Exception):
    """Raised when an artifact violates its schema or is structurally invalid."""

    def __init__(self, artifact_type: str, errors: list[str]):
        self.artifact_type = artifact_type
        self.errors = errors
        super().__init__(f"{artifact_type}: " + "; ".join(errors))


def load_schema(artifact_type: str) -> dict[str, Any]:
    if artifact_type not in KNOWN_TYPES:
        raise SchemaError(artifact_type, [f"unknown artifact type {artifact_type!r}"])
    path: Path = repo_root() / "schemas" / f"{artifact_type}.json"
    if not path.exists():
        raise SchemaError(artifact_type, [f"schema file missing: {path}"])
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def validate(artifact_type: str, payload: Any) -> None:
    """Validate payload against the JSON schema for artifact_type.

    Raises SchemaError with the full list of validation errors. Does not return
    on success — runtime callers should treat a non-raise as pass.
    """
    schema = load_schema(artifact_type)
    validator = Draft202012Validator(schema)
    errors = sorted(validator.iter_errors(payload), key=lambda e: list(e.absolute_path))
    if errors:
        rendered = [_format_error(e) for e in errors]
        raise SchemaError(artifact_type, rendered)


def _format_error(err: jsonschema.ValidationError) -> str:
    path = ".".join(str(p) for p in err.absolute_path) or "<root>"
    return f"{path}: {err.message}"
