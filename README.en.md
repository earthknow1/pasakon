# Pasakon (ภาษาคน)

[ภาษาไทย](README.md) · [Examples](#examples) · [Installation](#installation) · [Optional skills](#optional-skills) · [Optional voice](#optional-voice)

If an AI answer is hard to follow, **reply with `$pasakon` in the same chat**.
It answers the original question again in plain Thai, preserving reasons, numbers and limitations without repeating the work.

Start with `$pasakon` alone for everyday questions, explanations, writing and editing.

## Examples

Excerpts from DeepSeek V4.1 Flash

**Question**

> เปิดเว็บแล้วเห็น 304 ในแท็บ Network แทน 200 แบบนี้เว็บพังไหม แล้วเบราว์เซอร์เอาเนื้อหามาจากไหน

The original answer said up front that the site was fine, then explained the steps below.

> 1. เบราว์เซอร์เคยโหลดไฟล์นั้นมาก่อนแล้ว เก็บไว้ใน cache พร้อมข้อมูลอย่าง `ETag` หรือ `Last-Modified`
> 2. ครั้งต่อไปที่เปิดหน้าเว็บ เบราว์เซอร์ส่ง **conditional request** ไปถามเซิร์ฟเวอร์ เช่น `If-None-Match` หรือ `If-Modified-Since`

**Reply with `$pasakon`**

> ไม่พังครับ 304 แปลว่าไฟล์ที่เบราว์เซอร์เก็บไว้ในเครื่องยังใช้ได้ เซิร์ฟเวอร์เลยไม่ส่งเนื้อหาใหม่มาให้ เนื้อหาที่เห็นจึงมาจาก cache ในเครื่อง

For a closer look at how the browser knows it can reuse an image, try `$pasakon-explain`.

## Installation

```sh
npx skills add earthknow1/pasakon --skill pasakon
```

In Claude Code, use `/pasakon` instead of `$pasakon`.

For manual installation, copy the entire [pasakon](skills/pasakon) directory into your host's skills folder.
For ChatGPT Projects or Claude Projects, paste [web instructions](web-bundle/pasakon-web-instructions.md) into Project Instructions and type commands as chat messages.

<details>
<summary>Skill folder locations by host (Codex, Claude Code, OpenCode, Antigravity)</summary>

- **Codex or OpenCode**: copy into `~/.agents/skills/pasakon/` or a project-local `.agents/skills/pasakon/`.
- **Claude Code**: copy into `~/.claude/skills/pasakon/` or `.claude/skills/pasakon/`, and invoke with `/` instead of `$` (such as `/pasakon setup`).
- **Antigravity**: prefer a real project-local copy under `.agents/skills/pasakon/` when external links are restricted.

If installing optional skills manually, copy folders such as `pasakon-explain` from `skills/` alongside `pasakon`.

</details>

## How does it work? Try `$pasakon-explain`

`$pasakon` answers the original question more clearly.
The [optional `$pasakon-explain` skill](#optional-skills) walks through the mechanism.
Both can use visuals when useful.

In this example, the browser checks whether it can reuse a saved image.
A `304` response tells it to use the cached copy.

![Adapted from the explanation. The browser saves the image after a 200 response and reuses it after a 304.](docs/http-cache.svg)

See [304 Not Modified (MDN)](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status/304)

## Write for different audiences from one source · `$pasakon-write`

A fictional science museum needs three versions of one announcement.

Source note `วันเสาร์ย้ายกิจกรรมทำจรวดกระดาษจากลานกลางแจ้งไปห้อง 2 เพราะคาดว่าฝนจะตก เริ่ม 14:00 น. ตามเดิม ช่วยติดป้ายที่ลานก่อน 13:30 น.`

| Request | Draft |
|---|---|
| `$pasakon-write เขียนประกาศให้ผู้เข้าชม` | วันเสาร์นี้มาทำจรวดกระดาษกันที่ห้อง 2 เวลา 14:00 น. ตามเดิม คาดว่าฝนจะตก เลยย้ายจากลานกลางแจ้งมาในอาคาร |
| `$pasakon-write เขียนแชทถึงอาสาสมัคร` | วันเสาร์ช่วยติดป้ายที่ลานกลางแจ้งก่อน 13:30 น. ให้หน่อยครับ แจ้งว่ากิจกรรมทำจรวดกระดาษย้ายไปห้อง 2 เพราะคาดว่าฝนจะตก เริ่ม 14:00 น. เหมือนเดิม |
| `$pasakon-write เขียนป้ายบอกทางที่ลาน` | กิจกรรมทำจรวดกระดาษวันเสาร์ ย้ายไปห้อง 2 เริ่ม 14:00 น. |

## Polish instructions by making the sequence clear · `$pasakon-polish`

**Before**

> การสแกน QR Code ที่อยู่บนฐานของแบบจำลองดาวเคราะห์เพื่อรับฟังคำบรรยายสามารถดำเนินการได้ภายหลังจากที่ได้มีการเชื่อมต่อหูฟังกับโทรศัพท์เรียบร้อยแล้ว

**After (`$pasakon-polish แยกข้อความนี้เป็นขั้นตอน`)**

> 1. ต่อหูฟังกับโทรศัพท์ก่อน
> 2. ใช้โทรศัพท์สแกน QR Code ที่ฐานของแบบจำลองดาวเคราะห์เพื่อฟังคำบรรยาย

The original sentence puts the first step last.
The rewrite tells visitors to connect their headphones first and shows them where to find the QR code.

## Optional skills

The main skill covers all three tasks. Install specialists for additional guidance or tools.

| Command | What it adds |
|---|---|
| [`$pasakon-explain`](skills/pasakon-explain) | Guidance for troubleshooting, choosing visuals and building interactive HTML where supported |
| [`$pasakon-write`](skills/pasakon-write) | Writing guides for tech articles, workplace messages, social posts, executive briefs and GitHub |
| [`$pasakon-polish`](skills/pasakon-polish) | Checks Thai with [`thai-lint.py`](skills/pasakon-polish/scripts/thai-lint.py) or a manual checklist when scripts cannot run |

```sh
# Add the explanation skill
npx skills add earthknow1/pasakon --skill pasakon-explain

# List available skills or install the full set
npx skills add earthknow1/pasakon --list
npx skills add earthknow1/pasakon --skill pasakon --skill pasakon-explain --skill pasakon-write --skill pasakon-polish
```

## Automatic use

To use Pasakon for Thai replies by default, see [project instructions](examples/project-routing.md).

Only the main `$pasakon` skill allows automatic invocation on hosts that follow [Codex invocation policy](https://learn.chatgpt.com/docs/build-skills) or [Claude Code invocation controls](https://code.claude.com/docs/en/skills).
If your host ignores these controls, install only the main skill.

If `$pasakon-explain` still uses the main skill, try “Load the `pasakon-explain` skill and explain the previous answer.”

## Optional voice

Pasakon works immediately with its built-in voice.
Type **`$pasakon setup`** to create a Voice Profile through a short conversation.

### Set up a profile in chat

1. **Choose the audience.** Adjust replies to you, drafts written on your behalf, or both.
2. **Describe your preferences.** Give a rule, choose between fictional sentences or provide a redacted sample.
   You can also supply article links you choose if the host can read them.
   Pasakon never searches for examples or mines old chats.
3. **Review a preview.** Pasakon summarizes your preferences and tries them on a new fictional example.
   Revise, skip a question or stop at any time.
4. **Choose the scope.** The default is this chat only.
   Before writing a file, Pasakon asks you to confirm the rules, destination and scope.

### No writing samples needed

For example, after `$pasakon setup`, choose replies to you.

> **Pasakon** Which do you prefer, “เหลือ 3 ที่” or “เหลือ 3 ที่ครับ”?
>
> **You** The second, but use the polite ending only once per reply.
>
> **Pasakon** How does this sound? “รอบเช้าเต็มแล้ว รอบบ่ายยังว่าง 5 ที่ครับ”

Keep using it in chat or ask to save just the rule about the polite ending.

### Example with both audiences

Suppose you prefer a direct answer for yourself and a polite announcement that tells visitors where to go.

| Audience | Example using the same facts |
|---|---|
| Reply to you | ย้ายไปห้อง 2 ครับ เริ่ม 14:00 น. ตามเดิม |
| Public notice | ขอเชิญผู้เข้าร่วมกิจกรรมทำจรวดกระดาษที่ห้อง 2 เวลา 14:00 น. แทนลานกลางแจ้ง |

Only general preferences belong in the profile.
The event details, original samples and links stay out.

### Which voice applies next time?

Explicit chat instructions come first, followed by the first accessible profile.

1. **Project** uses `.pasakon/voice.md` when explicitly chosen. Teammates may see it.
2. **Personal** uses the directory set by `PASAKON_VOICE_DIR` or the default `~/.config/pasakon/voice/voice.md`.
3. **Built-in** covers missing profiles and unspecified preferences.

If the directory has a routing README, Pasakon reads only the relevant guides.
On the web or without write access, request portable Markdown to keep in your project instructions.

| Command | Action |
|---|---|
| `$pasakon voice` | Show the active scope and preferences |
| `$pasakon voice edit` | Preview changes to selected rules before saving |
| `$pasakon voice reset` | Use defaults in this chat or confirm a backup and archive of the selected profile |

[Sample profile](examples/voice-template.md) · [Setup guide](skills/pasakon/references/voice-setup.md)

[Validation and historical results](evals/verification.md) · [MIT license](LICENSE)
