---
name: pasakon-polish
description: "Explicit editorial pass to audit and polish an existing Thai draft, removing AI-tells, translationese, bureaucratic stiffness, and robotic rhythm while preserving facts and register. ใช้เมื่อผู้ใช้สั่งให้ช่วยเกลา ปรับสำนวน หรือแก้ข้อความภาษาไทยเดิมให้อ่านเป็นธรรมชาติขึ้นโดยคงข้อมูลเดิม. Invoke only when asked to polish, humanize, or clean up existing Thai text; do not use to draft new content or adapt for another audience (use pasakon-write) or explain technical work (use pasakon-explain)."
---

# Pasakon Polish

## 1. Audit once, rewrite at most once, check once

### Step 1: Lock facts and register

Keep numbers, dates, negatives (`ไม่`, `ยังไม่ได้`), owners, uncertainty (`คาดว่า`, `ยังไม่ยืนยัน`), identifiers and tone intact.

### Step 2: Choose the available audit path before editing

- **No shell, forbidden execution or denied command**: use the file reader now to open both [references/ai-tells-th.md](references/ai-tells-th.md) and [references/rhythm-rubric.md](references/rhythm-rubric.md) relative to this skill, even on short drafts.
  Do not call unavailable tools or retry a denial.
  If files are inaccessible, the checks below still apply.
- **Shell available and allowed**: send the complete original as literal stdin, even for short drafts.
  Use the skill directory and a quoted heredoc with a delimiter absent from the draft.
  Replace the body with the actual text.

```sh
python3 "<skill_base_dir>/scripts/thai-lint.py" - --json <<'END_DRAFT'
<draft>
END_DRAFT
```

Exit 1 with JSON reports objective findings.
If execution fails without a report, use the manual path.

### Step 3: Apply Contextual Judgment
- Fix all `objective` findings unless inside verbatim quoted source material.
- Treat `advisory` findings as hints only: **keep exact status, accountability, and uncertainty wording intact** (never shorten `ได้รับการอนุมัติแล้ว` to `ได้รับอนุมัติ`, never rewrite `ตรวจสอบโดยทีมบัญชี` into `หลังทีมบัญชีตรวจสอบ`, and never split `ยังไม่ยืนยันว่าเกิดจาก DNS`). **If the draft has 0 objective findings and only valid contextual phrasing, return the draft verbatim.**
- Preserve fenced code, inline code, URLs, file paths, and version tokens (`iOS 18`, `macOS 15`) untouched.

### Step 4: Targeted Rewrite & Final Verification
Rewrite only flagged or stiff passages.
On the shell path, repeat the same command once with the full rewrite as stdin before replying.
For manual review, check the entire draft, including mid-sentence clichés like `ถือเป็นก้าวสำคัญ`.
Remove filler, fix Thai-English spacing, `นะค่ะ`, U+2014 and stray foreign script outside protected text.
Compare the result with Step 1.

## 2. Embedded Thai Contrast Pairs

**A. AI-slop paragraph -> Clean Thai preserving every fact**
- Bad: `ในยุคปัจจุบันที่เปลี่ยนแปลงอย่างรวดเร็ว การอัปเดตครั้งนี้ถือเป็นก้าวสำคัญ นอกจากนี้อุปกรณ์ที่รองรับiOS 18ยังทำงานเร็วขึ้นอีกด้วย ยิ่งไปกว่านั้นคาดว่าจะเปิดใช้งานได้ในสัปดาห์หน้า`
- Good: `การอัปเดตรอบนี้อุปกรณ์ที่รองรับ iOS 18 ทำงานเร็วขึ้น ส่วนกำหนดเปิดใช้งานคาดว่าจะเป็นสัปดาห์หน้า`

**B. Valid Thai passive, approval status, & accountability -> Keep verbatim**
- Keep verbatim: `คำขอถูกปฏิเสธและได้รับการอนุมัติแล้วในรอบแก้ไขถัดไปหลังตรวจสอบโดยทีมบัญชี รองรับ iOS 18 และ macOS 15 แต่เหตุการณ์ระบบช้าช่วง 09:00 น. ยังไม่ยืนยันว่าเกิดจาก DNS`
- Rule: Do NOT trim `ได้รับการอนุมัติแล้ว` to `ได้รับอนุมัติ`, rewrite `ตรวจสอบโดยทีมบัญชี`, guess who rejected the request, or break `ยังไม่ยืนยันว่าเกิดจาก DNS`.

## 3. Output Format

Return the exact text submitted to the final check, without another edit or reformatting.
Omit process notes, including tool failures and manual checks.
Add a brief audit note only when the user explicitly requests one.
