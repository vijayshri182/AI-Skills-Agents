#!/usr/bin/env python3
"""Deterministic, file-backed VET work queue. It never launches agents or edits project code."""
from __future__ import annotations
import argparse, json, os, sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path.cwd()
BASE = Path(os.environ.get("VET_STATE_DIR", ".opencode/vet"))
STATE = BASE / "state" / "PROJECT_STATE.json"
WBS = BASE / "ledgers" / "WBS.json"
DECISIONS = BASE / "ledgers" / "DECISIONS.jsonl"
EXECUTION = BASE / "ledgers" / "EXECUTION.jsonl"
BLOCKERS = BASE / "ledgers" / "BLOCKERS.jsonl"
TERMINAL = {"CLOSED"}
VALID = {"NOT STARTED", "READY", "IN PROGRESS", "REVIEW", "REWORK", "CLOSED", "BLOCKED"}

def now():
    return datetime.now(timezone.utc).isoformat()

def read_json(path, default):
    if not path.exists(): return default
    try: return json.loads(path.read_text(encoding="utf-8"))
    except Exception as e: raise SystemExit(f"ERROR: cannot parse {path}: {e}")

def write_json(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    tmp.replace(path)

def append(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f: f.write(json.dumps(obj, ensure_ascii=False) + "\n")

def load():
    if not WBS.exists(): raise SystemExit("WBS missing. Run init, then populate requirements; no work is inferred.")
    return read_json(WBS, {"items": []})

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
    state = read_json(STATE, None)
    if state is None: raise SystemExit("State missing; run init.")
    wbs = load()
    for item in wbs.get("items", []):
        if item.get("status") not in VALID: raise SystemExit(f"Invalid status for {item.get('id')}: {item.get('status')}")
        if not item.get("id"): raise SystemExit("Every WBS item requires an id.")
    state["last_refresh"] = now()
    state["wbs_items"] = len(wbs.get("items", []))
    write_json(STATE, state)
    print(f"Refreshed {state['wbs_items']} WBS items at {state['last_refresh']}.")

def state_cmd(args):
    s = read_json(STATE, None)
    if s is None: raise SystemExit("State missing; run init.")
    w = load()
    counts = {}
    for i in w.get("items", []): counts[i.get("status", "UNKNOWN")] = counts.get(i.get("status", "UNKNOWN"), 0) + 1
    print(json.dumps({"state": s, "counts": counts, "items": w.get("items", [])}, indent=2))

def next_cmd(args):
    s, w = read_json(STATE, None), load()
    if s is None: raise SystemExit("State missing; run init.")
    active = [x for x in w["items"] if x.get("status") == "IN PROGRESS"]
    limit = min(max(args.max_parallel, 1), 5)
    slots = max(0, limit - len(active))
    occupied = {p for x in active for p in x.get("owned_paths", [])}
    closed = {x["id"] for x in w["items"] if x.get("status") == "CLOSED"}
    eligible = []
    for x in w["items"]:
        if x.get("status") != "READY": continue
        if not set(x.get("dependencies", [])).issubset(closed): continue
        paths = set(x.get("owned_paths", []))
        if paths & occupied: continue
        eligible.append(x)
    chosen = []
    # Reserve paths within this selection as well as against already-active work.
    for item in eligible:
        if len(chosen) >= slots: break
        paths = set(item.get("owned_paths", []))
        if paths & occupied: continue
        chosen.append(item)
        occupied.update(paths)
    print(json.dumps({"available_slots": slots, "selected": chosen,
        "not_selected": [{"id": x.get("id"), "reason": "dependency, path conflict, status, or concurrency"} for x in w["items"] if x not in chosen and x.get("status") == "READY"]}, indent=2))

def mark(args):
    w = load()
    item = next((x for x in w["items"] if x.get("id") == args.id), None)
    if item is None: raise SystemExit(f"Unknown WBS id: {args.id}")
    if args.status not in VALID: raise SystemExit(f"Invalid status: {args.status}")
    if args.status == "CLOSED":
        required = item.get("closure_evidence", {})
        gates = ("ba_definition", "pa_pre_review", "developer_result", "qa_result", "pa_post_review", "ba_acceptance", "em_acceptance")
        missing = [g for g in gates if not required.get(g)]
        if missing: raise SystemExit("Refusing CLOSED: missing closure evidence: " + ", ".join(missing))
    old = item.get("status")
    item["status"], item["updated_at"] = args.status, now()
    if args.evidence: item.setdefault("evidence", []).append({"at": now(), "note": args.evidence})
    write_json(WBS, w)
    append(DECISIONS, {"at": now(), "type": "STATUS", "wbs_id": args.id, "from": old, "to": args.status, "reason": args.evidence})
    print(f"{args.id}: {old} -> {args.status}")

def blocker(args):
    w = load()
    item = next((x for x in w["items"] if x.get("id") == args.id), None)
    if item is None: raise SystemExit(f"Unknown WBS id: {args.id}")
    item["status"] = "BLOCKED"
    item["blocker"] = {"description": args.description, "owner": args.owner, "unblock": args.unblock, "at": now()}
    write_json(WBS, w)
    append(BLOCKERS, {"at": now(), "wbs_id": args.id, **item["blocker"]})
    append(DECISIONS, {"at": now(), "type": "BLOCKED", "wbs_id": args.id, "reason": args.description})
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
