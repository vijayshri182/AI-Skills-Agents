import json, os, subprocess, sys, tempfile, unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "vet_controller.py"

class ControllerTests(unittest.TestCase):
    def run_cli(self, root, *args, ok=True):
        env = dict(os.environ, VET_STATE_DIR=str(Path(root) / ".opencode/vet"))
        p = subprocess.run([sys.executable, str(SCRIPT), *args], cwd=root, env=env, text=True, capture_output=True)
        if ok and p.returncode: self.fail(p.stderr + p.stdout)
        if not ok and p.returncode == 0: self.fail("expected command to fail")
        return p

    def setup_state(self, root):
        self.run_cli(root, "init")
        base = Path(root) / ".opencode/vet"
        (base / "ledgers/WBS.json").write_text(json.dumps({"schema_version":1,"items":[
            {"id":"A","status":"READY","dependencies":[],"owned_paths":["src/a.py"]},
            {"id":"B","status":"READY","dependencies":["A"],"owned_paths":["src/b.py"]},
            {"id":"C","status":"READY","dependencies":[],"owned_paths":["src/a.py"]},
            {"id":"D","status":"BLOCKED","dependencies":[],"owned_paths":["src/d.py"]}
        ]}), encoding="utf-8")
        return base

    def test_init_refuses_overwrite(self):
        with tempfile.TemporaryDirectory() as d:
            self.run_cli(d, "init")
            self.run_cli(d, "init", ok=False)

    def test_dependencies_and_path_conflicts(self):
        with tempfile.TemporaryDirectory() as d:
            base=self.setup_state(d)
            selected=json.loads(self.run_cli(d,"next").stdout)["selected"]
            self.assertEqual([x["id"] for x in selected],["A"])
            # After A is active, same-path C cannot be dispatched and B waits for A closure.
            self.run_cli(d,"mark","A","IN PROGRESS")
            selected=json.loads(self.run_cli(d,"next").stdout)["selected"]
            self.assertEqual(selected,[])
            # Cannot close without evidence and cannot skip lifecycle.
            self.run_cli(d,"mark","A","CLOSED",ok=False)

    def test_close_requires_all_acceptance_gates(self):
        with tempfile.TemporaryDirectory() as d:
            base=self.setup_state(d)
            self.run_cli(d,"mark","A","IN PROGRESS")
            self.run_cli(d,"mark","A","REVIEW")
            self.run_cli(d,"mark","A","CLOSED",ok=False)
            w=json.loads((base/"ledgers/WBS.json").read_text())
            gates=("ba_definition","pa_pre_review","developer_result","qa_result","pa_post_review","ba_acceptance","em_acceptance")
            w["items"][0]["closure_evidence"]={k:"evidence" for k in gates}
            (base/"ledgers/WBS.json").write_text(json.dumps(w))
            self.run_cli(d,"mark","A","CLOSED")


    def test_same_batch_owned_path_conflict(self):
        with tempfile.TemporaryDirectory() as d:
            base=self.setup_state(d)
            selected=json.loads(self.run_cli(d,"next","--max-parallel","5").stdout)["selected"]
            ids=[x["id"] for x in selected]
            self.assertIn("A",ids)
            self.assertNotIn("C",ids)

    def test_dependency_unlocks_after_evidenced_closure(self):
        with tempfile.TemporaryDirectory() as d:
            base=self.setup_state(d)
            w=json.loads((base/"ledgers/WBS.json").read_text())
            gates=("ba_definition","pa_pre_review","developer_result","qa_result","pa_post_review","ba_acceptance","em_acceptance")
            w["items"][0]["closure_evidence"]={k:"verified evidence reference" for k in gates}
            # B cannot close before dependency A closed, even with evidence
            w["items"][1]["status"]="REVIEW"
            w["items"][1]["closure_evidence"]={k:"verified evidence reference" for k in gates}
            (base/"ledgers/WBS.json").write_text(json.dumps(w))
            p=self.run_cli(d,"mark","B","CLOSED", ok=False)
            self.assertIn("dependencies not closed", p.stderr+p.stdout)
            self.run_cli(d,"mark","A","IN PROGRESS")
            self.run_cli(d,"mark","A","REVIEW")
            self.run_cli(d,"mark","A","CLOSED")
            # B was already in REVIEW with evidence; dependency is now closed so it can close.
            self.run_cli(d,"mark","B","CLOSED")
            state=json.loads(self.run_cli(d,"state").stdout)
            self.assertEqual({x["id"]:x["status"] for x in state["items"]}["B"], "CLOSED")

    def test_blocker_does_not_mutate_unrelated_ready(self):
        with tempfile.TemporaryDirectory() as d:
            self.setup_state(d)
            self.run_cli(d,"blocker","A","--description","external approval","--owner","EM","--unblock","approval received")
            state=json.loads(self.run_cli(d,"state").stdout)
            statuses={x["id"]:x["status"] for x in state["items"]}
            self.assertEqual(statuses["A"],"BLOCKED")
            self.assertEqual(statuses["C"],"READY")

    def test_invalid_transition_and_blocked_via_mark_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            base=self.setup_state(d)
            p=self.run_cli(d,"mark","A","CLOSED","--evidence","x", ok=False)
            self.assertIn("Invalid transition", p.stderr + p.stdout)
            p=self.run_cli(d,"mark","A","BLOCKED","--evidence","x", ok=False)
            self.assertIn("Use blocker command", p.stderr + p.stdout)
            self.run_cli(d,"blocker","A","--description","need auth","--owner","EM","--unblock","approved")
            self.assertTrue((base/"ledgers/BLOCKERS.jsonl").exists())
            blk=(base/"ledgers/BLOCKERS.jsonl").read_text().strip().splitlines()
            self.assertEqual(json.loads(blk[-1])["wbs_id"],"A")

    def test_malformed_wbs_schema_fails_safely(self):
        with tempfile.TemporaryDirectory() as d:
            base=self.setup_state(d)
            wbs=base/"ledgers/WBS.json"
            original=wbs.read_text()
            wbs.write_text('{"schema_version":1,"items":{"not":"a list"}}', encoding="utf-8")
            p=self.run_cli(d,"next", ok=False)
            out=p.stderr+p.stdout
            self.assertIn("ERROR:", out)
            self.assertNotIn("Traceback", out)
            self.assertEqual(wbs.read_text(), '{"schema_version":1,"items":{"not":"a list"}}')
            wbs.write_text(original, encoding="utf-8")
            bad={"schema_version":1,"items":[{"id":"A","status":"READY","dependencies":[],"owned_paths":[]},{"id":"A","status":"READY","dependencies":[],"owned_paths":[]}]}
            wbs.write_text(json.dumps(bad), encoding="utf-8")
            p=self.run_cli(d,"refresh", ok=False)
            self.assertIn("duplicate id", p.stderr+p.stdout)
            bad={"schema_version":1,"items":[{"id":"A","status":"READY","dependencies":["NOPE"],"owned_paths":[]}]} 
            wbs.write_text(json.dumps(bad), encoding="utf-8")
            p=self.run_cli(d,"next", ok=False)
            self.assertIn("unknown dependencies", p.stderr+p.stdout)
            bad={"schema_version":1,"items":[{"id":"A","status":"READY","dependencies":"A","owned_paths":[]}]} 
            wbs.write_text(json.dumps(bad), encoding="utf-8")
            p=self.run_cli(d,"next", ok=False)
            self.assertIn("dependencies must be a list", p.stderr+p.stdout)

    def test_review_rework_occupy_paths_and_slots(self):
        with tempfile.TemporaryDirectory() as d:
            base=self.setup_state(d)
            self.run_cli(d,"mark","A","IN PROGRESS")
            self.run_cli(d,"mark","A","REVIEW")
            selected=json.loads(self.run_cli(d,"next","--max-parallel","5").stdout)
            self.assertIn("A", selected["active"])
            self.assertNotIn("C", [x["id"] for x in selected["selected"]])
            w=json.loads((base/"ledgers/WBS.json").read_text())
            w["items"]=[{"id":"X1","status":"IN PROGRESS","dependencies":[],"owned_paths":["x1"]},{"id":"X2","status":"REVIEW","dependencies":[],"owned_paths":["x2"]},{"id":"X3","status":"READY","dependencies":[],"owned_paths":["x3"]}]
            (base/"ledgers/WBS.json").write_text(json.dumps(w))
            selected=json.loads(self.run_cli(d,"next","--max-parallel","2").stdout)
            self.assertEqual(selected["available_slots"], 0)
            self.assertEqual(selected["selected"], [])

    def test_blocker_transition_rules_and_reopen_blocked(self):
        with tempfile.TemporaryDirectory() as d:
            base=self.setup_state(d)
            w=json.loads((base/"ledgers/WBS.json").read_text())
            gates=("ba_definition","pa_pre_review","developer_result","qa_result","pa_post_review","ba_acceptance","em_acceptance")
            w["items"][0]["closure_evidence"]={k:"evidence" for k in gates}
            w["items"][0]["status"]="REVIEW"
            (base/"ledgers/WBS.json").write_text(json.dumps(w))
            self.run_cli(d,"mark","A","CLOSED")
            p=self.run_cli(d,"blocker","A","--description","x","--owner","EM","--unblock","y", ok=False)
            self.assertIn("Refusing to block CLOSED item", p.stderr+p.stdout)
            self.run_cli(d,"blocker","C","--description","ext","--owner","EM","--unblock","ok")
            self.run_cli(d,"mark","C","READY","--evidence","unblocked")
            state=json.loads(self.run_cli(d,"state").stdout)
            statuses={x["id"]:x["status"] for x in state["items"]}
            self.assertEqual(statuses["C"],"READY")

    def test_refresh_and_missing_state_errors(self):
        with tempfile.TemporaryDirectory() as d:
            p=self.run_cli(d,"refresh", ok=False)
            self.assertIn("State missing", p.stderr+p.stdout)
            base=self.setup_state(d)
            self.run_cli(d,"refresh")
            state=json.loads((base/"state/PROJECT_STATE.json").read_text())
            self.assertEqual(state["status"],"REFRESHED")
            self.assertIsNotNone(state["last_refresh"])
            # invalid status caught by refresh validation
            bad={"schema_version":1,"items":[{"id":"A","status":"NOPE","dependencies":[],"owned_paths":[]}]}
            (base/"ledgers/WBS.json").write_text(json.dumps(bad), encoding="utf-8")
            p=self.run_cli(d,"refresh", ok=False)
            self.assertIn("invalid status", p.stderr+p.stdout)
            (base/"ledgers/WBS.json").unlink()
            p=self.run_cli(d,"next", ok=False)
            self.assertIn("WBS missing", p.stderr+p.stdout)


    def _close_item(self, root, item_id="A"):
        base = Path(root) / ".opencode/vet"
        gates = ("ba_definition", "pa_pre_review", "developer_result", "qa_result", "pa_post_review", "ba_acceptance", "em_acceptance")
        w = json.loads((base / "ledgers/WBS.json").read_text())
        for it in w["items"]:
            if it["id"] == item_id:
                it["status"] = "REVIEW"
                it["closure_evidence"] = {k: "evidence" for k in gates}
                it["gate_status"] = {k: "PASS" for k in gates}
        (base / "ledgers/WBS.json").write_text(json.dumps(w))
        self.run_cli(root, "mark", item_id, "CLOSED")

    def test_review_fail_reopens_closed_item(self):
        with tempfile.TemporaryDirectory() as d:
            self.setup_state(d)
            self._close_item(d, "A")
            self.run_cli(d, "review", "A", "qa_result", "FAIL", "--evidence", "defect found", "--reviewer", "QA")
            state = json.loads(self.run_cli(d, "state").stdout)
            statuses = {x["id"]: x["status"] for x in state["items"]}
            self.assertEqual(statuses["A"], "REWORK")
            w = json.loads((Path(d) / ".opencode/vet/ledgers/WBS.json").read_text())
            item = [x for x in w["items"] if x["id"] == "A"][0]
            self.assertEqual(item["gate_status"]["qa_result"], "FAIL")
            self.assertEqual(item["review_history"][-1]["outcome"], "FAIL")

    def test_review_pass_then_closure_requires_all_pass(self):
        with tempfile.TemporaryDirectory() as d:
            self.setup_state(d)
            self.run_cli(d, "mark", "A", "IN PROGRESS")
            self.run_cli(d, "mark", "A", "REVIEW")
            self.run_cli(d, "review", "A", "qa_result", "FAIL", "--evidence", "fail", "--reviewer", "QA")
            w = json.loads((Path(d) / ".opencode/vet/ledgers/WBS.json").read_text())
            item = [x for x in w["items"] if x["id"] == "A"][0]
            item["status"] = "REVIEW"
            item["closure_evidence"] = {k: "evidence" for k in ("ba_definition","pa_pre_review","developer_result","qa_result","pa_post_review","ba_acceptance","em_acceptance")}
            (Path(d) / ".opencode/vet/ledgers/WBS.json").write_text(json.dumps(w))
            self.run_cli(d, "mark", "A", "CLOSED", ok=False)
            self.run_cli(d, "review", "A", "qa_result", "PASS", "--evidence", "fixed", "--reviewer", "QA")
            w = json.loads((Path(d) / ".opencode/vet/ledgers/WBS.json").read_text())
            item = [x for x in w["items"] if x["id"] == "A"][0]
            item["status"] = "REVIEW"
            (Path(d) / ".opencode/vet/ledgers/WBS.json").write_text(json.dumps(w))
            self.run_cli(d, "mark", "A", "CLOSED")

    def test_defect_add_reopens_and_blocks_closure(self):
        with tempfile.TemporaryDirectory() as d:
            self.setup_state(d)
            self._close_item(d, "A")
            self.run_cli(d, "defect-add", "A", "--description", "bug", "--owner", "Dev", "--gate", "qa_result")
            state = json.loads(self.run_cli(d, "state").stdout)
            statuses = {x["id"]: x["status"] for x in state["items"]}
            self.assertEqual(statuses["A"], "REWORK")
            w = json.loads((Path(d) / ".opencode/vet/ledgers/WBS.json").read_text())
            gates = ("ba_definition", "pa_pre_review", "developer_result", "qa_result", "pa_post_review", "ba_acceptance", "em_acceptance")
            item = [x for x in w["items"] if x["id"] == "A"][0]
            item["status"] = "REVIEW"
            item["closure_evidence"] = {k: "evidence" for k in gates}
            item["gate_status"] = {k: "PASS" for k in gates}
            (Path(d) / ".opencode/vet/ledgers/WBS.json").write_text(json.dumps(w))
            self.run_cli(d, "mark", "A", "CLOSED", ok=False)
            self.run_cli(d, "defect-close", "A", "DEF-1", "--evidence", "fixed")
            w = json.loads((Path(d) / ".opencode/vet/ledgers/WBS.json").read_text())
            item = [x for x in w["items"] if x["id"] == "A"][0]
            item["status"] = "REVIEW"
            (Path(d) / ".opencode/vet/ledgers/WBS.json").write_text(json.dumps(w))
            self.run_cli(d, "mark", "A", "CLOSED")

    def test_reopen_command(self):
        with tempfile.TemporaryDirectory() as d:
            self.setup_state(d)
            self._close_item(d, "A")
            self.run_cli(d, "reopen", "A", "--to", "IN PROGRESS", "--reason", "new evidence")
            state = json.loads(self.run_cli(d, "state").stdout)
            statuses = {x["id"]: x["status"] for x in state["items"]}
            self.assertEqual(statuses["A"], "IN PROGRESS")

    def test_agent_session_recorded(self):
        with tempfile.TemporaryDirectory() as d:
            self.setup_state(d)
            self.run_cli(d, "agent", "A", "--role", "QA", "--agent-identity", "qa-subagent", "--session-id", "ses_123", "--assignment", "validate", "--result", "PASS")
            w = json.loads((Path(d) / ".opencode/vet/ledgers/WBS.json").read_text())
            item = [x for x in w["items"] if x["id"] == "A"][0]
            self.assertEqual(len(item["agent_sessions"]), 1)
            self.assertEqual(item["agent_sessions"][0]["session_id"], "ses_123")
            exec_log = Path(d) / ".opencode/vet/ledgers/EXECUTION.jsonl"
            self.assertTrue(exec_log.exists())

    def test_goal_set_show(self):
        with tempfile.TemporaryDirectory() as d:
            self.setup_state(d)
            self.run_cli(d, "goal-set", "--text", "Ship a working product")
            out = self.run_cli(d, "goal-show").stdout
            self.assertIn("Ship a working product", out)

    def test_checkpoint_save_show(self):
        with tempfile.TemporaryDirectory() as d:
            self.setup_state(d)
            self.run_cli(d, "checkpoint-save")
            out = self.run_cli(d, "checkpoint-show").stdout
            self.assertIn("next_eligible", out)
            cp = Path(d) / ".opencode/vet/state/CHECKPOINT.json"
            self.assertTrue(cp.exists())

    def test_next_excludes_open_defects(self):
        with tempfile.TemporaryDirectory() as d:
            self.setup_state(d)
            self.run_cli(d, "defect-add", "A", "--description", "bug", "--owner", "Dev", "--gate", "qa_result")
            w = json.loads((Path(d) / ".opencode/vet/ledgers/WBS.json").read_text())
            item = [x for x in w["items"] if x["id"] == "A"][0]
            item["status"] = "READY"
            (Path(d) / ".opencode/vet/ledgers/WBS.json").write_text(json.dumps(w))
            selected = json.loads(self.run_cli(d, "next").stdout)["selected"]
            self.assertNotIn("A", [x["id"] for x in selected])

    def test_failed_gate_blocks_closure(self):
        with tempfile.TemporaryDirectory() as d:
            self.setup_state(d)
            self.run_cli(d, "mark", "A", "IN PROGRESS")
            self.run_cli(d, "mark", "A", "REVIEW")
            gates = ("ba_definition", "pa_pre_review", "developer_result", "qa_result", "pa_post_review", "ba_acceptance", "em_acceptance")
            w = json.loads((Path(d) / ".opencode/vet/ledgers/WBS.json").read_text())
            item = [x for x in w["items"] if x["id"] == "A"][0]
            item["closure_evidence"] = {k: "evidence" for k in gates}
            item["gate_status"] = {k: "PASS" for k in gates}
            item["gate_status"]["qa_result"] = "FAIL"
            (Path(d) / ".opencode/vet/ledgers/WBS.json").write_text(json.dumps(w))
            self.run_cli(d, "mark", "A", "CLOSED", ok=False)

    def test_n_a_gate_allowed_with_reason(self):
        with tempfile.TemporaryDirectory() as d:
            self.setup_state(d)
            self.run_cli(d, "mark", "A", "IN PROGRESS")
            self.run_cli(d, "mark", "A", "REVIEW")
            gates = ("ba_definition", "pa_pre_review", "developer_result", "qa_result", "pa_post_review", "ba_acceptance", "em_acceptance")
            w = json.loads((Path(d) / ".opencode/vet/ledgers/WBS.json").read_text())
            item = [x for x in w["items"] if x["id"] == "A"][0]
            item["applicable_gates"] = [g for g in gates if g != "pa_post_review"]
            item["closure_evidence"] = {k: "evidence" for k in gates if k != "pa_post_review"}
            item["closure_evidence"]["pa_post_review"] = "N/A: not applicable to docs-only change"
            item["gate_status"] = {k: "PASS" for k in gates if k != "pa_post_review"}
            item["gate_status"]["pa_post_review"] = "N/A"
            (Path(d) / ".opencode/vet/ledgers/WBS.json").write_text(json.dumps(w))
            self.run_cli(d, "mark", "A", "CLOSED")


    def _close_item(self, root, item_id="A"):
        base = Path(root) / ".opencode/vet"
        gates = ("ba_definition", "pa_pre_review", "developer_result", "qa_result", "pa_post_review", "ba_acceptance", "em_acceptance")
        w = json.loads((base / "ledgers/WBS.json").read_text())
        for it in w["items"]:
            if it["id"] == item_id:
                it["status"] = "REVIEW"
                it["closure_evidence"] = {k: "evidence" for k in gates}
                it["gate_status"] = {k: "PASS" for k in gates}
        (base / "ledgers/WBS.json").write_text(json.dumps(w))
        self.run_cli(root, "mark", item_id, "CLOSED")

    def test_review_fail_reopens_closed_item(self):
        with tempfile.TemporaryDirectory() as d:
            self.setup_state(d)
            self._close_item(d, "A")
            self.run_cli(d, "review", "A", "qa_result", "FAIL", "--evidence", "defect found", "--reviewer", "QA")
            state = json.loads(self.run_cli(d, "state").stdout)
            statuses = {x["id"]: x["status"] for x in state["items"]}
            self.assertEqual(statuses["A"], "REWORK")
            w = json.loads((Path(d) / ".opencode/vet/ledgers/WBS.json").read_text())
            item = [x for x in w["items"] if x["id"] == "A"][0]
            self.assertEqual(item["gate_status"]["qa_result"], "FAIL")
            self.assertEqual(item["review_history"][-1]["outcome"], "FAIL")

    def test_review_pass_then_closure_requires_all_pass(self):
        with tempfile.TemporaryDirectory() as d:
            self.setup_state(d)
            self.run_cli(d, "mark", "A", "IN PROGRESS")
            self.run_cli(d, "mark", "A", "REVIEW")
            self.run_cli(d, "review", "A", "qa_result", "FAIL", "--evidence", "fail", "--reviewer", "QA")
            w = json.loads((Path(d) / ".opencode/vet/ledgers/WBS.json").read_text())
            item = [x for x in w["items"] if x["id"] == "A"][0]
            item["status"] = "REVIEW"
            item["closure_evidence"] = {k: "evidence" for k in ("ba_definition","pa_pre_review","developer_result","qa_result","pa_post_review","ba_acceptance","em_acceptance")}
            (Path(d) / ".opencode/vet/ledgers/WBS.json").write_text(json.dumps(w))
            self.run_cli(d, "mark", "A", "CLOSED", ok=False)
            self.run_cli(d, "review", "A", "qa_result", "PASS", "--evidence", "fixed", "--reviewer", "QA")
            w = json.loads((Path(d) / ".opencode/vet/ledgers/WBS.json").read_text())
            item = [x for x in w["items"] if x["id"] == "A"][0]
            item["status"] = "REVIEW"
            (Path(d) / ".opencode/vet/ledgers/WBS.json").write_text(json.dumps(w))
            self.run_cli(d, "mark", "A", "CLOSED")

    def test_defect_add_reopens_and_blocks_closure(self):
        with tempfile.TemporaryDirectory() as d:
            self.setup_state(d)
            self._close_item(d, "A")
            self.run_cli(d, "defect-add", "A", "--description", "bug", "--owner", "Dev", "--gate", "qa_result")
            state = json.loads(self.run_cli(d, "state").stdout)
            statuses = {x["id"]: x["status"] for x in state["items"]}
            self.assertEqual(statuses["A"], "REWORK")
            w = json.loads((Path(d) / ".opencode/vet/ledgers/WBS.json").read_text())
            gates = ("ba_definition", "pa_pre_review", "developer_result", "qa_result", "pa_post_review", "ba_acceptance", "em_acceptance")
            item = [x for x in w["items"] if x["id"] == "A"][0]
            item["status"] = "REVIEW"
            item["closure_evidence"] = {k: "evidence" for k in gates}
            item["gate_status"] = {k: "PASS" for k in gates}
            (Path(d) / ".opencode/vet/ledgers/WBS.json").write_text(json.dumps(w))
            self.run_cli(d, "mark", "A", "CLOSED", ok=False)
            self.run_cli(d, "defect-close", "A", "DEF-1", "--evidence", "fixed")
            w = json.loads((Path(d) / ".opencode/vet/ledgers/WBS.json").read_text())
            item = [x for x in w["items"] if x["id"] == "A"][0]
            item["status"] = "REVIEW"
            (Path(d) / ".opencode/vet/ledgers/WBS.json").write_text(json.dumps(w))
            self.run_cli(d, "mark", "A", "CLOSED")

    def test_reopen_command(self):
        with tempfile.TemporaryDirectory() as d:
            self.setup_state(d)
            self._close_item(d, "A")
            self.run_cli(d, "reopen", "A", "--to", "IN PROGRESS", "--reason", "new evidence")
            state = json.loads(self.run_cli(d, "state").stdout)
            statuses = {x["id"]: x["status"] for x in state["items"]}
            self.assertEqual(statuses["A"], "IN PROGRESS")

    def test_agent_session_recorded(self):
        with tempfile.TemporaryDirectory() as d:
            self.setup_state(d)
            self.run_cli(d, "agent", "A", "--role", "QA", "--agent-identity", "qa-subagent", "--session-id", "ses_123", "--assignment", "validate", "--result", "PASS")
            w = json.loads((Path(d) / ".opencode/vet/ledgers/WBS.json").read_text())
            item = [x for x in w["items"] if x["id"] == "A"][0]
            self.assertEqual(len(item["agent_sessions"]), 1)
            self.assertEqual(item["agent_sessions"][0]["session_id"], "ses_123")
            exec_log = Path(d) / ".opencode/vet/ledgers/EXECUTION.jsonl"
            self.assertTrue(exec_log.exists())

    def test_goal_set_show(self):
        with tempfile.TemporaryDirectory() as d:
            self.setup_state(d)
            self.run_cli(d, "goal-set", "--text", "Ship a working product")
            out = self.run_cli(d, "goal-show").stdout
            self.assertIn("Ship a working product", out)

    def test_checkpoint_save_show(self):
        with tempfile.TemporaryDirectory() as d:
            self.setup_state(d)
            self.run_cli(d, "checkpoint-save")
            out = self.run_cli(d, "checkpoint-show").stdout
            self.assertIn("next_eligible", out)
            cp = Path(d) / ".opencode/vet/state/CHECKPOINT.json"
            self.assertTrue(cp.exists())

    def test_next_excludes_open_defects(self):
        with tempfile.TemporaryDirectory() as d:
            self.setup_state(d)
            self.run_cli(d, "defect-add", "A", "--description", "bug", "--owner", "Dev", "--gate", "qa_result")
            w = json.loads((Path(d) / ".opencode/vet/ledgers/WBS.json").read_text())
            item = [x for x in w["items"] if x["id"] == "A"][0]
            item["status"] = "READY"
            (Path(d) / ".opencode/vet/ledgers/WBS.json").write_text(json.dumps(w))
            selected = json.loads(self.run_cli(d, "next").stdout)["selected"]
            self.assertNotIn("A", [x["id"] for x in selected])

    def test_failed_gate_blocks_closure(self):
        with tempfile.TemporaryDirectory() as d:
            self.setup_state(d)
            self.run_cli(d, "mark", "A", "IN PROGRESS")
            self.run_cli(d, "mark", "A", "REVIEW")
            gates = ("ba_definition", "pa_pre_review", "developer_result", "qa_result", "pa_post_review", "ba_acceptance", "em_acceptance")
            w = json.loads((Path(d) / ".opencode/vet/ledgers/WBS.json").read_text())
            item = [x for x in w["items"] if x["id"] == "A"][0]
            item["closure_evidence"] = {k: "evidence" for k in gates}
            item["gate_status"] = {k: "PASS" for k in gates}
            item["gate_status"]["qa_result"] = "FAIL"
            (Path(d) / ".opencode/vet/ledgers/WBS.json").write_text(json.dumps(w))
            self.run_cli(d, "mark", "A", "CLOSED", ok=False)

    def test_n_a_gate_allowed_with_reason(self):
        with tempfile.TemporaryDirectory() as d:
            self.setup_state(d)
            self.run_cli(d, "mark", "A", "IN PROGRESS")
            self.run_cli(d, "mark", "A", "REVIEW")
            gates = ("ba_definition", "pa_pre_review", "developer_result", "qa_result", "pa_post_review", "ba_acceptance", "em_acceptance")
            w = json.loads((Path(d) / ".opencode/vet/ledgers/WBS.json").read_text())
            item = [x for x in w["items"] if x["id"] == "A"][0]
            item["applicable_gates"] = [g for g in gates if g != "pa_post_review"]
            item["closure_evidence"] = {k: "evidence" for k in gates if k != "pa_post_review"}
            item["closure_evidence"]["pa_post_review"] = "N/A: not applicable to docs-only change"
            item["gate_status"] = {k: "PASS" for k in gates if k != "pa_post_review"}
            item["gate_status"]["pa_post_review"] = "N/A"
            (Path(d) / ".opencode/vet/ledgers/WBS.json").write_text(json.dumps(w))
            self.run_cli(d, "mark", "A", "CLOSED")


    def test_tampered_closed_item_rejected_on_load(self):
        with tempfile.TemporaryDirectory() as d:
            self.setup_state(d)
            base = Path(d) / ".opencode/vet"
            w = {"schema_version": 1, "items": [{"id": "A", "status": "CLOSED", "dependencies": [], "owned_paths": ["src/a.py"], "closure_evidence": {}, "gate_status": {}}]}
            (base / "ledgers/WBS.json").write_text(json.dumps(w))
            p = self.run_cli(d, "state", ok=False)
            self.assertIn("ERROR:", p.stderr + p.stdout)

if __name__ == "__main__": unittest.main()
