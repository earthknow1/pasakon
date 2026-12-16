# Thai AI-Tells Catalog & Replacements

Reference table for manual audits and deciding how to handle `thai-lint.py` findings without damaging meaning.

| Category | Pattern | Natural Alternative / Action | When to Keep As-Is |
|---|---|---|---|
| **Opening clichés** | `ในยุคปัจจุบันที่เปลี่ยนแปลง...`, `ถือเป็นก้าวสำคัญ`, `ปฏิเสธไม่ได้ว่า`, `กล่าวโดยสรุปได้ว่า` | Cut the opener completely; start with the concrete fact or claim | Never in normal drafts; keep only inside verbatim quotes |
| **Connective spam** | `นอกจากนี้`, `ยิ่งไปกว่านั้น`, `อีกทั้ง`, `ในส่วนของ` (used >= 2 times) | Drop the transition or merge clauses; use `ส่วน...`, `และ`, `อีกอย่าง` sparingly | Keep `นอกจากนี้` once in a long multi-part document when shifting topics |
| **English calques** | `ไม่เพียงแต่...แต่ยัง...`, `มันเป็นสิ่งที่...`, `ในการที่จะ...` | State both facts directly (`ช่วยทั้ง A และ B`), cut `มันเป็นสิ่งที่` | Keep `ไม่เพียงแต่...` only if contrast emphasis is genuinely rhetorical and natural |
| **Light-verb `ทำการ`** | `ทำการตรวจสอบ`, `ทำการส่ง`, `ทำการอัปเดต`, `ทำการแก้ไข` | Replace with direct verb (`ตรวจสอบ`, `ส่ง`, `อัปเดต`, `แก้`) | Keep only in strict legal/ceremonial wording where the source requires it |
| **Passive `ถูก` / `ได้รับการ`** | `อีเมลถูกส่งโดยระบบ`, `ได้รับการปรับปรุงให้ดีขึ้น` | Switch to active or natural subject (`ระบบส่งอีเมล`, `ปรับให้เร็วขึ้น`) | **Keep** for real adverse state (`คำขอถูกปฏิเสธ`), approval status (`ได้รับการอนุมัติแล้ว`), or unknown actor |
| **`ซึ่ง` / `โดย` chains** | 2+ `ซึ่ง`/`โดย`/`อันเนื่องมาจาก` in one sentence | Split into 2 short sentences | **Keep `โดย`** when naming an accountable owner (`ตรวจสอบโดยทีมบัญชี`) |
| **Punctuation & casing** | em-dash (U+2014), `นะค่ะ`, Thai glued to ASCII (`ใช้Docker`) | Replace em-dash with comma/period/parentheses; fix `นะคะ`; add 1 space around English | Keep exact strings inside code, URLs, paths, and verbatim quotes |
| **Robot formatting** | Repeated `- 🔥 **Title**: ...` bullets, `ครับ/ค่ะ` on every line | Use plain bullets/headings; keep polite particle only at start or end | Keep `ครับ/ค่ะ` if writing dialogue transcript where speaker repeats it |
| **Foreign-script leaks** | Stray Cyrillic, CJK, Kana, or Hangul inside Thai prose (e.g., `когда`, `値を`, `改了`) | Replace with the intended Thai word | Keep only inside verbatim quoted text or inline code |
