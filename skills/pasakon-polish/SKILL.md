---
name: pasakon-polish
description: "Explicit editorial pass to audit and polish an existing Thai draft, removing AI-tells, translationese, bureaucratic stiffness, and robotic rhythm while preserving facts and register. ใช้เมื่อผู้ใช้สั่งให้ช่วยเกลา ปรับสำนวน หรือแก้ข้อความภาษาไทยเดิมให้อ่านเป็นธรรมชาติขึ้นโดยคงข้อมูลเดิม. Invoke only when asked to polish, humanize, or clean up existing Thai text; do not use to draft new content or adapt for another audience (use pasakon-write) or explain technical work (use pasakon-explain)."
---

# Pasakon Polish

Audit and clean up an existing Thai draft without distorting facts, register, or accountability.

## 1. Strict Bounded Workflow

Follow this exact cap (never loop indefinitely):
1. **Input Lock** -> 2. **Audit (Pass 1)** -> 3. **At Most 1 Targeted Rewrite** -> 4. **1 Final Check + Fact Diff** -> Stop.

### Step 1: Lock Input Facts & Register
Record exact numbers, dates, negative words (`ไม่`, `ยังไม่ได้`), owners/actors, uncertainty qualifiers (`คาดว่า`, `ยังไม่ยืนยัน`), identifiers, and original register before changing a single word.

### Step 2: Run Pass 1 Audit
- **Mandatory when shell/bash execution is available**: pipe the input draft into `python3 <skill_base_dir>/scripts/thai-lint.py - --json` (using this skill's base directory path) before editing. Do not skip the script on short drafts.
- Only when shell execution is unavailable, perform a manual audit using [references/ai-tells-th.md](references/ai-tells-th.md) and [references/rhythm-rubric.md](references/rhythm-rubric.md).

### Step 3: Apply Contextual Judgment
- Fix all `objective` findings unless inside verbatim quoted source material.
- Treat `advisory` findings as hints only: **keep exact status, accountability, and uncertainty wording intact** (never shorten `ได้รับการอนุมัติแล้ว` to `ได้รับอนุมัติ`, never rewrite `ตรวจสอบโดยทีมบัญชี` into `หลังทีมบัญชีตรวจสอบ`, and never split `ยังไม่ยืนยันว่าเกิดจาก DNS`). **If the draft has 0 objective findings and only valid contextual phrasing, return the draft verbatim.**
- Preserve fenced code, inline code, URLs, file paths, and version tokens (`iOS 18`, `macOS 15`) untouched.

### Step 4: Targeted Rewrite & Final Verification
Rewrite only flagged or stiff passages (maximum 1 rewrite pass). When shell execution is available, run `thai-lint.py - --json` once more on the rewrite (otherwise perform 1 manual check), then compare every claim against Step 1's fact lock before replying.

## 2. Embedded Thai Contrast Pairs

**A. AI-slop paragraph -> Clean Thai preserving every fact**
- Bad: `ในยุคปัจจุบันที่เปลี่ยนแปลงอย่างรวดเร็ว การอัปเดตครั้งนี้ถือเป็นก้าวสำคัญ นอกจากนี้อุปกรณ์ที่รองรับiOS 18ยังทำงานเร็วขึ้นอีกด้วย ยิ่งไปกว่านั้นคาดว่าจะเปิดใช้งานได้ในสัปดาห์หน้า`
- Good: `การอัปเดตรอบนี้อุปกรณ์ที่รองรับ iOS 18 ทำงานเร็วขึ้น ส่วนกำหนดเปิดใช้งานคาดว่าจะเป็นสัปดาห์หน้า`

**B. Valid Thai passive, approval status, & accountability -> Keep verbatim**
- Keep verbatim: `คำขอถูกปฏิเสธและได้รับการอนุมัติแล้วในรอบแก้ไขถัดไปหลังตรวจสอบโดยทีมบัญชี รองรับ iOS 18 และ macOS 15 แต่เหตุการณ์ระบบช้าช่วง 09:00 น. ยังไม่ยืนยันว่าเกิดจาก DNS`
- Rule: Do NOT trim `ได้รับการอนุมัติแล้ว` to `ได้รับอนุมัติ`, rewrite `ตรวจสอบโดยทีมบัญชี`, guess who rejected the request, or break `ยังไม่ยืนยันว่าเกิดจาก DNS`.

## 3. Output Format

Return ONLY the polished Thai text directly with no preamble, headings, or trailing explanation. Add a brief 2-3 bullet audit note ONLY when the user explicitly asks for an audit log or list of changes.
