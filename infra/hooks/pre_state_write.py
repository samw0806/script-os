"""PreToolUse hook for Write / Edit.

Lets non-state writes through. For state-path writes:
  1. boundary check (banned fields like camera/lens/framing)
  2. integrity check (json parseable, basic shape)
  3. schema validation (jsonschema for json artifacts; skip for md)

Exit codes:
  0  pass — let Claude Code proceed with the write
  2  block — message on stderr is surfaced back to the LLM
"""

from __future__ import annotations

import json
from typing import Any

from infra.hooks._common import (
    boundary_check,
    emit_block,
    emit_pass,
    parse_state_target,
    read_hook_payload,
)
from infra.lib import SchemaError, validate


def _extract_content(tool_input: dict[str, Any]) -> str | None:
    """Get the about-to-be-written content from the tool input.

    Write: {"file_path", "content"}
    Edit:  {"file_path", "old_string", "new_string", ...} — Edit modifies in place,
            but for state files we still want the *final* state. We can't know
            it without applying the edit; the simplest correct move is to require
            full content via Write for state artifacts. So for Edit on a state
            path, fall back to: read current file (if exists), apply replacement,
            and validate the result.
    """
    if "content" in tool_input:
        return tool_input.get("content")
    return None


def _apply_edit_preview(target_path, tool_input: dict[str, Any]) -> str | None:
    old_string = tool_input.get("old_string")
    new_string = tool_input.get("new_string")
    if old_string is None or new_string is None or not target_path.exists():
        return None
    try:
        current = target_path.read_text(encoding="utf-8")
    except OSError:
        return None
    if tool_input.get("replace_all"):
        return current.replace(old_string, new_string)
    return current.replace(old_string, new_string, 1)


def main() -> None:
    payload = read_hook_payload()
    tool_name = payload.get("tool_name", "")
    tool_input = payload.get("tool_input") or {}

    # Only inspect Write/Edit on state paths.
    if tool_name not in {"Write", "Edit"}:
        emit_pass()

    file_path = tool_input.get("file_path", "")
    target = parse_state_target(file_path)
    if target is None:
        emit_pass()

    # Resolve final content
    content_str = _extract_content(tool_input)
    if content_str is None and tool_name == "Edit":
        content_str = _apply_edit_preview(target.abs_path, tool_input)
    if content_str is None:
        emit_block(
            f"[hook] cannot determine final content for {file_path}; use Write with full content for state artifacts"
        )

    # Markdown artifacts: only boundary check on string body
    if target.ext == "md":
        for banned in ("camera:", "lens:", "framing:", "storyboard_grammar:", "shot_list:"):
            if banned in content_str:
                emit_block(
                    f"[hook] state-md artifact contains banned field marker {banned!r} (visual-layer)"
                )
        emit_pass()

    # JSON artifacts: integrity + boundary + schema
    try:
        parsed = json.loads(content_str)
    except json.JSONDecodeError as e:
        emit_block(f"[hook] invalid JSON: {e.msg} at line {e.lineno} col {e.colno}")

    if not isinstance(parsed, dict):
        emit_block(f"[hook] artifact root must be a JSON object, got {type(parsed).__name__}")

    if "id" not in parsed:
        emit_block(f"[hook] artifact must include 'id' field at top level")

    violations = boundary_check(parsed)
    if violations:
        emit_block("[hook] " + "; ".join(violations))

    try:
        validate(target.artifact_type, parsed)
    except SchemaError as e:
        msg = "; ".join(e.errors[:5])
        more = f" ({len(e.errors) - 5} more)" if len(e.errors) > 5 else ""
        emit_block(f"[hook] schema {target.artifact_type}: {msg}{more}")

    emit_pass()


if __name__ == "__main__":
    main()
