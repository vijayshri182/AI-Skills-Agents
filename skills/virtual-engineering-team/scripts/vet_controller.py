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
LOCK = BASE / "state" / ".controller.lock"
TERMINAL = {"CLOSED"}
VALID = {"NOT STARTED", "READY", "IN PROGRESS", "REVIEW", "REWORK", "CLOSED", "BLOCKED"}
ACTIVE_STATUSES = {"IN PROGRESS", "REVIEW", "REWORK"}
CLOSURE_GATES = ("ba_definition", "pa_pre_review", "developer_result", "qa_result", "pa_post_review", "ba_acceptance", "em_acceptance")
ALLOWED_TRANSITIONS = {
    "NOT STARTED": {"READY", "BLOCKED"},
    "READY": {"IN PROGRESS", "BLOCKED", "NOT STARTED"},
    "IN PROGRESS": {"REVIEW", "REWORK", "BLOCKED", "READY"},
    "REVIEW": {"REWORK", "CLOSED", "BLOCKED", "IN PROGRESS"},
    "REWORK": {"IN PROGRESS", "REVIEW", "BLOCKED"},
    "BLOCKED": {"READY", "NOT STARTED"},
    "CLOSED": set(),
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
    known = set(ids)
    for item in items:
        missing = [d for d in item.get("dependencies", []) if d not in known]
        if missing:
            _err(f"{path} item {item['id']} has unknown dependencies: {', '.join(missing)}")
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
        "head": None, "last_refresh": None, "max_parallel": 5, "active": [], "status": "INITIALIZED"})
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
    s = dict(s)
    s["active"] = active
    s["wbs_items"] = len(w.get("items", []))
    s.setdefault("project_root", str(ROOT.resolve()))
    print(json.dumps({"state": s, "counts": counts, "items": w.get("items", [])}, indent=2))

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
        if len(selected) >= slots:
            reasons.append("concurrency")
        if reasons:
            not_selected.append({"id": x.get("id"), "reason": ", ".join(dict.fromkeys(reasons))})
            continue
        selected.append(x)
        occupied.update(paths)
    print(json.dumps({"available_slots": slots, "max_parallel": max_parallel, "active": [x.get("id") for x in active_items], "selected": selected,
        "not_selected": not_selected}, indent=2))

def _validate_closure(item, wbs):
    required = item.get("closure_evidence") or {}
    if not isinstance(required, dict):
        _err(f"Item {item.get('id')} closure_evidence must be an object.")
    missing = [g for g in CLOSURE_GATES if not (isinstance(required.get(g), str) and required.get(g).strip())]
    if missing: raise SystemExit("Refusing CLOSED: missing closure evidence: " + ", ".join(missing))
    items = {x["id"]: x for x in wbs.get("items", [])}
    unmet = [d for d in item.get("dependencies", []) if items.get(d, {}).get("status") != "CLOSED"]
    if unmet: raise SystemExit("Refusing CLOSED: dependencies not closed: " + ", ".join(unmet))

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
            # allow metadata refresh but keep audit trail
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

def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("init"); a.set_defaults(fn=init)
    a = sub.add_parser("refresh"); a.set_defaults(fn=refresh)
    a = sub.add_parser("state"); a.set_defaults(fn=state_cmd)
    a = sub.add_parser("next"); a.add_argument("--max-parallel", type=int, default=5); a.set_defaults(fn=next_cmd)
    a = sub.add_parser("mark"); a.add_argument("id"); a.add_argument("status", choices=sorted(VALID)); a.add_argument("--evidence", default=""); a.set_defaults(fn=mark)
    a = sub.add_parser("blocker"); a.add_argument("id"); a.add_argument("--description", required=True); a.add_argument("--owner", required=True); a.add_argument("--unblock", required=True); a.set_defaults(fn=blocker)
    args = p.parse_args(); args.fn(args)

if __name__ == "__main__": main()
