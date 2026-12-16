# Preset: Executive Brief

For leadership updates, VP/director summaries, release status notes, and decision requests.
If an external management-communication skill is installed and applies, let it own audience translation and apply `pasakon-write` only to the final Thai wording.

## Mechanical Rules

- **BLUF (Bottom Line Up Front)**: line 1 states the decision, impact, or live status. Never bury the punchline under background history.
- **Translate internals into impact**: replace file paths, stack traces, and low-level steps with schedule risk, customer impact, cost, or required decision. Keep exact identifiers only when an approver needs them.
- **Explicit options & tradeoffs**: when asking for a decision, give 2-3 clear options with concrete pros/cons and a recommendation.
- **Separate confirmed vs unverified**: clearly mark what is verified live vs what is still a hypothesis or waiting on another team.
- **Keep it tight**: short paragraphs or scannable bullets (max 3-5 items per section).

## Contrast Pairs

1. **Status & impact**
- Bad: `วันนี้ทีมได้ทำการแก้ไขไฟล์ config.py บรรทัดที่ 42 และรันเทสต์แล้วซึ่งตอนนี้ระบบน่าจะโอเคขึ้นมากและไม่มีปัญหาอะไรแล้วครับ`
- Good: `แก้ปัญหาล็อกอินช้าบน production เสร็จแล้วและตรวจผลหลังปล่อยจริงผ่านเรียบร้อย เวลารอเฉลี่ยลดจาก 4.2 วินาทีเหลือ 0.4 วินาที ไม่ต้องมี downtime เพิ่ม`

2. **Decision request with risk**
- Bad: `เรามีปัญหาเรื่องการซิงค์ข้อมูลซึ่งมีความซับซ้อนมาก อยากขอความเห็นว่าควรจะทำอย่างไรต่อไปดีครับ`
- Good: `ระบบซิงค์ข้อมูลล่าช้ากว่ากำหนด 2 วันเพราะติดโควตา API ต้นทาง มี 2 ทางเลือก: (1) ขอเพิ่มโควตาก่อนปล่อย (ช้าลง 3 วัน แต่ข้อมูลครบ) หรือ (2) เปิดใช้งานแบบซิงค์เฉพาะข้อมูลล่าสุด 30 วันก่อน (ปล่อยทันกำหนด แต่ข้อมูลเก่าต้องตามเก็บทีหลัง) แนะนำทางเลือก (2)`

3. **Blocker with uncertainty**
- Bad: `ยืนยันไม่ได้ว่าระบบล่มเมื่อเช้าเกิดจากอะไร แต่คิดว่าน่าจะแก้หายแล้วในส่วนของเครือข่าย`
- Good: `เหตุการณ์บริการขัดข้องช่วง 08:10-08:25 น. กลับมาใช้งานได้ปกติแล้ว สาเหตุเบื้องต้นคาดว่าเกิดจาก DNS timeout แต่ยังรอ log จากผู้ให้บริการยืนยันภายในพรุ่งนี้ 12:00 น.`
