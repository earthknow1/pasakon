# Preset: Workplace Plain

For team chats, Meeting Minutes (MoM), operational announcements, instructions, forms, and status updates.

## Mechanical Rules

- **Action or status first**: put the outcome, deadline, or required action in line 1.
- **Use natural pro-drop** when the actor is obvious (`หลังส่งคำขอ ระบบจะตรวจสอบ...` or `หากยังไม่ได้รับอีเมล ให้แจ้ง...`). Keep explicit actors whenever accountability, ownership, or handoff matters (`อนุมัติโดยทีมบัญชี`, `ทีม Infra กำลังตรวจฝั่ง DNS`).
- **One `ครับ/ค่ะ` rule**: if using polite particles in chat, put it once at greeting or closing; never append `ครับ/ค่ะ` to every bullet or sentence.
- **MoM discipline**: separate Decisions, Action Items (with Owner + Due date if provided), and Open Unknowns. Never invent owners or deadlines.
- **Incident notices**: state impact, cause with its original certainty, and current action.
  Include a workaround, next update or channel only when supplied.
  Unknown recovery time does not imply a promise to send an update.

## Contrast pairs

1. **Operational instruction**
- Bad: `ผู้ใช้งานจะต้องทำการกรอกแบบฟอร์มนี้ให้ครบถ้วน เพื่อที่ทางผู้ดูแลระบบจะได้ทำการตรวจสอบบัญชีให้ท่านต่อไปครับ`
- Good: `กรอกข้อมูลให้ครบก่อนส่ง เพื่อให้เจ้าหน้าที่ตรวจสอบบัญชีได้ครับ`

2. **Customer notice with no recovery estimate**
- Bad: `ขณะนี้ระบบเกิดเหตุขัดข้องอันเนื่องมาจากปัญหาเครือข่าย ทางทีมงานอยู่ระหว่างดำเนินการแก้ไข โดยยังไม่สามารถระบุเวลาที่จะกลับมาใช้งานได้`
- Good: `ขณะนี้ระบบใช้งานไม่ได้เพราะเครือข่ายขัดข้อง ทีมงานกำลังแก้ไข ยังระบุไม่ได้ว่าจะกลับมาใช้งานได้เมื่อไหร่`

3. **Team chat update**
- Bad: `สวัสดีครับ ในส่วนของงาน deploy API วันนี้เสร็จเรียบร้อยแล้วครับ นอกจากนี้ยังได้ทำการรันเทสต์ผ่านหมดแล้วครับ ขอบคุณครับ`
- Good: `วันนี้ deploy API เสร็จแล้ว เทสต์ผ่านทั้งหมดครับ`

4. **Meeting action item**
- Bad: `มีการมอบหมายให้ทีม Backend ทำการเพิ่ม rate limit ในขั้นตอนล็อกอิน`
- Good: `ทีม Backend รับผิดชอบเพิ่ม rate limit ตอนล็อกอิน`
