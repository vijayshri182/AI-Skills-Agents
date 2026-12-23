import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

CONTROLLER = Path(__file__).resolve().parents[1] / "scripts" / "vet_controller.py"


def _run(args, cwd, env):
    return subprocess.run([sys.executable, str(CONTROLLER)] + args, capture_output=True, text=True, cwd=cwd, env=env)


def _setup(root, items):
    state_dir = root / ".opencode" / "vet"
    state_dir.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ)
    env["VET_STATE_DIR"] = str(state_dir)
    _run(["init"], root, env)
    wbs = state_dir / "ledgers" / "WBS.json"
    wbs.parent.mkdir(parents=True, exist_ok=True)
    wbs.write_text(json.dumps({"schema_version": 1, "items": items}), encoding="utf-8")
    return env


def test_zero_ready_marker_present():
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        items = [{"id": "B1", "title": "blocked", "priority": "P0", "status": "BLOCKED",
                  "dependencies": [], "acceptance_criteria": ["x"], "owner": "EM", "owned_paths": ["a.py"],
                  "closure_evidence": {}, "blocker": {"description": "dep", "owner": "EM", "unblock": "wait"}}]
        env = _setup(root, items)
        _run(["refresh"], root, env)
        r = _run(["next", "--max-parallel", "5"], root, env)
        assert r.returncode == 0
        out = json.loads(r.stdout)
        assert out.get("zero_ready") is True
        assert out.get("selected", []) == []


def test_reopen_invalidates_closure_evidence():
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        items = [{"id": "A", "title": "done", "priority": "P0", "status": "CLOSED",
                  "dependencies": [], "acceptance_criteria": ["x"], "owner": "EM", "owned_paths": ["a.py"],
                  "closure_evidence": {"ba_definition": "d", "pa_pre_review": "p", "developer_result": "dev",
                                      "qa_result": "qa", "pa_post_review": "pp", "ba_acceptance": "ba",
                                      "em_acceptance": "em"}, "gate_status": {g: "PASS" for g in
                  ("ba_definition", "pa_pre_review", "developer_result", "qa_result", "pa_post_review",
                   "ba_acceptance", "em_acceptance")}}]
        env = _setup(root, items)
        _run(["refresh"], root, env)
        r = _run(["reopen", "A", "--to", "REWORK", "--reason", "test"], root, env)
        assert r.returncode == 0
        # After reopen, gate_status must be reset to PENDING and closure_evidence cleared.
        wbs = Path(env["VET_STATE_DIR"]) / "ledgers" / "WBS.json"
        data = json.loads(wbs.read_text(encoding="utf-8"))
        item = data["items"][0]
        assert item["status"] == "REWORK"
        assert item.get("closure_evidence") == {}
        assert all(v == "PENDING" for v in (item.get("gate_status") or {}).values())


def test_failed_gate_blocks_selection():
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        items = [{"id": "A", "title": "ready", "priority": "P1", "status": "READY",
                  "dependencies": [], "acceptance_criteria": ["y"], "owner": "EM", "owned_paths": ["b.py"],
                  "closure_evidence": {}, "gate_status": {"qa_result": "FAIL"}}]
        env = _setup(root, items)
        _run(["refresh"], root, env)
        r = _run(["next", "--max-parallel", "5"], root, env)
        assert r.returncode == 0
        out = json.loads(r.stdout)
        selected = [s["id"] for s in out.get("selected", [])]
        assert "A" not in selected
        assert any(n["id"] == "A" for n in out.get("not_selected", []))

