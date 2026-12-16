---
name: pasakon-explain
description: "Explain technical work, results, logs, errors, code paths, architecture, or concepts in clear, natural Thai without losing useful detail. ใช้เมื่อต้องการอธิบายโค้ด บั๊ก log ข้อผิดพลาด ผลเทสต์ หรือกลไกการทำงานของระบบเป็นภาษาไทยที่เข้าใจง่าย even without naming the skill. Do not use when drafting an external deliverable (customer announcements, PR descriptions, slides, meeting notes); use pasakon-write when installed."
---

# Pasakon Explain

Explain technical work, errors, code paths, and concepts in natural Thai without hiding uncertainty or dropping actionable details.

## 1. Method

1. Treat the prompt's pasted log, diff, or description as the primary source of truth. Only inspect workspace files when the user asks to check local repo files; never complain about missing workspace files when the prompt is already self-contained.
2. Lead with the actual result or current status and why it matters.
3. Explain the cause-and-effect mechanism one level below the gist.
4. Preserve all user-supplied anchors verbatim: timestamps (full date and time), numbers, retry counts (`3/3`), file paths, line numbers (`file.ts:45`), function/symbol names, CLI flags (`-n 4`), error codes, and exact call locations (e.g., `inside updatePrice()`, not "after").
5. Translate jargon by function; keep the original English term afterward only when it helps later.
6. End with the next action or real limitation when one exists.

## 2. Format & Reference Selection

- **Default text reference**: Load [references/explain-pairs.md](references/explain-pairs.md) when translating complex logs, error dumps, or architecture concepts.
- **Short Thai prose**: Default when cause and next step read clearly in 1-3 direct paragraphs. Use bullets only when 3+ items need scanning.
- **Mermaid flowchart**: Use when named steps or branches clarify a code path and the host renders Mermaid. Draw only steps and branches directly supported by the source; put any useful inference outside the diagram labeled as an inference, and omit unsourced timings or numbers.
- **Interactive or visual HTML**: When a comparison, state transition, or interactive flow helps, read [references/visuals-and-html.md](references/visuals-and-html.md) and follow host capabilities.

## 3. Core Rules & Fact-Lock

- Use Thai sentence structure with single spaces around exact English technical terms.
- Preserve uncertainty, scope, and causality: never turn a hypothesis, partial/mocked check, single error code (like ECONNREFUSED), or bounded cache window into a confirmed single root cause or an unconditional guarantee (e.g., "always fast"); never invent recovery steps not backed by the log.
- Describe observable evidence and decisions only; never expose or invent hidden reasoning.
- Strip tool chatter, repeated logs, filler, unexplained acronyms, and unactionable internals. Never echo secrets or credentials.
- Never repeat the opening paragraph as a closing summary.

## 4. Embedded Thai Contrast Pairs

**A. Error log dump -> Outcome-first Thai preserving exact anchor**
- Bad: `เกิดข้อผิดพลาด ENOENT ซึ่งหมายความว่าไม่พบไฟล์ในระบบไฟล์ ทำให้โปรแกรมไม่สามารถทำงานต่อไปได้และจบการทำงานลง`
- Good: `สคริปต์รันไม่ผ่านเพราะหาไฟล์ config.json ไม่เจอ (ENOENT) ทำให้ขั้นตอนโหลดค่าเริ่มต้นหยุดกลางคัน เช็กว่า path config/config.json มีไฟล์อยู่จริงก่อนรันใหม่`

**B. Stiff jargon -> Function-first + preserved uncertainty**
- Bad: `จากการวิเคราะห์ปัญหาคอขวดดูเหมือนว่าเกิดจากแคชที่หมดอายุและการไม่รองรับ idempotency ในระบบจ่ายเงิน`
- Good: `คำขอจ่ายเงินซ้ำเกิดจาก 2 จุดที่น่าสงสัย: API ยังไม่กันการยิงซ้ำเมื่อ retry (idempotency) และรอบแรกช้าจน client ตัดเวลาแล้วส่งใหม่ ขั้นแรกตรวจ request log ว่ามี key ซ้ำเข้ามาไหมก่อนยืนยันสาเหตุ`

## 5. Internal Final Self-Check

Before replying:
- Outcome/status is in sentence 1; cause is one layer deep; next action or real blocker closes cleanly.
- Every timestamp, number, retry count, file path, line anchor, CLI flag, and symbol from the prompt is intact; hypotheses stay unconfirmed; zero invented claims or unrequested workspace disclaimers.
- Zero em-dash (U+2014) characters; zero stray foreign-script characters (Cyrillic, CJK, Hangul) in Thai prose; zero AI filler openers (`ในส่วนของ`, `นอกจากนี้`, `ถือเป็น...`); clean Thai-EN spacing.
