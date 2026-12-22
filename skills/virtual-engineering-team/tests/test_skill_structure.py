import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

class SkillStructureTests(unittest.TestCase):
    def test_required_files_exist(self):
        required = [
            "SKILL.md",
            "scripts/vet_controller.py",
            "references/controller.md",
            "references/delivery-report-template.md",
            "references/qa-defect-resolution-loop.md",
            "references/wbs-closure-checklist.md",
            "references/role-agent-templates.md",
            "references/role-execution-ledger-template.md",
            "references/project-goal-template.md",
            "references/checkpoint-template.md",
            "references/opencode-startup-checklist.md",
        ]
        for rel in required:
            self.assertTrue((ROOT / rel).is_file(), f"missing {rel}")

    def test_skill_md_has_mandatory_sections(self):
        text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        for section in [
            "Mandatory OpenCode startup and skill loading",
            "Universal recursive review protocol",
            "Goal-driven orchestration",
            "Durable checkpoints and resumption",
            "Role-agent integrity",
        ]:
            self.assertIn(section, text, f"SKILL.md missing section: {section}")

    def test_controller_help_lists_new_commands(self):
        import subprocess, sys
        p = subprocess.run([sys.executable, str(ROOT / "scripts" / "vet_controller.py"), "--help"], capture_output=True, text=True)
        self.assertEqual(p.returncode, 0)
        for cmd in ["review", "defect-add", "defect-close", "reopen", "agent", "goal-set", "goal-show", "checkpoint-save", "checkpoint-show"]:
            self.assertIn(cmd, p.stdout, f"controller help missing command: {cmd}")

if __name__ == "__main__":
    unittest.main()