def test_mark_reopen_invalidates_evidence():
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        items = [{"id": "A", "title": "done", "priority": "P0", "status": "CLOSED",
                  "dependencies": [], "acceptance_criteria": ["x"], "owner": "EM", "owned_paths": ["a.py"],
                  "closure_evidence": {"ba_definition": "d", "pa_pre_review": "p", "developer_result": "dev",
                                      "qa_result": "qa", "pa_post_review": "pp", "ba_acceptance": "ba",
                                      "em_acceptance": "em"}, "gate_status": {g: "PASS" for g in
                  ("ba_definition", "pa_pre_review", "developer_result", "qa_result", "pa_post_review",
                   "ba_acceptance", "em_acceptance")}}]
        env = _setup(root, items)
        _run(["refresh"], root, env)
        r = _run(["mark", "A", "REWORK"], root, env)
        assert r.returncode == 0
        wbs = Path(env["VET_STATE_DIR"]) / "ledgers" / "WBS.json"
        data = json.loads(wbs.read_text(encoding="utf-8"))
        item = data["items"][0]
        assert item["status"] == "REWORK"
        assert item.get("closure_evidence") == {}
        assert all(v == "PENDING" for v in (item.get("gate_status") or {}).values())


def test_review_fail_clears_evidence():
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        items = [{"id": "A", "title": "done", "priority": "P0", "status": "REVIEW",
                  "dependencies": [], "acceptance_criteria": ["x"], "owner": "EM", "owned_paths": ["a.py"],
                  "closure_evidence": {"ba_definition": "d", "pa_pre_review": "p", "developer_result": "dev",
                                      "qa_result": "qa", "pa_post_review": "pp", "ba_acceptance": "ba",
                                      "em_acceptance": "em"}, "gate_status": {g: "PASS" for g in
                  ("ba_definition", "pa_pre_review", "developer_result", "qa_result", "pa_post_review",
                   "ba_acceptance", "em_acceptance")}}]
        env = _setup(root, items)
        _run(["refresh"], root, env)
        r = _run(["review", "A", "qa_result", "FAIL", "--evidence", "defect", "--reviewer", "QA"], root, env)
        assert r.returncode == 0
        wbs = Path(env["VET_STATE_DIR"]) / "ledgers" / "WBS.json"
        data = json.loads(wbs.read_text(encoding="utf-8"))
        item = data["items"][0]
        assert (item.get("gate_status") or {}).get("qa_result") == "FAIL"
        assert (item.get("closure_evidence") or {}).get("qa_result") == ""


def test_defect_close_requires_evidence():
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        items = [{"id": "A", "title": "w", "priority": "P1", "status": "READY",
                  "dependencies": [], "acceptance_criteria": ["y"], "owner": "EM", "owned_paths": ["b.py"],
                  "closure_evidence": {}, "defects": [{"id": "D1", "description": "d", "owner": "EM", "gate": "qa_result", "status": "OPEN"}]}]
        env = _setup(root, items)
        _run(["refresh"], root, env)
        # empty evidence must fail
        r = _run(["defect-close", "A", "D1", "--evidence", ""], root, env)
        assert r.returncode != 0
        # non-empty evidence succeeds
        r = _run(["defect-close", "A", "D1", "--evidence", "fixed"], root, env)
        assert r.returncode == 0


def test_checkpoint_honors_max_parallel():
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        items = [{"id": "A", "title": "ready", "priority": "P1", "status": "READY",
                  "dependencies": [], "acceptance_criteria": ["y"], "owner": "EM", "owned_paths": ["b.py"],
                  "closure_evidence": {}},
                 {"id": "B", "title": "ready2", "priority": "P1", "status": "READY",
                  "dependencies": [], "acceptance_criteria": ["y"], "owner": "EM", "owned_paths": ["c.py"],
                  "closure_evidence": {}}]
        env = _setup(root, items)
        # set max_parallel=2 in state
        state_path = Path(env["VET_STATE_DIR"]) / "state" / "PROJECT_STATE.json"
        st = json.loads(state_path.read_text(encoding="utf-8"))
        st["max_parallel"] = 2
        state_path.write_text(json.dumps(st), encoding="utf-8")
        _run(["refresh"], root, env)
        r = _run(["checkpoint-save"], root, env)
        assert r.returncode == 0
        cp = json.loads(r.stdout)
        assert cp["available_slots"] == 2
