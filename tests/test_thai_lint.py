import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

REPO_ROOT = Path(__file__).resolve().parent.parent
LINTER_PATH = REPO_ROOT / "skills" / "pasakon-polish" / "scripts" / "thai-lint.py"

SPEC = importlib.util.spec_from_file_location("thai_lint", LINTER_PATH)
assert SPEC is not None and SPEC.loader is not None
thai_lint = importlib.util.module_from_spec(SPEC)
sys.modules["thai_lint"] = thai_lint
SPEC.loader.exec_module(thai_lint)


class ThaiLintUnitTests(unittest.TestCase):
    def test_embedded_rewrites_keep_numbers_and_pass_objective_lint(self) -> None:
        sources = [
            *sorted((REPO_ROOT / "skills").glob("*/SKILL.md")),
            REPO_ROOT / "skills/pasakon-write/references/presets/workplace-plain.md",
            REPO_ROOT / "web-bundle/pasakon-web-instructions.md",
        ]
        pair = re.compile(r"- (?:Bad|Source): `([^`]+)`\s+- Good: `([^`]+)`")
        number = re.compile(r"\d+(?:[.:]\d+)*")
        for source in sources:
            text = source.read_text(encoding="utf-8")
            pairs = pair.findall(text)
            with self.subTest(source=str(source)):
                self.assertTrue(pairs)
                self.assertEqual(len(pairs), text.count("- Good:"))
            for original, rewrite in pairs:
                with self.subTest(source=str(source), rewrite=rewrite):
                    self.assertEqual(set(number.findall(original)), set(number.findall(rewrite)))
                    findings = thai_lint.lint_text(rewrite)
                    self.assertEqual([f for f in findings if f.severity == "objective"], [])

    def run_cli(self, text: str | None, *extra_args: str) -> subprocess.CompletedProcess[str]:
        cmd = [sys.executable, str(LINTER_PATH), *extra_args]
        return subprocess.run(
            cmd,
            input=text,
            text=True,
            capture_output=True,
            check=False,
        )

    def test_cli_rejects_empty_stdin_instead_of_reporting_a_clean_draft(self) -> None:
        for text in ("", "  \n\t"):
            with self.subTest(text=text):
                result = self.run_cli(text, "-", "--json")
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, "")
                self.assertIn("stdin", result.stderr)

    def test_all_objective_rules_and_line_numbers(self) -> None:
        sample = "\n".join(
            [
                "ในยุคปัจจุบันที่เปลี่ยนแปลงอย่างรวดเร็ว นี่คือสรุป",
                "ข้อความนี้มีเครื่องหมาย\u2014ยาวอยู่",
                "รบกวนส่งข้อมูลให้ด้วยนะค่ะ",
                "ลองใช้Dockerและนี้Dockerบนเครื่อง",
                "- 🔥 **เร็วขึ้น**: ลดเวลาโหลดลง",
                "- 🚀 **ปลอดภัย**: ปิดช่องโหว่สำคัญ",
            ]
        )
        findings = thai_lint.lint_text(sample)
        objective = [f for f in findings if f.severity == "objective"]
        rule_lines = {(f.rule_id, f.line) for f in objective}

        self.assertIn(("OBJ_BANNED_CLICHE", 1), rule_lines)
        self.assertIn(("OBJ_EM_DASH", 2), rule_lines)
        self.assertIn(("OBJ_NA_KA_TYPO", 3), rule_lines)
        self.assertIn(("OBJ_THAI_ASCII_SPACE", 4), rule_lines)
        self.assertIn(("OBJ_EMOJI_BOLD_LISTICLE", 5), rule_lines)

        proc = self.run_cli(sample, "-", "--json")
        self.assertEqual(proc.returncode, 1)
        payload = json.loads(proc.stdout)
        self.assertGreaterEqual(payload["summary"]["objective"], 5)

    def test_single_emoji_bullet_does_not_trigger_listicle_error(self) -> None:
        sample = "- 🔥 **หมายเหตุ**: ทดสอบเพียงบรรทัดเดียว\nข้อความถัดมาปกติ\n"
        findings = thai_lint.lint_text(sample)
        self.assertFalse(any(f.rule_id == "OBJ_EMOJI_BOLD_LISTICLE" for f in findings))

    def test_thai_ascii_spacing_boundaries_and_combining_marks(self) -> None:
        bad_cases = [
            "นี้Docker",
            "Dockerทำงาน",
            "ในAPIนี้",
            "แก้ไฟล์config.py",
        ]
        for text in bad_cases:
            with self.subTest(text=text):
                findings = thai_lint.lint_text(text)
                self.assertTrue(
                    any(f.rule_id == "OBJ_THAI_ASCII_SPACE" for f in findings),
                    f"Expected OBJ_THAI_ASCII_SPACE for {text!r}, got {findings}",
                )

        good_cases = [
            "นี้ Docker",
            "Docker ทำงาน",
            "ใน API นี้",
            "แก้ไฟล์ config.py",
            "สวัสดี a หรือ b",
            "รุ่น v2 ใช้งานได้",
        ]
        for text in good_cases:
            with self.subTest(text=text):
                findings = thai_lint.lint_text(text)
                self.assertFalse(
                    any(f.rule_id == "OBJ_THAI_ASCII_SPACE" for f in findings),
                    f"Unexpected OBJ_THAI_ASCII_SPACE for {text!r}: {findings}",
                )

    def test_all_advisory_rules_and_exit_code_zero(self) -> None:
        sample = "\n".join(
            [
                "นอกจากนี้ ระบบยังมีรายงานใหม่",
                "ยิ่งไปกว่านั้น มันเป็นสิ่งที่ช่วยลดงานซ้ำ",
                "เครื่องมือนี้ไม่เพียงแต่เร็ว แต่ยังประหยัดงบด้วย",
                "กรุณาทำการตรวจสอบข้อมูลก่อนส่ง",
                "ไฟล์ถูกลบและรายงานได้รับการอัปเดตแล้ว",
                "งานนี้พังเพราะฐานข้อมูล ซึ่งทำให้ API ล่ม โดยคาดว่าจะกู้คืนได้",
                "บรรทัดหนึ่งครับ",
                "บรรทัดสองค่ะ",
                "บรรทัดสามครับ!",
            ]
        )
        findings = thai_lint.lint_text(sample)
        objective = [f for f in findings if f.severity == "objective"]
        advisory_ids = {f.rule_id for f in findings if f.severity == "advisory"}

        self.assertEqual(objective, [])
        self.assertEqual(
            advisory_ids,
            {
                "ADV_CONNECTIVE_SPAM",
                "ADV_HEDGING_FILLER",
                "ADV_NOT_ONLY_BUT_ALSO",
                "ADV_LIGHT_VERB_THAMKAN",
                "ADV_PASSIVE_CALQUE",
                "ADV_DOY_SUENG_CHAIN",
                "ADV_POLITE_PARTICLE_SPAM",
            },
        )

        proc = self.run_cli(sample, "-", "--json")
        self.assertEqual(proc.returncode, 0)
        payload = json.loads(proc.stdout)
        self.assertEqual(payload["summary"]["objective"], 0)
        self.assertGreaterEqual(payload["summary"]["advisory"], 7)

    def test_passive_rule_ignores_non_passive_thuk_words(self) -> None:
        sample = "ข้อมูลทั้งหมดถูกต้อง ถูกใจ และถูกวิธีเรียบร้อยแล้ว\n"
        findings = thai_lint.lint_text(sample)
        self.assertEqual(findings, [])

    def test_astra_counterexamples_produce_zero_objective_errors(self) -> None:
        counterexamples = [
            "คำขอถูกปฏิเสธ",
            "ได้รับการอนุมัติแล้ว",
            "ตรวจสอบโดยทีมบัญชี",
            "รองรับ iOS 18 และ macOS 15",
            "ยังไม่ยืนยันว่าเกิดจาก DNS",
            "คำขอถูกปฏิเสธและตรวจสอบโดยทีมบัญชีแล้ว รองรับ iOS 18 และ macOS 15 แต่ยังไม่ยืนยันว่าเกิดจาก DNS",
        ]
        for text in counterexamples:
            with self.subTest(text=text):
                proc = self.run_cli(text, "-", "--json")
                self.assertEqual(proc.returncode, 0)
                payload = json.loads(proc.stdout)
                self.assertEqual(payload["summary"]["objective"], 0)

    def test_protected_spans_and_multiline_line_offsets(self) -> None:
        sample = "\n".join(
            [
                "```python",
                "# ในยุคปัจจุบันที่เปลี่ยนแปลง—ใช้Dockerนะค่ะ",
                "x = 'ไม่เพียงแต่...แต่ยัง...'",
                "```",
                "ข้อความปกติหลังบล็อกโค้ด",
                "ดูโค้ด `ใช้Docker—นะค่ะ` ได้ที่ https://example.com/ใช้Docker?q=1 และ [คู่มือ](refs/ใช้Docker—นะค่ะ.md)",
                'ต้นฉบับเขียนว่า "ในยุคปัจจุบันที่เปลี่ยนแปลง—ใช้Dockerนะค่ะ" จึงคงไว้',
                "<span>"
                + "<img alt=ใช้Docker—นะค่ะ src=x>"
                + "</span> ข้างในแท็กข้ามได้ แต่ตรงนี้คือนะค่ะ",
                "ส่งอีเมลหา dev-team@example.com หรือรัน --dry-run_v2 บนไฟล์ src/app.py ใช้เวลา 100ms",
            ]
        )
        findings = thai_lint.lint_text(sample)
        objective = [f for f in findings if f.severity == "objective"]
        self.assertEqual(len(objective), 1)
        self.assertEqual(objective[0].rule_id, "OBJ_NA_KA_TYPO")
        self.assertEqual(objective[0].line, 8)

    def test_file_input_and_error_exit_codes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "draft.md"
            target.write_text("ข้อความปกติ ทดสอบ API บน iOS 18\n", encoding="utf-8")
            proc = self.run_cli(None, str(target), "--register", "editorial")
            self.assertEqual(proc.returncode, 0)
            self.assertIn("Summary: 0 objective, 0 advisory", proc.stdout)

        missing = self.run_cli(None, "/nonexistent/path/for/thai-lint.md")
        self.assertEqual(missing.returncode, 2)

    def test_foreign_script_leak_detected_in_thai_prose(self) -> None:
        sample = "\n".join(
            [
                "ผลตรวจชี้ว่าเกิดปัญหา когдаรันแบบขนาน",
                "คำขอจะได้値をเดิมกลับไปทันที",
                "ระบบหยุดทำงาน потому식ว่าคิวเต็ม",
                "จึง改了เป็นส่งผ่าน stdin แทน",
            ]
        )
        findings = thai_lint.lint_text(sample)
        leaks = [f for f in findings if f.rule_id == "OBJ_FOREIGN_SCRIPT_LEAK"]
        self.assertEqual([f.line for f in leaks], [1, 2, 3, 4])
        self.assertTrue(all(f.severity == "objective" for f in leaks))

        proc = self.run_cli(sample, "-", "--json")
        self.assertEqual(proc.returncode, 1)
        payload = json.loads(proc.stdout)
        self.assertEqual(payload["summary"]["objective"], 4)

    def test_foreign_script_inside_protected_spans_or_non_thai_text_ignored(self) -> None:
        thai_with_protected = "\n".join(
            [
                "```text",
                "когда 値 改了",
                "```",
                'ต้นฉบับระบุคำว่า "改了" และโค้ด `値` ไว้ชัดเจน',
            ]
        )
        findings = thai_lint.lint_text(thai_with_protected)
        self.assertFalse(any(f.rule_id == "OBJ_FOREIGN_SCRIPT_LEAK" for f in findings))

        pure_non_thai = "日本語テスト"
        self.assertEqual(thai_lint.lint_text(pure_non_thai), [])


if __name__ == "__main__":
    unittest.main()
