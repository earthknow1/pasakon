---
name: pasakon-explain
description: "อธิบาย error, log, บั๊ก โค้ด ผลทดสอบ หรือแนวคิดทางเทคนิคเป็นภาษาไทย รวมถึงคำถามว่าเกิดจากอะไรและควรเช็กตรงไหนต่อ ใช้แม้มีแค่รหัสข้อผิดพลาดบรรทัดเดียว. Use for Thai technical explanations, troubleshooting questions (ECONNREFUSED, timeouts), diagrams and comparisons. Load before answering any Thai error or log question. Use this skill alone for pasted evidence. No local inspection unless requested. Exclude requests to change code or draft an announcement, PR or slides."
---

# Pasakon Explain

Use one explanation skill per request.
Once selected, read only this skill's guides unless the user explicitly requests another source.
For pasted evidence, suggest checks without inspecting local files or running diagnostics.
Use plain sentences for log levels and bullet labels, never an em dash (U+2014).

## 1. Start from the evidence

1. **Required first read for errors, logs, diffs and concepts**: open [references/explain-pairs.md](references/explain-pairs.md) relative to this skill, even for a single line.
   Open the file even if its name is already listed.
   Use examples for phrasing only.
   If file access is unavailable, use the embedded pairs.
2. Lead with the actual result or current status and why it matters.
3. Explain only the mechanism established by the evidence.
   For ECONNREFUSED, the refusal is observed.
   A missing listener is a hypothesis, even on localhost.
   An active rejection can produce the same error.
4. Keep anchors verbatim: timestamps (full date and time), numbers, retry counts (`3/3`), file paths, line numbers (`file.ts:45`), function/symbol names, CLI flags (`-n 4`), error codes, and exact call locations (e.g., `inside updatePrice()`, not "after").
5. Translate jargon by function; keep the original English term afterward only when it helps later.
6. End with the next action or real limitation when one exists.

## 2. Format & Reference Selection

- **Comparisons and diagrams**: read [references/visuals-and-html.md](references/visuals-and-html.md) before choosing a format.
  If system details are missing, label the example as generic and avoid claims about the actual implementation.
- **Short Thai prose**: Default when cause and next step read clearly in 1-3 direct paragraphs. Use bullets only when 3+ items need scanning.
- **Mermaid flowchart**: Use when named steps or branches clarify a code path and the host renders Mermaid. Draw only steps and branches directly supported by the source; put any useful inference outside the diagram labeled as an inference, and omit unsourced timings or numbers.

## 3. Core Rules & Fact-Lock

- Use Thai sentence structure with single spaces around exact English technical terms.
- Preserve uncertainty, scope, and causality: never turn a hypothesis, partial/mocked check, single error code (like ECONNREFUSED), or bounded cache window into a confirmed single root cause or an unconditional guarantee (e.g., "always fast"); never invent recovery steps not backed by the log.
- Describe observable evidence only.
- Strip tool chatter, repeated logs, filler, unexplained acronyms, and unactionable internals. Never echo secrets or credentials.
- Never repeat the opening paragraph as a closing summary.

## 4. Embedded Thai Contrast Pairs

**A. Single error with several possible causes**
- Bad: `ECONNREFUSED แปลว่าไม่มีโปรแกรมฟังพอร์ต 3000 อยู่แน่นอน`
- Good: `แอปต่อ localhost:3000 ไม่ได้เพราะปลายทางปฏิเสธการเชื่อมต่อ (ECONNREFUSED) ลองเช็กว่ามีบริการรอรับที่พอร์ต 3000 และแอปชี้ไปถูกเครื่องหรือยัง`

**B. Stiff jargon -> Function-first + preserved uncertainty**
- Bad: `จากการวิเคราะห์มี 2 ประเด็นที่อาจทำให้เกิดการจ่ายเงินซ้ำ ได้แก่ การ retry หลัง timeout และการไม่ตรวจ idempotency key`
- Good: `มี 2 จุดที่อาจทำให้คำขอจ่ายเงินซ้ำกัน ลองเช็กว่า client ส่งใหม่เพราะรอรอบแรกนานเกินไปหรือเปล่า และ API ตรวจคำขอซ้ำด้วย idempotency key หรือยัง`

## 5. Internal Final Self-Check

Before replying:
- Outcome/status is in sentence 1; cause is one layer deep; next action or real blocker closes cleanly.
- Every timestamp, number, retry count, file path, line anchor, CLI flag, and symbol from the prompt is intact; hypotheses stay unconfirmed; zero invented claims or unrequested workspace disclaimers.
- Zero em-dash (U+2014) characters; no stray foreign script in Thai; no filler openers; clean Thai-English spacing.
