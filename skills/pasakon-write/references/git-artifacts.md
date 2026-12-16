# Git Artifacts Reference

Use this guide together with [core-thai.md](core-thai.md) for GitHub Issues, pull requests, code reviews, review comments, and commit messages.
This skill owns wording and readability; any repository template or workflow skill owns facts, findings, severity, and structure.

## Language Selection

Choose output language in this order:
1. Language the user explicitly requests.
2. Repository-documented convention or template.
3. Language already used in the Issue, pull request, or review thread.

If none settles the choice, ask briefly before drafting.

## Preserve Tracking Anchors Verbatim

Never translate, alter, or normalize:
- Issue keys, PR numbers, SHAs, tags, branch names
- File paths, line numbers, symbols, commands, CLI flags
- Product/framework names, URLs, and exact error strings

## Artifact Rules

- **Issues & PR descriptions**: Follow the repository template. Preserve current status, impact, owner, next step, validation scope, and unknowns exactly as provided. Never convert partial or mocked checks into full passes.
- **Code reviews & inline comments**: Preserve severity, file paths, line anchors, and concrete evidence. Never soften a finding or promote an unverified hypothesis into confirmed fact.
- **Commit messages**: Follow repo conventions. When none exists, default to `<type>: <English subject>` and add a concise body only when it carries context the subject cannot.
- **Executive / stakeholder updates**: If an external management-communication skill applies, let it own audience framing and apply Thai wording rules to the resulting prose.

## Contrast Pairs

- Bad PR note: `PR นี้ได้ทำการแก้ไขปัญหาบั๊กของระบบเรียบร้อยแล้ว ซึ่งทำให้การทำงานดีขึ้นอย่างมาก`
- Good PR note: `แก้ bug ที่ทำให้ token หมดอายุไม่รีเฟรชอัตโนมัติ (เพิ่ม unit test ใน auth_test.py แล้ว ยังไม่ได้เทสต์บน staging)`

- Bad review comment: `ในส่วนของฟังก์ชันนี้ดูเหมือนว่าอาจจะไม่ค่อยดีเท่าไหร่ ควรทำการปรับปรุงเพื่อความสมบูรณ์`
- Good review comment: `[Major] parse_config() ใน config.py:42 ยังคืน dict ว่างเมื่อไฟล์หาย แนะนำให้ raise FileNotFoundError แทน เพื่อไม่ให้ caller ใช้ค่า default ผิดพลาดเงียบๆ`

## Boundary

Return draft text only. Do not post, comment, commit, push, or run Git operations as part of this skill.
