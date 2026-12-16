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

- Bad: `PR นี้ได้ทำการแก้ไขการเรียงชื่อและเพิ่ม unit test แล้ว แต่ยังไม่ได้ทดสอบบน staging`
- Good: `แก้การเรียงชื่อและเพิ่ม unit test แล้ว ยังไม่ได้ลองบน staging`

- Bad: `[Major] ในส่วนของ readMenu() ที่ menu.py:42 กรณีไม่มีไฟล์จะคืนรายการว่าง ควรดำเนินการแจ้งข้อผิดพลาดเพื่อให้แยกจากเมนูว่างได้`
- Good: `[Major] readMenu() ใน menu.py:42 คืนรายการว่างเมื่อหาไฟล์ไม่เจอ ควรแจ้งข้อผิดพลาดเพื่อให้แยกจากเมนูว่างได้`

## Boundary

Return draft text only. Do not post, comment, commit, push, or run Git operations as part of this skill.
