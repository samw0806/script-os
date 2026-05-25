"""Internal smoke test — run with: PYTHONPATH=. python -m scripts._smoke_test"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from infra.lib import Paths, Registry, SchemaError, validate
from scripts.init_project import init_project

SLUG = "smoke-test"


def banner(t: str) -> None:
    print(f"\n=== {t} ===")


def step_init() -> Paths:
    banner("step 1: init project")
    paths = Paths(SLUG)
    if paths.root.exists():
        import shutil
        shutil.rmtree(paths.root)
    paths = init_project(SLUG, title="冒烟测试项目")
    assert paths.root.exists(), "root not created"
    assert paths.project_json.exists(), "project.json missing"
    assert paths.registry_json.exists(), "registry.json missing"
    assert paths.state_dir.exists(), "state/ missing"
    print(f"[ok] project root: {paths.root.relative_to(ROOT)}")
    print(f"[ok] state types: {sorted(p.name for p in paths.state_dir.iterdir())}")
    return paths


def step_validate_good(paths: Paths) -> None:
    banner("step 2: validate a valid characters payload")
    payload = {
        "id": "main",
        "characters": [
            {
                "char_id": "C01",
                "name": "顾长安",
                "surface": "落魄外卖小哥",
                "real": "顾氏集团失踪继承人",
                "flaw": "为母仇被仇恨支配",
                "drive": "找出害死母亲的真凶",
                "role_in_payoff": "protagonist_release",
            }
        ],
        "relationship_map": [],
    }
    try:
        validate("characters", payload)
        print("[ok] valid payload passed schema")
    except SchemaError as e:
        print(f"[FAIL] valid payload rejected: {e.errors}")
        sys.exit(1)


def step_validate_bad_missing(paths: Paths) -> None:
    banner("step 3: validate payload missing required field")
    bad = {"id": "main", "characters": []}  # missing relationship_map; characters too short
    try:
        validate("characters", bad)
        print("[FAIL] invalid payload incorrectly accepted")
        sys.exit(1)
    except SchemaError as e:
        print(f"[ok] rejected with errors: {e.errors[:2]}")


def step_validate_bad_boundary(paths: Paths) -> None:
    banner("step 4: validate payload containing banned visual-layer field")
    bad = {
        "id": "main",
        "characters": [
            {
                "char_id": "C01",
                "name": "x",
                "surface": "x",
                "real": "x",
                "flaw": "x",
                "drive": "x",
                "role_in_payoff": "protagonist_release",
            }
        ],
        "relationship_map": [],
        "camera": "wide shot",
    }
    try:
        validate("characters", bad)
        print("[FAIL] boundary violation incorrectly accepted")
        sys.exit(1)
    except SchemaError as e:
        print(f"[ok] boundary rejected with: {e.errors[0]}")


def step_pre_hook_block(paths: Paths) -> None:
    banner("step 5: pre_state_write hook should BLOCK bad write")
    target = paths.artifact_file("characters", "main", "json")
    bad_payload = {"id": "main", "characters": [], "camera": "wide"}
    hook_input = {
        "tool_name": "Write",
        "tool_input": {
            "file_path": str(target),
            "content": json.dumps(bad_payload, ensure_ascii=False),
        },
    }
    proc = subprocess.run(
        [sys.executable, "-m", "infra.hooks.pre_state_write"],
        input=json.dumps(hook_input),
        capture_output=True,
        text=True,
        env={**os.environ, "PYTHONPATH": str(ROOT)},
        cwd=str(ROOT),
    )
    if proc.returncode == 2 and "banned field" in proc.stderr.lower() or "camera" in proc.stderr.lower():
        print(f"[ok] hook blocked with: {proc.stderr.strip()}")
    else:
        print(f"[FAIL] expected block (exit 2), got exit {proc.returncode}")
        print(f"  stderr: {proc.stderr}")
        sys.exit(1)


def step_pre_hook_pass_then_post_commit(paths: Paths) -> None:
    banner("step 6: pre hook PASS + post hook commit")
    target = paths.artifact_file("characters", "main", "json")
    good_payload = {
        "id": "main",
        "characters": [
            {
                "char_id": "C01",
                "name": "顾长安",
                "surface": "落魄外卖小哥",
                "real": "失踪继承人",
                "flaw": "仇恨控制",
                "drive": "找凶手",
                "role_in_payoff": "protagonist_release",
            }
        ],
        "relationship_map": [],
    }
    content = json.dumps(good_payload, ensure_ascii=False, indent=2)
    hook_input = {
        "tool_name": "Write",
        "tool_input": {"file_path": str(target), "content": content},
    }

    # 6a: pre hook should pass
    proc = subprocess.run(
        [sys.executable, "-m", "infra.hooks.pre_state_write"],
        input=json.dumps(hook_input),
        capture_output=True,
        text=True,
        env={**os.environ, "PYTHONPATH": str(ROOT)},
        cwd=str(ROOT),
    )
    if proc.returncode != 0:
        print(f"[FAIL] pre hook blocked valid write: {proc.stderr}")
        sys.exit(1)
    print(f"[ok] pre hook accepted valid payload")

    # 6b: simulate Claude Code actually writing the file
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    print(f"[ok] file written: {target.relative_to(ROOT)}")

    # 6c: post hook should commit -> bump version, audit
    proc = subprocess.run(
        [sys.executable, "-m", "infra.hooks.post_state_write"],
        input=json.dumps(hook_input),
        capture_output=True,
        text=True,
        env={**os.environ, "PYTHONPATH": str(ROOT)},
        cwd=str(ROOT),
    )
    if proc.returncode != 0:
        print(f"[FAIL] post hook errored: {proc.stderr}")
        sys.exit(1)

    # Verify post-conditions
    reg = Registry(paths).load()
    entry = reg["artifacts"].get("characters", {}).get("main")
    assert entry is not None, "registry entry missing after commit"
    assert entry["latest_version"] == 1, f"expected v1, got v{entry['latest_version']}"
    versioned = paths.versioned_file("characters", "main", 1, "json")
    assert versioned.exists(), f"versioned file missing: {versioned}"
    audit = paths.audit_log.read_text(encoding="utf-8").strip().splitlines()
    assert any('"artifact_committed"' in ln for ln in audit), "audit missing commit event"
    print(f"[ok] post hook committed v{entry['latest_version']}")
    print(f"[ok] versioned file: {versioned.relative_to(ROOT)}")
    print(f"[ok] audit lines: {len(audit)}")


def step_post_hook_second_commit(paths: Paths) -> None:
    banner("step 7: second commit -> v2")
    target = paths.artifact_file("characters", "main", "json")
    # Update content slightly
    payload = json.loads(target.read_text(encoding="utf-8"))
    payload["characters"][0]["surface"] = "外卖骑手"
    target.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    hook_input = {
        "tool_name": "Write",
        "tool_input": {"file_path": str(target), "content": target.read_text(encoding="utf-8")},
    }
    proc = subprocess.run(
        [sys.executable, "-m", "infra.hooks.post_state_write"],
        input=json.dumps(hook_input),
        capture_output=True,
        text=True,
        env={**os.environ, "PYTHONPATH": str(ROOT)},
        cwd=str(ROOT),
    )
    assert proc.returncode == 0, f"post hook failed: {proc.stderr}"

    reg = Registry(paths).load()
    v = reg["artifacts"]["characters"]["main"]["latest_version"]
    assert v == 2, f"expected v2, got v{v}"
    v2_file = paths.versioned_file("characters", "main", 2, "json")
    assert v2_file.exists(), "v2 file missing"
    print(f"[ok] second commit -> v{v}, v2 file at {v2_file.relative_to(ROOT)}")


def step_mcp_tools_smoke(paths: Paths) -> None:
    banner("step 8: MCP tool handlers (in-process)")
    from infra.lib import set_current_project
    from infra.mcp_server.tools import (
        get_project_status,
        list_artifacts,
        load_artifact,
        validate_draft,
        diff_versions,
        log_decision,
    )
    set_current_project(SLUG)

    s = get_project_status()
    assert s["slug"] == SLUG and s["project"]["title"] == "冒烟测试项目"
    print("[ok] get_project_status")

    arts = list_artifacts(artifact_type="characters")
    assert "main" in arts["artifacts"]
    print(f"[ok] list_artifacts: {list(arts['artifacts'].keys())}")

    loaded = load_artifact("characters", "main", version=1)
    assert loaded["content"]["id"] == "main"
    print(f"[ok] load_artifact v1: char C01 surface = {loaded['content']['characters'][0]['surface']}")

    v = validate_draft("characters", {"id": "x", "characters": [], "relationship_map": []})
    assert v["ok"] is False  # characters minItems 1
    print(f"[ok] validate_draft rejects empty characters: {v['errors'][:1]}")

    v_good = validate_draft("characters", {
        "id": "x",
        "characters": [{"char_id": "C01", "name": "x", "surface": "x", "real": "x", "flaw": "x", "drive": "x", "role_in_payoff": "protagonist_release"}],
        "relationship_map": [],
    })
    assert v_good["ok"] is True
    print("[ok] validate_draft accepts valid payload")

    diff = diff_versions("characters", "main", 1, 2)
    assert "外卖骑手" in diff["diff"] or "外卖小哥" in diff["diff"]
    print("[ok] diff_versions shows surface change")

    log_decision(
        decision="把主角职业改成外卖骑手",
        reason="更贴近当代年轻观众生活体验",
    )
    audit_text = paths.audit_log.read_text(encoding="utf-8")
    assert '"decision"' in audit_text
    print("[ok] log_decision appended to audit")


def main() -> None:
    paths = step_init()
    step_validate_good(paths)
    step_validate_bad_missing(paths)
    step_validate_bad_boundary(paths)
    step_pre_hook_block(paths)
    step_pre_hook_pass_then_post_commit(paths)
    step_post_hook_second_commit(paths)
    step_mcp_tools_smoke(paths)
    print("\n=== smoke test passed (8/8 steps) ===")


if __name__ == "__main__":
    main()
