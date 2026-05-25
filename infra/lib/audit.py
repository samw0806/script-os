"""Append-only audit log. One JSON line per event.

Event kinds (free-form, but conventional):
  - "skill_invoked"     : a cognition skill ran
  - "artifact_committed": runtime persisted an artifact
  - "hook_block"        : pre_state_write rejected something
  - "promotion"         : draft -> release_ready
  - "decision"          : LLM logged a creative decision via MCP
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any

from .paths import Paths


class Audit:
    def __init__(self, paths: Paths):
        self.paths = paths

    def write(self, event: str, **fields: Any) -> None:
        self.paths.audit_log.parent.mkdir(parents=True, exist_ok=True)
        record = {
            "ts": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "event": event,
            **fields,
        }
        with self.paths.audit_log.open("a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")

    def tail(self, n: int = 50) -> list[dict[str, Any]]:
        if not self.paths.audit_log.exists():
            return []
        with self.paths.audit_log.open("r", encoding="utf-8") as f:
            lines = f.readlines()[-n:]
        out: list[dict[str, Any]] = []
        for ln in lines:
            ln = ln.strip()
            if not ln:
                continue
            try:
                out.append(json.loads(ln))
            except json.JSONDecodeError:
                continue
        return out
