"""PostToolUse hook for Write / Edit.

After Claude Code writes to projects/<slug>/state/<type>/<id>.<ext>:
  - call ArtifactStore.commit_existing → version bump, audit log
  - silent on success (don't pollute conversation context)
  - on failure, exit 1 with stderr message so LLM sees the problem

Note: PreToolUse already validated. Post should rarely fail here, but we
guard for cases like out-of-sync state (file disappeared between pre and post).
"""

from __future__ import annotations

import sys

from infra.hooks._common import parse_state_target, read_hook_payload
from infra.lib import ArtifactStore, Paths


def main() -> None:
    payload = read_hook_payload()
    tool_name = payload.get("tool_name", "")
    tool_input = payload.get("tool_input") or {}

    if tool_name not in {"Write", "Edit"}:
        sys.exit(0)

    target = parse_state_target(tool_input.get("file_path", ""))
    if target is None:
        sys.exit(0)

    try:
        store = ArtifactStore(Paths(target.slug))
        store.commit_existing(
            artifact_type=target.artifact_type,
            artifact_id=target.artifact_id,
            actor="claude-code",
        )
    except Exception as e:  # noqa: BLE001
        # Silent on success; loud on failure.
        sys.stderr.write(f"[post-hook] commit failed: {type(e).__name__}: {e}\n")
        sys.exit(1)

    sys.exit(0)


if __name__ == "__main__":
    main()
