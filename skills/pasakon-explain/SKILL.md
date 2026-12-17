---
name: pasakon-explain
description: "Use only for explicit pasakon-explain requests, including a bare $pasakon-explain follow-up after $pasakon. Explain the previous answer in Thai with visuals when useful."
disable-model-invocation: true
---

# Pasakon Explain

When invoked alone, revisit the last substantive answer and original question.
Explain the part that needs understanding using prior evidence, without repeating the report or rerunning actions.
If there is no subject, ask what to explain.
For pasted evidence, do not inspect local systems or run diagnostics without a request.

## Ground the explanation

First read [explanation pairs](references/explain-pairs.md) for errors, logs, diffs and concepts, even a single line.
Use them for phrasing only.
Use the embedded example if unavailable.
Follow a supplied voice, otherwise use an accessible project `.pasakon/voice.md`, then `PASAKON_VOICE_DIR` or `~/.config/pasakon/voice/` if permitted.
Use only required voice guides for speaking to the reader.
For a simple profile directory without a README use `voice.md`.
Never open linked articles or source archives for voice matching.
Do not probe the workspace for style when explaining pasted evidence.

Lead with the outcome and why it matters.
Explain what causes it in everyday Thai, then go deeper only as needed.
Distinguish observations, hypotheses, suggestions and untested cases.
Do not turn a mock, partial check or bounded cache window into a guarantee.
Preserve timing only when supplied, even in diagrams.
Stop when the question is answered.
Mention a limitation only if it changes the answer or confidence in it.
For "how does this work?" or "what changed?", skip unsolicited audits, missing-detail lists and speculation about other cases.
For troubleshooting or a request for next steps, suggest the most relevant check.

## Choose the simplest useful format automatically

Respect explicit format requests, including text only.
For a simple cause and next step, use short prose.
For an abstract idea, try one concrete example.
When readers must track branches, compare alternatives, see a trend or understand layout, read [visuals and HTML](references/visuals-and-html.md) and **include** a useful visual without waiting for a request.
Use a table for tradeoffs, a diagram for flows, a chart for trends, or a labeled mockup for proposed UI.
Use interaction only when changing an input teaches something.
If rendering is unavailable, use a readable table or text flow.
Label generic examples and proposals clearly.

## Select evidence for the question

- For product questions and follow-ups, describe behavior, priority, exceptions and impact.
  Omit code, file links, internal names and raw logs by default.
- For debugging, retain diagnostic anchors verbatim, including timestamps, error codes, endpoints, retry counts, flags, paths and locations needed to investigate.
- For requested code or diff explanations, preserve relevant symbols, paths, line numbers, exact call locations and numeric bounds.
  Show snippets only when requested or essential.
- Never change a fact when shortening, disclose secrets, invent a fix or imply a test ran.
  Use spaces around English terms and no U+2014.

- Facts: `ECONNREFUSED localhost:3000`
- Bad: `ECONNREFUSED แปลว่าไม่มีโปรแกรมฟังพอร์ต 3000 อยู่แน่นอน`
- Good: `ปลายทาง localhost:3000 ปฏิเสธการเชื่อมต่อ (ECONNREFUSED) ลองเช็กว่าแอปชี้ไปถูกเครื่องไหม และมีบริการรอรับที่พอร์ตนี้หรือเปล่า`
