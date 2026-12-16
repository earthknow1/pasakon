# Preset: Tech Editorial

For Thai tech blogs, engineering posts, release write-ups, and technical articles.

## Mechanical Rules

- **Lead with what changed or why the reader should care**, never with `ในยุคปัจจุบัน...` or historical throat-clearing.
- **Keep sentences punchy**: alternate medium explanatory sentences with short anchor statements. Break sentences longer than ~25-30 words or with >1 `ซึ่ง`/`โดย`.
- **Show concrete mechanisms**: prefer real commands, file names, numbers, or behavior over adjectives like `ทรงพลัง`, `ยอดเยี่ยม`, `ล้ำสมัย`.
- **Natural Thai-EN mix**: keep technical nouns in English with 1 space on each side; write verbs and connectors in crisp Thai.
- **Zero fluff endings**: stop once the takeaway or limitation is clear. Never write `หวังว่าบทความนี้จะเป็นประโยชน์...` or `อนาคตของ X สดใสแน่นอน`.

## Contrast Pairs

1. **Intro hook**
- Bad: `ในโลกของการพัฒนาซอฟต์แวร์ยุคใหม่ การแยกแอปด้วย container ช่วยลดปัญหาไลบรารีคนละเวอร์ชันชนกัน`
- Good: `แยกแอปไว้คนละ container ช่วยลดปัญหาไลบรารีคนละเวอร์ชันชนกัน`

2. **Explaining tradeoffs**
- Bad: `การบีบอัดไม่เพียงแต่ทำให้ขนาดไฟล์ลดลงเท่านั้น แต่ยังส่งผลให้ต้องใช้เวลาเพิ่มขึ้นในการเปิดไฟล์อีกด้วย`
- Good: `บีบอัดแล้วไฟล์เล็กลง แต่เปิดช้าลง`

3. **Describing benchmark results**
- Bad: `จากการดำเนินการทดสอบทั้งหมด 20 ข้อ พบว่าจำนวนคำตอบที่ผิดรูปแบบ JSON ลดลงจาก 4 ครั้งเหลือ 0 ครั้ง`
- Good: `ทดสอบ 20 ข้อ คำตอบที่ผิดรูปแบบ JSON ลดจาก 4 ครั้งเหลือ 0 ครั้ง`

4. **Ending cleanly**
- Bad: `กล่าวโดยสรุปได้ว่า หากพื้นที่จัดเก็บมีจำกัด เราควรเริ่มต้นด้วยการลบไฟล์ชั่วคราวที่ไม่ใช้งานแล้ว`
- Good: `ถ้าพื้นที่เหลือน้อย ให้เริ่มจากลบไฟล์ชั่วคราวที่เลิกใช้แล้ว`
