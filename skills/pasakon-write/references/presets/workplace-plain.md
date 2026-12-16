# Preset: Workplace Plain

For team chats, Meeting Minutes (MoM), operational announcements, instructions, forms, and status updates.

## Mechanical Rules

- **Action or status first**: put the outcome, deadline, or required action in line 1.
- **Use natural pro-drop** when the actor is obvious (`หลังส่งคำขอ ระบบจะตรวจสอบ...` or `หากยังไม่ได้รับอีเมล ให้แจ้ง...`). Keep explicit actors whenever accountability, ownership, or handoff matters (`อนุมัติโดยทีมบัญชี`, `ทีม Infra กำลังตรวจฝั่ง DNS`).
- **One `ครับ/ค่ะ` rule**: if using polite particles in chat, put it once at greeting or closing; never append `ครับ/ค่ะ` to every bullet or sentence.
- **MoM discipline**: separate Decisions, Action Items (with Owner + Due date if provided), and Open Unknowns. Never invent owners or deadlines.
- **Outage / incident notices**: clearly state (1) what is affected now, (2) confirmed vs suspected cause (preserve uncertainty!), (3) workaround if any, (4) next update time or action.

## Contrast Pairs

1. **Operational instruction**
- Bad: `ผู้ใช้งานจะต้องทำการกรอกแบบฟอร์มนี้ให้ครบถ้วน เพื่อที่ทางผู้ดูแลระบบจะได้ทำการตรวจสอบบัญชีให้ท่านต่อไปครับ`
- Good: `กรอกข้อมูลให้ครบก่อนส่ง เพื่อให้เจ้าหน้าที่ตรวจสอบบัญชีได้ครับ`

2. **Technical incident notice to customers/team (keep deliverable as announcement!)**
- Bad: `เรียนลูกค้าทุกท่าน ขณะนี้ระบบของเราเกิดปัญหา DNS ทำให้ไม่สามารถเข้าใช้งานได้ ทั้งนี้เราไม่เพียงแค่กำลังแก้ไขอย่างเร่งด่วน แต่ยังตรวจสอบอย่างละเอียดด้วย`
- Good: `ขณะนี้บริการเข้าใช้งานไม่ได้ชั่วคราว เบื้องต้นพบความผิดปกติที่ฝั่ง DNS (อยู่ระหว่างยืนยันสาเหตุ) ระหว่างนี้ยังใช้งานผ่าน IP สำรองไม่ได้ ทีมกำลังเร่งแก้ไขและจะอัปเดตอีกครั้งเวลา 17:30 น.`

3. **Team chat update**
- Bad: `สวัสดีครับ ในส่วนของงาน deploy API วันนี้เสร็จเรียบร้อยแล้วครับ นอกจากนี้ยังได้ทำการรันเทสต์ผ่านหมดแล้วครับ ขอบคุณครับ`
- Good: `deploy API รอบวันนี้เรียบร้อยแล้วครับ เทสต์ผ่านครบทั้ง unit และ integration`

4. **Meeting action item**
- Bad: `มีการพูดคุยกันว่าควรจะทำการปรับปรุงระบบล็อกอินให้ปลอดภัยมากขึ้น`
- Good: `Action: ปรับ flow ล็อกอินเพิ่ม rate limit (Owner: ทีม Backend, กำหนดส่ง: ยังไม่ระบุวัน)`
