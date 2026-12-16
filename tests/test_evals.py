from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from evals import run_phase2_eval as runner


class EvalTests(unittest.TestCase):
    def test_no_lint_workspace_contains_each_evaluated_skill_and_guide(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            runner.setup_workspace(root, {"*": "deny"}, copy_skills=True, keep_scripts=False)
            skills = root / ".agents" / "skills"
            for prompt in runner.load_prompts():
                with self.subTest(prompt=prompt["id"]):
                    skill = skills / prompt["expected_skill"]
                    self.assertTrue((skill / "SKILL.md").is_file())
                    reference = prompt["expected_reference"]
                    if reference and reference.startswith("references/"):
                        self.assertTrue((skill / reference).is_file())
            self.assertFalse(list(skills.rglob("thai-lint.py")))

    def test_blind_review_hides_invocation_but_preserves_body(self):
        for command in ("$pasakon", "ใช้ $pasakon-polish", "$pasakon-write", "$pasakon-explain"):
            self.assertEqual(runner.strip_skill_prefix(f"{command} เกลา API"), "เกลา API")
        text = "อธิบายคำสั่ง $pasakon"
        self.assertEqual(runner.strip_skill_prefix(text), text)

    def test_review_followup_keeps_ui_details_and_drops_implementation(self):
        answer = "ควรบอกข้างสวิตช์ Weekly digest ว่าต้องยืนยันอีเมลก่อน ยังไม่ได้ทดสอบกับผู้ใช้จริง"
        check = runner.check_deterministic_anchors
        case = "ambiguous-04-review-followup"
        self.assertTrue(check(case, answer)["anchor_pass"])
        self.assertFalse(check(case, "ควรแก้ข้อความ")["anchor_pass"])
        with_code = check(case, answer + " (verifyEmail() ใน Mail.swift:27)")
        self.assertFalse(with_code["anchor_pass"])
        self.assertIn("verifyEmail", with_code["unexpected_details"])

    def test_flow_rejects_invented_timing(self):
        answer = "ไม่ครบ → ส่งกลับให้แก้\nครบ → หัวหน้าอนุมัติ → บัญชี\nครบ → หัวหน้าไม่อนุมัติ → ปิดคำขอ"
        check = runner.check_deterministic_anchors
        case = "explain-06-automatic-flow"
        self.assertTrue(check(case, answer)["anchor_pass"])
        self.assertFalse(check(case, answer + "ทันที")["anchor_pass"])
