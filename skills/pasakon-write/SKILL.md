---
name: pasakon-write
description: "Draft, translate, restructure, or adapt substantive Thai prose for a target deliverable and audience (articles, blogs, meeting notes, MoM, announcements, forms, chats, slides, social posts, GitHub Issues, PRs, reviews, commits). ใช้สำหรับร่าง แปล เรียบเรียง หรือเขียนงานภาษาไทยตามช่องทางและผู้รับ รวมถึงประกาศหรือเอกสารเทคนิค. Route by deliverable first; do not use for direct technical explanation (use pasakon-explain) or pure AI-tell cleanup without audience or structure change (use pasakon-polish)."
---

# Pasakon Write

Draft, localize, or adapt Thai prose for a specific deliverable and reader.

## 1. Route by Deliverable First

- Stay in `pasakon-write` whenever the output is an external or workplace deliverable (announcement, incident notice, blog, MoM, chat, slides, social post, Issue, PR, review, commit), even when the topic is technical (e.g., DNS outage notice).
- Only if the user asks to understand technical work, logs, errors, or concepts directly, delegate to `pasakon-explain` if installed; otherwise explain plainly using [references/core-thai.md](references/core-thai.md). Never trigger recursive handoffs.

## 2. Select Style Mode

Check Personal Mode precedence first:

1. File path, directory path, or sample text supplied in the prompt.
2. Project `.pasakon/voice.md`.
3. `PASAKON_VOICE_DIR` env var or `~/.config/pasakon/voice/`.

- **Personal Mode**:
  - Single voice file: load it alongside [references/core-thai.md](references/core-thai.md).
  - Directory with `README.md`: follow that library's routing table, `Direction` labels (map "user sends/authors" vs "user reads" to whatever labels it uses), `Load with` dependencies, and exact-term lookup rules (e.g., check `word-choice.md` only when unsure and honor `confirmed`/`partial`/`candidate` status). Never load `archive/` or `sources/`.
  - Missing configured override path: state the fallback briefly and continue in Bundled Mode.
- **Bundled Mode** (default):
  - Default reference: [references/core-thai.md](references/core-thai.md).
  - Load **at most 1 preset**:
    - Blog / article / guide -> [references/presets/tech-editorial.md](references/presets/tech-editorial.md)
    - Team chat / MoM / forms / announcements / status -> [references/presets/workplace-plain.md](references/presets/workplace-plain.md)
    - Facebook / X / Threads / short posts -> [references/presets/social-casual.md](references/presets/social-casual.md)
    - Leadership brief -> [references/presets/executive-brief.md](references/presets/executive-brief.md) (defer framing to a dedicated management skill if installed)
    - GitHub Issue / PR / review / comment / commit -> [references/git-artifacts.md](references/git-artifacts.md)
  - Optional rescue (load at most 1 when fighting stiff phrasing): [references/contrast-pairs.md](references/contrast-pairs.md) or [references/thai-en-glossary.md](references/thai-en-glossary.md).

## 3. Conflict Priority & Fact-Lock

1. Explicit user instruction for this task.
2. Repo-local template or style guide.
3. Workflow skill owning artifact facts and structure.
4. Active Personal Mode override.
5. Bundled preset.
6. [references/core-thai.md](references/core-thai.md).

Preserve all facts, numbers, dates, negation, owners, uncertainty, severity, and tracking anchors (`Issue/PR IDs`, paths, commands, URLs, error strings). Never invent claims, owners, root causes, links, or test results. Return the draft only unless asked to explain. Never post, comment, commit, or run Git commands.

## 4. Core Thai Contrast Pairs

**A. Translationese filler opener -> Direct Thai**
- Bad: `ในยุคปัจจุบันที่เทคโนโลยีเปลี่ยนแปลงอย่างรวดเร็ว การใช้ระบบอัตโนมัติถือเป็นก้าวสำคัญในการยกระดับประสิทธิภาพการทำงาน`
- Good: `ระบบอัตโนมัติช่วยลดงานซ้ำซ้อนและทำให้ทีมส่งงานได้เร็วขึ้น`

**B. Robotic passive / unnecessary actor -> Natural pro-drop Thai**
- Bad: `ในส่วนของใบจองนั้นจะได้รับการดำเนินการตรวจสอบโดยเจ้าหน้าที่ก่อนที่จะทำการออกบัตร`
- Good: `เจ้าหน้าที่จะตรวจใบจองก่อนออกบัตร`

**C. Stiff English tech calque -> Natural mixed Thai-EN with clean spacing**
- Bad: `มันเป็นสิ่งที่สำคัญสำหรับเราในการที่จะปรับใช้การแคชเพื่อลดความหน่วงของAPIบนiOS 18`
- Good: `ควรเปิดใช้ cache เพื่อลด latency ของ API บน iOS 18`

## 5. Internal Final Self-Check

Before replying (without invoking `pasakon-polish`):
- Facts, numbers, negation, owners, and uncertainty match the source exactly.
- Cut AI openers (`ในยุคปัจจุบัน`, `ถือเป็นก้าวสำคัญ`, `ปฏิเสธไม่ได้ว่า`, `ยิ่งไปกว่านั้น`) and `ทำการ+verb` bloat.
- Zero em-dash (U+2014) characters; zero repetitive `ครับ/ค่ะ` at every line.
- Single space around English words next to Thai text; register matches target reader.
