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
            self.run_cli(d,"mark","A","CLOSED",ok=False)

    def test_close_requires_all_acceptance_gates(self):
        with tempfile.TemporaryDirectory() as d:
            base=self.setup_state(d)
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
            (base/"ledgers/WBS.json").write_text(json.dumps(w))
            self.run_cli(d,"mark","A","CLOSED")
            selected=json.loads(self.run_cli(d,"next").stdout)["selected"]
            self.assertIn("B",[x["id"] for x in selected])

    def test_blocker_does_not_mutate_unrelated_ready(self):
        with tempfile.TemporaryDirectory() as d:
            self.setup_state(d)
            self.run_cli(d,"blocker","A","--description","external approval","--owner","EM","--unblock","approval received")
            state=json.loads(self.run_cli(d,"state").stdout)
            statuses={x["id"]:x["status"] for x in state["items"]}
            self.assertEqual(statuses["A"],"BLOCKED")
            self.assertEqual(statuses["C"],"READY")

if __name__ == "__main__": unittest.main()
