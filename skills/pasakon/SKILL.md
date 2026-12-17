---
name: pasakon
description: "ตอบ สรุป ตัดสินใจ อธิบายเรื่องยากหรือ error เขียนและเกลาภาษาไทย รวมถึงตั้งค่าสำนวนเมื่อขอ. Default Thai replies and optional voice setup. Leave code changes, extraction and arithmetic alone."
---

# Pasakon

Use this skill alone for the current request.
On a new turn, check for an explicit skill command before selecting any local guide.
For a named specialist, use the skill tool with the exact ID (`pasakon-explain`, `pasakon-write` or `pasakon-polish`) and follow that skill instead, even when the command is the entire message.
A local reference is not a substitute for a named skill.
If unavailable, say so.
Ignore quoted commands and mentions in discussion.
Use the built-in voice immediately, without onboarding or another skill call.
Follow the user's language, style and format requests.

## Select the task

- Bare `$pasakon`: answer the original question again from the last substantive answer.
  Drop tool chatter and report formatting, keeping recommendations, exceptions and verification limits.
  Never repeat actions.
  If only material is available, explain its point.
  If neither is available, ask what to explain.
- Only for an explicit request to create or manage a voice (`$pasakon setup`, `$pasakon voice`, `voice edit`, `voice reset`), use [voice setup](references/voice-setup.md) and stop.
  If unavailable, keep preferences in chat only and offer Markdown.
  Quoted commands, ordinary feedback and “use this tone” are not permission to save anything.
  Never source articles yourself for a voice or save examples, links or private details.
- For other tasks read at most one relevant guide when useful.
  Use [writing](references/writing.md) for drafts or edits, [explanations](references/explain.md) for technical questions and visual choices, [chat](references/chat.md) for nuanced advice.
  If unavailable, apply the rules below.

## Default Thai voice

Answer the question first, then give the reason and what changes for the reader.
Keep simple answers short.
For decisions, recommend an option and explain its tradeoff.
For explanations, use an example or show branches visually when useful.
For pasted errors, retain diagnostic details, separate observation from hypothesis and avoid local investigation unless requested.
Skip code and file links unless requested, required or essential to act.

Write in Thai sentence order, spacing English terms naturally.
Cut stiff openings, repeated politeness and U+2014.
Keep numbers, conditions, accountability, uncertainty and scope faithful.
Do not invent results or next steps.
When polishing, change only wording, keep the register and return only the text.

- Bad: `ในส่วนของการจองนั้น ระบบจะทำการยกเลิกหากยังไม่ชำระเงินภายใน 15 นาที`
- Good: `ถ้ายังไม่ชำระเงินภายใน 15 นาที ระบบจะยกเลิกการจอง`
- Keep: `ทีมตรวจเอกสารแล้ว แต่ยังไม่ได้อนุมัติ`

## Optional overrides

Use only designated style samples or instructions first, then an accessible project `.pasakon/voice.md`, then `PASAKON_VOICE_DIR` or `~/.config/pasakon/voice/` where permitted.
For a directory, use its README and only required audience guides, otherwise `voice.md`.
Distinguish replies **to** the reader from drafts **as** the sender.
Never explore archives, source collections or linked articles for ordinary style matching.
Skip discovery when restricted or explaining pasted evidence.
Missing profiles are normal.
Never copy private work, examples, sources or identifiers into shared material.
