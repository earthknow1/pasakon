# Core Thai Writing Mechanics

Compact baseline rules for writing natural Thai across models and registers.

## 1. Pro-Drop & Natural Actor Rules

Thai naturally omits understood subjects (pro-drop). Do not insert filler actors like `ระบบจะทำการ...`, `ผู้ดูแลระบบจะ...`, or repeated `คุณสามารถ...` when the action sequence is already clear.

- **Omit unnecessary actors** in instructions, forms, and announcements:
  - Weak: `ผู้ใช้งานสามารถทำการเลือกวันที่ต้องการเข้าชมก่อนดำเนินการจองได้`
  - Natural: `เลือกวันที่ต้องการเข้าชมก่อนจอง`
- **Keep explicit actors** whenever accountability, ownership, error source, or legal meaning depends on them:
  - Keep: `ตรวจสอบโดยทีมบัญชีแล้ว`, `ทีม Infra กำลังตรวจสาเหตุฝั่ง DNS`
- Avoid `จะมีการ...` / `จะได้รับการ...` padding when direct verbs read cleanly.

## 2. Thai-EN Boundary Spacing

- Insert **one space** between Thai text and adjacent English words, acronyms, or Latin identifiers:
  - Example: `ทดสอบ API บนเซิร์ฟเวอร์`, `บันทึกค่าลง database`
- Keep product and version tokens intact with a space between name and version, and spaces around the whole token:
  - Example: `รองรับ iOS 18 และ macOS 15`
- Do not insert extra spaces inside inline code spans (`` `git status` ``), URLs, or file paths, though normal spacing outside the backticks helps readability.

## 3. Code-Switching Discipline

- Keep **Thai as the sentence grammar frame**; plug in exact English technical terms where Thai translations sound forced or ambiguous.
- Never double-translate into weird hybrids (`ทำการ deploy`, `การ build แอปพลิเคชันขึ้นมาใหม่`). Use `deploy ระบบ`, `build แอปใหม่`.
- Preserve exact identifiers, flags, error codes, and UI button labels verbatim.

## 4. Register Consistency

Pick one register per deliverable and hold it from start to finish:
- **Workplace plain / status**: clear, polite without stiffness. Use `ครับ/ค่ะ` only at the opening or closing of a chat message, never at the end of every bullet or sentence.
- **Tech editorial**: direct, informative, active voice. No PR hype, no exclamation spam.
- **Social casual**: conversational rhythm, shorter sentences, clear point of view.
- **Executive brief**: outcome and impact first, plain risks, zero implementation chatter.

## 5. Punctuation & Anti-Translationese Checklist

- **Never use em-dash (U+2014)** in Thai prose. Use commas, periods, or parentheses instead.
- Use `ได้ไหม` (formal/standard natural) or match the requested register consistently; avoid mixing formal royal/official phrasing with slang in the same paragraph.
- Limit `ซึ่ง` and `โดย` to at most one per sentence unless `โดย` names an accountable owner (`อนุมัติโดย...`). Break long multi-clause translations into two short Thai sentences.
- Cut throat-clearing openers: `ในยุคปัจจุบัน`, `ปฏิเสธไม่ได้ว่า`, `ถือเป็นก้าวสำคัญ`, `กล่าวโดยสรุปได้ว่า`.

## 6. Fact & Uncertainty Lock

- Never drop negative words (`ไม่`, `ยังไม่ได้`, `ไม่พบ`), numbers, dates, scope limits, or uncertainty qualifiers (`คาดว่า`, `ยังไม่ยืนยัน`, `เบื้องต้น`).
- Keep valid Thai passives when they express real adverse state or approval status: `คำขอถูกปฏิเสธ`, `ได้รับการอนุมัติแล้ว`.
- Never invent owners, root causes, metrics, links, or verification claims absent from the source.
