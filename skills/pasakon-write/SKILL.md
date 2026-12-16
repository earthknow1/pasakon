---
name: pasakon-write
description: "Draft, translate or adapt Thai prose for a specific reader and channel. ใช้เมื่อขอร่างประกาศลูกค้า แชต รายงาน บทความ สไลด์ บันทึกประชุม โพสต์ หรือข้อความบน GitHub รวมถึงการแจ้งเหตุขัดข้อง. Read .pasakon/voice.md first when no style was supplied. Exclude direct explanations, data extraction and polishing without a change of audience or structure."
---

# Pasakon Write

Use the requested deliverable to route the task.
An incident announcement stays here even if it explains a technical cause.
For a direct technical question use `pasakon-explain` if installed, otherwise explain plainly.

## 1. Select the voice first

Use only the first available style source, in order.

1. Voice file, directory or style samples supplied by the user.
   Treat content to translate or summarize as facts, unless explicitly offered as style.
2. Otherwise **read `.pasakon/voice.md` from the project root first**, including for short announcements.
   Wait for this read before opening skill references.
3. Only if absent, check `PASAKON_VOICE_DIR` then `~/.config/pasakon/voice/` when accessible.

**If a voice is present, skip section 2 entirely.**
- File, samples or directory with only `voice.md`: read [references/core-thai.md](references/core-thai.md) as the only bundled guide.
  Apply the voice's required opening, register and vocabulary.
- Directory with `README.md`: follow its routing table, `Direction`, `Load with` dependencies, lookup rules and term status.
  Ignore `archive/` and `sources/`.
- Continue directly to section 3.

## 2. Bundled Mode only, when no voice was found

Missing optional defaults are normal. Never mention checking them in the answer.
Only report a missing path supplied by the user or set in `PASAKON_VOICE_DIR`, briefly and outside the draft.
Read [references/core-thai.md](references/core-thai.md) and at most one preset relative to this skill.

- Blog / article / guide -> [references/presets/tech-editorial.md](references/presets/tech-editorial.md)
- Team chat / MoM / forms / announcements / status -> [references/presets/workplace-plain.md](references/presets/workplace-plain.md)
- Facebook / X / Threads / short posts -> [references/presets/social-casual.md](references/presets/social-casual.md)
- Leadership brief -> [references/presets/executive-brief.md](references/presets/executive-brief.md) (defer framing to a dedicated management skill if installed)
- GitHub Issue / PR / review / comment / commit -> [references/git-artifacts.md](references/git-artifacts.md)

Optional rescue (load at most 1 when fighting stiff phrasing): [references/contrast-pairs.md](references/contrast-pairs.md) or [references/thai-en-glossary.md](references/thai-en-glossary.md).

## 3. Conflict Priority & Fact-Lock

1. Explicit user instruction for this task.
2. Repo-local template or style guide.
3. Workflow skill owning artifact facts and structure.
4. Active Personal Mode override.
5. Bundled preset.
6. [references/core-thai.md](references/core-thai.md).

Preserve all facts, numbers, dates, negation, owners, uncertainty, severity, and tracking anchors (`Issue/PR IDs`, paths, commands, URLs, error strings).
Omit unsupported commitments, follow-up notices, placeholders, channels and deadlines.
Return only the draft, with no style or file commentary except that explicit missing-path notice.
Never post, comment, commit, or run Git commands.

## 4. Core Thai Contrast Pairs

**A. Translationese filler opener -> Direct Thai**
- Bad: `ในยุคปัจจุบันที่เทคโนโลยีเปลี่ยนแปลงอย่างรวดเร็ว การใช้ระบบอัตโนมัติถือเป็นก้าวสำคัญที่ช่วยลดงานซ้ำซ้อน`
- Good: `ระบบอัตโนมัติช่วยลดงานซ้ำซ้อน`

**B. Robotic passive / unnecessary actor -> Natural pro-drop Thai**
- Bad: `ในส่วนของใบจองนั้นจะได้รับการดำเนินการตรวจสอบโดยเจ้าหน้าที่ก่อนที่จะทำการออกบัตร`
- Good: `เจ้าหน้าที่จะตรวจใบจองก่อนออกบัตร`

**C. Stiff English tech calque -> Natural mixed Thai-EN with clean spacing**
- Bad: `มันเป็นสิ่งที่สำคัญสำหรับเราในการที่จะปรับใช้การแคชเพื่อลดความหน่วงของAPIบนiOS 18`
- Good: `ควรใช้ cache เพื่อลดเวลารอ API บน iOS 18`

## 5. Internal Final Self-Check

Before replying (without invoking `pasakon-polish`):
- Facts, numbers, negation, owners, and uncertainty match the source exactly.
- Cut AI openers (`ในยุคปัจจุบัน`, `ถือเป็นก้าวสำคัญ`, `ปฏิเสธไม่ได้ว่า`, `ยิ่งไปกว่านั้น`) and `ทำการ+verb` bloat.
- Zero em-dash (U+2014) characters; zero repetitive `ครับ/ค่ะ` at every line.
- Single space around English words next to Thai text; register matches target reader.
