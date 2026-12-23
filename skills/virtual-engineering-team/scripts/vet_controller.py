#!/usr/bin/env python3
"""Deterministic, file-backed VET work queue. It never launches agents or edits project code."""
from __future__ import annotations
import argparse, json, os, sys
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path.cwd()
BASE = Path(os.environ.get("VET_STATE_DIR", ".opencode/vet")).expanduser()
if not BASE.is_absolute():
    BASE = (ROOT / BASE)
BASE = BASE.resolve()
STATE = BASE / "state" / "PROJECT_STATE.json"
WBS = BASE / "ledgers" / "WBS.json"
DECISIONS = BASE / "ledgers" / "DECISIONS.jsonl"
EXECUTION = BASE / "ledgers" / "EXECUTION.jsonl"
BLOCKERS = BASE / "ledgers" / "BLOCKERS.jsonl"
CHECKPOINT = BASE / "state" / "CHECKPOINT.json"
LOCK = BASE / "state" / ".controller.lock"
TERMINAL = {"CLOSED"}
VALID = {"NOT STARTED", "READY", "IN PROGRESS", "REVIEW", "REWORK", "CLOSED", "BLOCKED"}
ACTIVE_STATUSES = {"IN PROGRESS", "REVIEW", "REWORK"}
CLOSURE_GATES = ("ba_definition", "pa_pre_review", "developer_result", "qa_result", "pa_post_review", "ba_acceptance", "em_acceptance")
GATE_STATUSES = {"PASS", "FAIL", "BLOCKED", "PENDING", "N/A"}
REVIEW_OUTCOMES = {"PASS", "FAIL", "BLOCKED"}
DEFECT_STATUSES = {"OPEN", "CLOSED"}
ALLOWED_TRANSITIONS = {
    "NOT STARTED": {"READY", "BLOCKED"},
    "READY": {"IN PROGRESS", "BLOCKED", "NOT STARTED"},
    "IN PROGRESS": {"REVIEW", "REWORK", "BLOCKED", "READY"},
    "REVIEW": {"REWORK", "CLOSED", "BLOCKED", "IN PROGRESS"},
    "REWORK": {"IN PROGRESS", "REVIEW", "BLOCKED"},
    "BLOCKED": {"READY", "NOT STARTED"},
    "CLOSED": {"REWORK", "IN PROGRESS", "REVIEW"},
}

def now():
    return datetime.now(timezone.utc).isoformat()

def read_json(path, default):
    if not path.exists(): return default
    try: return json.loads(path.read_text(encoding="utf-8-sig"))
    except Exception as e: raise SystemExit(f"ERROR: cannot parse {path}: {e}")

def write_json(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    tmp.replace(path)

def append(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f: f.write(json.dumps(obj, ensure_ascii=False) + "\n")

@contextmanager
def locked():
    LOCK.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(str(LOCK), os.O_CREAT | os.O_RDWR)
    try:
        if os.name == "nt":
            import msvcrt
            msvcrt.locking(fd, msvcrt.LK_LOCK, 1)
        else:
            import fcntl
            fcntl.flock(fd, fcntl.LOCK_EX)
        yield
    finally:
        try:
            if os.name == "nt":
                import msvcrt
                try:
                    msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)
                except OSError:
                    pass
            else:
                import fcntl
                fcntl.flock(fd, fcntl.LOCK_UN)
        finally:
            os.close(fd)

def _err(msg):
    raise SystemExit(f"ERROR: {msg}")

def _is_str_list(value):
    return isinstance(value, list) and all(isinstance(x, str) for x in value)

def _is_dict_str_str(value):
    return isinstance(value, dict) and all(isinstance(k, str) and isinstance(v, str) for k, v in value.items())

def _validate_list_of_dicts(items, path, item_id, field, required_keys):
    if items is None:
        return
    if not isinstance(items, list):
        _err(f"{path} item {item_id} {field} must be a list.")
    for i, obj in enumerate(items):
        if not isinstance(obj, dict):
            _err(f"{path} item {item_id} {field}[{i}] must be an object.")
        for k in required_keys:
            if k not in obj:
                _err(f"{path} item {item_id} {field}[{i}] missing required key {k!r}.")
        for k, v in obj.items():
            if not isinstance(k, str):
                _err(f"{path} item {item_id} {field}[{i}] keys must be strings.")

def validate_wbs(wbs, path=WBS):
    if not isinstance(wbs, dict):
        _err(f"{path} must contain a JSON object.")
    items = wbs.get("items")
    if not isinstance(items, list):
        _err(f"{path} field 'items' must be a list.")
    seen = set()
    ids = []
    for i, item in enumerate(items):
        if not isinstance(item, dict):
            _err(f"{path} item at index {i} must be an object.")
        item_id = item.get("id")
        if not isinstance(item_id, str) or not item_id.strip():
            _err(f"{path} item at index {i} requires a non-empty string id.")
        if item_id in seen:
            _err(f"{path} contains duplicate id: {item_id}")
        seen.add(item_id)
        ids.append(item_id)
        status = item.get("status")
        if status not in VALID:
            _err(f"{path} item {item_id} has invalid status: {status!r}")
        deps = item.get("dependencies", [])
        if not _is_str_list(deps):
            _err(f"{path} item {item_id} dependencies must be a list of strings.")
        paths = item.get("owned_paths", [])
        if not _is_str_list(paths):
            _err(f"{path} item {item_id} owned_paths must be a list of strings.")
        if item_id in deps:
            _err(f"{path} item {item_id} cannot depend on itself.")
        ce = item.get("closure_evidence", {})
        if ce is None:
            ce = {}
            item["closure_evidence"] = ce
        if not isinstance(ce, dict):
            _err(f"{path} item {item_id} closure_evidence must be an object.")
        for k, v in ce.items():
            if not isinstance(k, str) or not isinstance(v, str):
                _err(f"{path} item {item_id} closure_evidence keys/values must be strings.")
        blocker = item.get("blocker")
        if blocker is not None and not isinstance(blocker, dict):
            _err(f"{path} item {item_id} blocker must be an object.")
        # gate_status
        gs = item.get("gate_status")
        if gs is not None:
            if not isinstance(gs, dict):
                _err(f"{path} item {item_id} gate_status must be an object.")
            for k, v in gs.items():
                if k not in CLOSURE_GATES:
                    _err(f"{path} item {item_id} gate_status has unknown gate: {k!r}")
                if v not in GATE_STATUSES:
                    _err(f"{path} item {item_id} gate_status[{k}] invalid: {v!r}")
        # applicable_gates
        ag = item.get("applicable_gates")
        if ag is not None:
            if not _is_str_list(ag):
                _err(f"{path} item {item_id} applicable_gates must be a list of strings.")
            unknown = [g for g in ag if g not in CLOSURE_GATES]
            if unknown:
                _err(f"{path} item {item_id} applicable_gates unknown: {', '.join(unknown)}")
        # review_history
        _validate_list_of_dicts(item.get("review_history"), path, item_id, "review_history",
            ("gate", "iteration", "outcome"))
        for r in (item.get("review_history") or []):
            if r.get("gate") not in CLOSURE_GATES:
                _err(f"{path} item {item_id} review_history gate invalid: {r.get('gate')!r}")
            if r.get("outcome") not in REVIEW_OUTCOMES:
                _err(f"{path} item {item_id} review_history outcome invalid: {r.get('outcome')!r}")
            if not isinstance(r.get("iteration"), int):
                _err(f"{path} item {item_id} review_history iteration must be int.")
            if not isinstance(r.get("evidence", ""), str):
                _err(f"{path} item {item_id} review_history evidence must be string.")
        # defects
        _validate_list_of_dicts(item.get("defects"), path, item_id, "defects", ("id", "description", "owner", "status"))
        for d in (item.get("defects") or []):
            if d.get("status") not in DEFECT_STATUSES:
                _err(f"{path} item {item_id} defect status invalid: {d.get('status')!r}")
        # agent_sessions
        _validate_list_of_dicts(item.get("agent_sessions"), path, item_id, "agent_sessions",
            ("role", "agent_identity", "session_id"))
        # goal fields
        for gf in ("goal_ref", "goal_contribution"):
            v = item.get(gf)
            if v is not None and not isinstance(v, str):
                _err(f"{path} item {item_id} {gf} must be a string.")
    known = set(ids)
    for item in items:
        missing = [d for d in item.get("dependencies", []) if d not in known]
        if missing:
            _err(f"{path} item {item['id']} has unknown dependencies: {', '.join(missing)}")
    # Closure integrity: a CLOSED item must satisfy all applicable gates and have no open defects.
    for item in items:
        if item.get("status") != "CLOSED":
            continue
        iid = item.get("id")
        applicable = item.get("applicable_gates")
        if applicable is None:
            applicable = list(CLOSURE_GATES)
        ce = item.get("closure_evidence") or {}
        gs = item.get("gate_status") or {}
        for g in CLOSURE_GATES:
            st = gs.get(g)
            if st is None:
                st = "PASS" if (isinstance(ce.get(g), str) and ce.get(g, "").strip()) else "PENDING"
            if g not in applicable:
                if st != "N/A":
                    _err(f"{path} item {iid} is CLOSED but gate {g} must be N/A (not applicable).")
                if not (isinstance(ce.get(g), str) and ce.get(g, "").strip()):
                    _err(f"{path} item {iid} is CLOSED but gate {g} (N/A) lacks a documented reason.")
            else:
                if st != "PASS":
                    _err(f"{path} item {iid} is CLOSED but gate {g} is {st}, not PASS.")
                if not (isinstance(ce.get(g), str) and ce.get(g, "").strip()):
                    _err(f"{path} item {iid} is CLOSED but gate {g} lacks evidence.")
        open_defs = [d.get("id") for d in (item.get("defects") or []) if isinstance(d, dict) and d.get("status") == "OPEN"]
        if open_defs:
            _err(f"{path} item {iid} is CLOSED but has open defects: {', '.join(open_defs)}")
    return wbs

def load(validate=True):
    if not WBS.exists(): raise SystemExit("WBS missing. Run init, then populate requirements; no work is inferred.")
    wbs = read_json(WBS, {"items": []})
    return validate_wbs(wbs) if validate else wbs

def init(args):
    if any(p.exists() for p in (STATE, WBS, DECISIONS, EXECUTION, BLOCKERS)):
        raise SystemExit("Existing VET state found. Refusing to overwrite; inspect and reconcile it.")
    for p in (STATE, WBS):
        p.parent.mkdir(parents=True, exist_ok=True)
    write_json(WBS, {"schema_version": 1, "items": []})
    write_json(STATE, {"schema_version": 1, "project_root": str(ROOT.resolve()), "branch": None,
        "head": None, "last_refresh": None, "max_parallel": 5, "active": [], "status": "INITIALIZED",
        "project_goal": None})
    print(f"Initialized empty VET state at {BASE}. Add WBS items before dispatch.")

def refresh(args):
    with locked():
        state = read_json(STATE, None)
        if state is None: raise SystemExit("State missing; run init.")
        wbs = load()
        ids = [item.get("id") for item in wbs.get("items", [])]
        active = [i for i in ids if any(x.get("id") == i and x.get("status") in ACTIVE_STATUSES for x in wbs.get("items", []))]
        state["last_refresh"] = now()
        state["wbs_items"] = len(wbs.get("items", []))
        state["active"] = active
        state["max_parallel"] = max(1, min(int(state.get("max_parallel", 5) or 5), 5))
        state["status"] = "REFRESHED"
        write_json(STATE, state)
        print(f"Refreshed {state['wbs_items']} WBS items at {state['last_refresh']}.")

def state_cmd(args):
    s = read_json(STATE, None)
    if s is None: raise SystemExit("State missing; run init.")
    w = load()
    counts = {}
    for i in w.get("items", []): counts[i.get("status", "UNKNOWN")] = counts.get(i.get("status", "UNKNOWN"), 0) + 1
    active = [i["id"] for i in w.get("items", []) if i.get("status") in ACTIVE_STATUSES]
    open_defects = sum(1 for i in w.get("items", []) for d in (i.get("defects") or []) if isinstance(d, dict) and d.get("status") == "OPEN")
    failed_gates = sum(1 for i in w.get("items", []) for g, st in (i.get("gate_status") or {}).items() if st in ("FAIL", "BLOCKED"))
    s = dict(s)
    s["active"] = active
    s["wbs_items"] = len(w.get("items", []))
    s.setdefault("project_root", str(ROOT.resolve()))
    print(json.dumps({"state": s, "counts": counts, "open_defects": open_defects, "failed_or_blocked_gates": failed_gates,
        "items": w.get("items", [])}, indent=2))

def _gate_effective(item, gate):
    gs = item.get("gate_status") or {}
    if gate in gs and gs[gate] in GATE_STATUSES:
        return gs[gate]
    ce = item.get("closure_evidence") or {}
    v = ce.get(gate)
    if isinstance(v, str) and v.strip():
        return "PASS"
    return "PENDING"

def _validate_closure(item, wbs):
    required = item.get("closure_evidence") or {}
    if not isinstance(required, dict):
        _err(f"Item {item.get('id')} closure_evidence must be an object.")
    gs = item.get("gate_status") or {}
    if not isinstance(gs, dict):
        _err(f"Item {item.get('id')} gate_status must be an object.")
    applicable = item.get("applicable_gates")
    if applicable is None:
        applicable = list(CLOSURE_GATES)
    if not _is_str_list(applicable):
        _err(f"Item {item.get('id')} applicable_gates must be a list of strings.")
    missing = []
    failed = []
    for g in CLOSURE_GATES:
        status = _gate_effective(item, g)
        if g not in applicable:
            if status != "N/A":
                failed.append(f"{g} must be N/A (not applicable)")
            if not (isinstance(required.get(g), str) and required.get(g, "").strip()):
                missing.append(g)
            continue
        if status != "PASS":
            if status == "PENDING" and not (isinstance(required.get(g), str) and required.get(g, "").strip()):
                missing.append(g)
            else:
                failed.append(f"{g}={status}")
        else:
            if not (isinstance(required.get(g), str) and required.get(g, "").strip()):
                missing.append(g)
    if missing:
        raise SystemExit("Refusing CLOSED: missing closure evidence: " + ", ".join(missing))
    if failed:
        raise SystemExit("Refusing CLOSED: gates not PASS: " + "; ".join(failed))
    open_defects = [d.get("id") for d in (item.get("defects") or []) if isinstance(d, dict) and d.get("status") == "OPEN"]
    if open_defects:
        raise SystemExit("Refusing CLOSED: open defects: " + ", ".join(open_defects))
    items = {x["id"]: x for x in wbs.get("items", [])}
    unmet = [d for d in item.get("dependencies", []) if items.get(d, {}).get("status") != "CLOSED"]
    if unmet:
        raise SystemExit("Refusing CLOSED: dependencies not closed: " + ", ".join(unmet))

def next_cmd(args):
    s, w = read_json(STATE, None), load()
    if s is None: raise SystemExit("State missing; run init.")
    max_parallel = min(max(args.max_parallel, 1), 5)
    active_items = [x for x in w["items"] if x.get("status") in ACTIVE_STATUSES]
    slots = max(0, max_parallel - len(active_items))
    occupied = {p for x in active_items for p in x.get("owned_paths", [])}
    closed = {x["id"] for x in w["items"] if x.get("status") == "CLOSED"}
    selected = []
    not_selected = []
    for x in w["items"]:
        if x.get("status") != "READY":
            continue
        reasons = []
        if not set(x.get("dependencies", [])).issubset(closed):
            reasons.append("dependency")
        paths = set(x.get("owned_paths", []))
        if paths & occupied:
            reasons.append("path conflict")
        open_defects = [d for d in (x.get("defects") or []) if isinstance(d, dict) and d.get("status") == "OPEN"]
        if open_defects:
            reasons.append("open defects")
        applicable = x.get("applicable_gates")
        if applicable is None:
            applicable = list(CLOSURE_GATES)
        failed_gates = [g for g in (applicable or []) if _gate_effective(x, g) in ("FAIL", "BLOCKED")]
        if failed_gates:
            reasons.append("failed gates: " + ", ".join(failed_gates))
        if len(selected) >= slots:
            reasons.append("concurrency")
        if reasons:
            not_selected.append({"id": x.get("id"), "reason": ", ".join(dict.fromkeys(reasons))})
            continue
        selected.append(x)
        occupied.update(paths)
    print(json.dumps({"available_slots": slots, "max_parallel": max_parallel, "active": [x.get("id") for x in active_items],
        "selected": selected, "not_selected": not_selected, "zero_ready": (len(selected) == 0)}, indent=2))

def mark(args):
    with locked():
        w = load()
        item = next((x for x in w["items"] if x.get("id") == args.id), None)
        if item is None: raise SystemExit(f"Unknown WBS id: {args.id}")
        if args.status not in VALID: raise SystemExit(f"Invalid status: {args.status}")
        old = item.get("status")
        if args.status == old:
            print(f"{args.id}: {old} -> {args.status} (no-op)")
            return
        allowed = ALLOWED_TRANSITIONS.get(old, set())
        if args.status not in allowed:
            raise SystemExit(f"Invalid transition for {args.id}: {old} -> {args.status}")
        if args.status == "BLOCKED":
            raise SystemExit("Use blocker command for BLOCKED so blocker metadata is recorded.")
        if args.status == "CLOSED":
            _validate_closure(item, w)
        if old == "CLOSED" and args.status != "CLOSED":
            item["gate_status"] = {g: "PENDING" for g in CLOSURE_GATES}
            item["closure_evidence"] = {}
        item["status"], item["updated_at"] = args.status, now()
        if old == "BLOCKED" or args.status != "BLOCKED":
            item.pop("blocker", None)
        if args.evidence: item.setdefault("evidence", []).append({"at": now(), "note": args.evidence})
        append(DECISIONS, {"at": now(), "type": "STATUS", "wbs_id": args.id, "from": old, "to": args.status, "reason": args.evidence})
        write_json(WBS, w)
        print(f"{args.id}: {old} -> {args.status}")

def blocker(args):
    with locked():
        w = load()
        item = next((x for x in w["items"] if x.get("id") == args.id), None)
        if item is None: raise SystemExit(f"Unknown WBS id: {args.id}")
        old = item.get("status")
        if old == "CLOSED":
            raise SystemExit(f"Refusing to block CLOSED item {args.id}; reopen via an explicit audited process is not supported by controller.")
        if old == "BLOCKED":
            pass
        elif "BLOCKED" not in ALLOWED_TRANSITIONS.get(old, set()):
            raise SystemExit(f"Invalid transition for {args.id}: {old} -> BLOCKED")
        item["status"] = "BLOCKED"
        item["updated_at"] = now()
        item["blocker"] = {"description": args.description, "owner": args.owner, "unblock": args.unblock, "at": now()}
        append(BLOCKERS, {"at": now(), "wbs_id": args.id, **item["blocker"]})
        append(DECISIONS, {"at": now(), "type": "BLOCKED", "wbs_id": args.id, "from": old, "to": "BLOCKED", "reason": args.description})
        write_json(WBS, w)
        print(f"{args.id} marked BLOCKED; unrelated READY work remains eligible.")

def review_cmd(args):
    with locked():
        w = load()
        item = next((x for x in w["items"] if x.get("id") == args.id), None)
        if item is None: raise SystemExit(f"Unknown WBS id: {args.id}")
        if args.gate not in CLOSURE_GATES:
            raise SystemExit(f"Unknown gate: {args.gate}")
        if args.outcome not in REVIEW_OUTCOMES:
            raise SystemExit(f"Invalid outcome: {args.outcome}")
        gs = item.setdefault("gate_status", {})
        rh = item.setdefault("review_history", [])
        prior = [r for r in rh if isinstance(r, dict) and r.get("gate") == args.gate]
        if args.iteration is not None:
            iteration = args.iteration
        else:
            iteration = (max((r.get("iteration", 0) for r in prior), default=0) + 1)
        record = {"gate": args.gate, "iteration": iteration, "outcome": args.outcome,
            "evidence": args.evidence, "reviewer": args.reviewer, "at": now()}
        rh.append(record)
        gs[args.gate] = args.outcome
        if args.outcome == "FAIL":
            ce = item.setdefault("closure_evidence", {})
            ce[args.gate] = ""
        old = item.get("status")
        if args.outcome == "FAIL" and old in ("CLOSED", "REVIEW", "IN PROGRESS"):
            item["status"] = "REWORK"
            item["updated_at"] = now()
            append(DECISIONS, {"at": now(), "type": "REOPEN", "wbs_id": args.id, "from": old, "to": "REWORK",
                "reason": f"review FAIL on {args.gate} (iteration {iteration}): {args.evidence}"})
        else:
            item["updated_at"] = now()
        if args.evidence:
            item.setdefault("evidence", []).append({"at": now(), "note": args.evidence})
        append(DECISIONS, {"at": now(), "type": "REVIEW", "wbs_id": args.id, "gate": args.gate,
            "iteration": iteration, "outcome": args.outcome, "reviewer": args.reviewer, "reason": args.evidence})
        write_json(WBS, w)
        print(f"{args.id}: review {args.gate} iteration {iteration} = {args.outcome}")

def defect_add_cmd(args):
    with locked():
        w = load()
        item = next((x for x in w["items"] if x.get("id") == args.id), None)
        if item is None: raise SystemExit(f"Unknown WBS id: {args.id}")
        if args.gate not in CLOSURE_GATES:
            raise SystemExit(f"Unknown gate: {args.gate}")
        defects = item.setdefault("defects", [])
        did = args.defect_id or f"DEF-{len(defects) + 1}"
        if any(isinstance(d, dict) and d.get("id") == did for d in defects):
            raise SystemExit(f"Duplicate defect id: {did}")
        defect = {"id": did, "description": args.description, "owner": args.owner, "gate": args.gate,
            "status": "OPEN", "at": now()}
        defects.append(defect)
        # Invalidate the affected gate so the item cannot be re-closed
        # without independent re-review (mirrors review FAIL).
        gs = item.setdefault("gate_status", {})
        gs[args.gate] = "FAIL"
        ce = item.setdefault("closure_evidence", {})
        ce[args.gate] = ""
        old = item.get("status")
        if old == "CLOSED":
            item["status"] = "REWORK"
            item["updated_at"] = now()
            append(DECISIONS, {"at": now(), "type": "REOPEN", "wbs_id": args.id, "from": old, "to": "REWORK",
                "reason": f"defect {did} discovered: {args.description}"})
        else:
            item["updated_at"] = now()
        append(DECISIONS, {"at": now(), "type": "DEFECT_OPEN", "wbs_id": args.id, "defect_id": did,
            "gate": args.gate, "owner": args.owner, "reason": args.description})
        write_json(WBS, w)
        print(f"{args.id}: defect {did} recorded (OPEN)")

def defect_close_cmd(args):
    with locked():
        w = load()
        item = next((x for x in w["items"] if x.get("id") == args.id), None)
        if item is None: raise SystemExit(f"Unknown WBS id: {args.id}")
        defects = item.get("defects", [])
        d = next((x for x in defects if isinstance(x, dict) and x.get("id") == args.defect_id), None)
        if d is None:
            raise SystemExit(f"Unknown defect id: {args.defect_id}")
        if not (isinstance(args.evidence, str) and args.evidence.strip()):
            raise SystemExit("Defect closure requires non-empty --evidence.")
        d["status"] = "CLOSED"
        d["closed_at"] = now()
        d["evidence"] = args.evidence
        item["updated_at"] = now()
        append(DECISIONS, {"at": now(), "type": "DEFECT_CLOSE", "wbs_id": args.id, "defect_id": args.defect_id,
            "reason": args.evidence})
        write_json(WBS, w)
        print(f"{args.id}: defect {args.defect_id} CLOSED")

def reopen_cmd(args):
    with locked():
        w = load()
        item = next((x for x in w["items"] if x.get("id") == args.id), None)
        if item is None: raise SystemExit(f"Unknown WBS id: {args.id}")
        old = item.get("status")
        target = args.to
        if target not in {"REWORK", "IN PROGRESS", "REVIEW", "READY"}:
            raise SystemExit(f"Invalid reopen target: {target}")
        item["status"] = target
        # Invalidate prior closure evidence so a reopened item cannot be
        # re-closed without fresh review evidence (F1 fix).
        item["gate_status"] = {g: "PENDING" for g in CLOSURE_GATES}
        item["closure_evidence"] = {}
        item["updated_at"] = now()
        item.setdefault("evidence", []).append({"at": now(), "note": f"REOPEN: {args.reason}"})
        append(DECISIONS, {"at": now(), "type": "REOPEN", "wbs_id": args.id, "from": old, "to": target, "reason": args.reason})
        write_json(WBS, w)
        print(f"{args.id}: {old} -> {target} (reopen); closure evidence invalidated")

def agent_cmd(args):
    with locked():
        w = load()
        item = next((x for x in w["items"] if x.get("id") == args.id), None)
        if item is None: raise SystemExit(f"Unknown WBS id: {args.id}")
        sessions = item.setdefault("agent_sessions", [])
        record = {"role": args.role, "agent_identity": args.agent_identity, "session_id": args.session_id,
            "assignment": args.assignment, "result": args.result, "at": now()}
        sessions.append(record)
        append(EXECUTION, {"at": now(), "wbs_id": args.id, **record})
        item["updated_at"] = now()
        write_json(WBS, w)
        print(f"{args.id}: recorded {args.role} session {args.session_id}")

def goal_set_cmd(args):
    with locked():
        state = read_json(STATE, None)
        if state is None: raise SystemExit("State missing; run init.")
        if args.file:
            p = Path(args.file)
            if not p.exists(): raise SystemExit(f"File not found: {p}")
            text = p.read_text(encoding="utf-8")
            source = str(p.resolve())
        else:
            text = args.text
            source = "inline"
        state["project_goal"] = {"source": source, "text": text, "set_at": now()}
        write_json(STATE, state)
        print(f"Project goal set from {source}.")

def goal_show_cmd(args):
    state = read_json(STATE, None)
    if state is None: raise SystemExit("State missing; run init.")
    print(json.dumps(state.get("project_goal"), indent=2))

def _compute_next(w, max_parallel=5):
    max_parallel = max(1, min(int(max_parallel or 5), 5))
    active_items = [x for x in w["items"] if x.get("status") in ACTIVE_STATUSES]
    slots = max(0, max_parallel - len(active_items))
    occupied = {p for x in active_items for p in x.get("owned_paths", [])}
    closed = {x["id"] for x in w["items"] if x.get("status") == "CLOSED"}
    selected = []
    for x in w["items"]:
        if x.get("status") != "READY":
            continue
        reasons = []
        if not set(x.get("dependencies", [])).issubset(closed):
            reasons.append("dependency")
        paths = set(x.get("owned_paths", []))
        if paths & occupied:
            reasons.append("path conflict")
        open_defects = [d for d in (x.get("defects") or []) if isinstance(d, dict) and d.get("status") == "OPEN"]
        if open_defects:
            reasons.append("open defects")
        applicable = x.get("applicable_gates")
        if applicable is None:
            applicable = list(CLOSURE_GATES)
        failed_gates = [g for g in (applicable or []) if _gate_effective(x, g) in ("FAIL", "BLOCKED")]
        if failed_gates:
            reasons.append("failed gates: " + ", ".join(failed_gates))
        if len(selected) >= slots:
            reasons.append("concurrency")
        if reasons:
            continue
        selected.append(x.get("id"))
        occupied.update(paths)
    return active_items, selected, slots

def checkpoint_save_cmd(args):
    with locked():
        state = read_json(STATE, None)
        if state is None: raise SystemExit("State missing; run init.")
        w = load()
        active_items, selected, slots = _compute_next(w, state.get("max_parallel", 5))
        blocked = [{"id": i.get("id"), "blocker": i.get("blocker")} for i in w.get("items", []) if i.get("status") == "BLOCKED"]
        counts = {}
        for i in w.get("items", []):
            counts[i.get("status", "UNKNOWN")] = counts.get(i.get("status", "UNKNOWN"), 0) + 1
        open_defects = [{"wbs_id": i.get("id"), "defect_id": d.get("id")} for i in w.get("items", [])
            for d in (i.get("defects") or []) if isinstance(d, dict) and d.get("status") == "OPEN"]
        cp = {"at": now(), "project_root": state.get("project_root"), "branch": state.get("branch"),
            "head": state.get("head"), "goal": state.get("project_goal"), "counts": counts,
            "active": [x.get("id") for x in active_items], "blocked": blocked,
            "available_slots": slots, "next_eligible": selected, "open_defects": open_defects}
        write_json(CHECKPOINT, cp)
        print(json.dumps(cp, indent=2))

def checkpoint_show_cmd(args):
    cp = read_json(CHECKPOINT, None)
    if cp is None:
        raise SystemExit("Checkpoint missing; run checkpoint-save.")
    print(json.dumps(cp, indent=2))

def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("init"); a.set_defaults(fn=init)
    a = sub.add_parser("refresh"); a.set_defaults(fn=refresh)
    a = sub.add_parser("state"); a.set_defaults(fn=state_cmd)
    a = sub.add_parser("next"); a.add_argument("--max-parallel", type=int, default=5); a.set_defaults(fn=next_cmd)
    a = sub.add_parser("mark"); a.add_argument("id"); a.add_argument("status", choices=sorted(VALID)); a.add_argument("--evidence", default=""); a.set_defaults(fn=mark)
    a = sub.add_parser("blocker"); a.add_argument("id"); a.add_argument("--description", required=True); a.add_argument("--owner", required=True); a.add_argument("--unblock", required=True); a.set_defaults(fn=blocker)
    a = sub.add_parser("review"); a.add_argument("id"); a.add_argument("gate", choices=sorted(CLOSURE_GATES)); a.add_argument("outcome", choices=sorted(REVIEW_OUTCOMES)); a.add_argument("--evidence", default=""); a.add_argument("--reviewer", required=True); a.add_argument("--iteration", type=int, default=None); a.set_defaults(fn=review_cmd)
    a = sub.add_parser("defect-add"); a.add_argument("id"); a.add_argument("--description", required=True); a.add_argument("--owner", required=True); a.add_argument("--gate", default="qa_result", choices=sorted(CLOSURE_GATES)); a.add_argument("--defect-id", default=None); a.set_defaults(fn=defect_add_cmd)
    a = sub.add_parser("defect-close"); a.add_argument("id"); a.add_argument("defect_id"); a.add_argument("--evidence", default=""); a.set_defaults(fn=defect_close_cmd)
    a = sub.add_parser("reopen"); a.add_argument("id"); a.add_argument("--to", required=True, choices=["REWORK", "IN PROGRESS", "REVIEW", "READY"]); a.add_argument("--reason", required=True); a.set_defaults(fn=reopen_cmd)
    a = sub.add_parser("agent"); a.add_argument("id"); a.add_argument("--role", required=True); a.add_argument("--agent-identity", required=True); a.add_argument("--session-id", required=True); a.add_argument("--assignment", default=""); a.add_argument("--result", default=""); a.set_defaults(fn=agent_cmd)
    a = sub.add_parser("goal-set"); a.add_argument("--file", default=None); a.add_argument("--text", default=""); a.set_defaults(fn=goal_set_cmd)
    a = sub.add_parser("goal-show"); a.set_defaults(fn=goal_show_cmd)
    a = sub.add_parser("checkpoint-save"); a.set_defaults(fn=checkpoint_save_cmd)
    a = sub.add_parser("checkpoint-show"); a.set_defaults(fn=checkpoint_show_cmd)
    args = p.parse_args(); args.fn(args)

if __name__ == "__main__": main()
