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
- Bad: `ในโลกของการพัฒนาซอฟต์แวร์ยุคใหม่ การจัดการคอนเทนเนอร์ถือเป็นสิ่งสำคัญอย่างยิ่งที่นักพัฒนาทุกคนควรเรียนรู้`
- Good: `เวลาต้องรันหลายเซอร์วิสบนเครื่องเดียวกัน Docker ช่วยแยกสภาพแวดล้อมไม่ให้ตีกันได้ทันที`

2. **Explaining tradeoffs**
- Bad: `ไม่เพียงแต่ช่วยลดขนาดอิมเมจเท่านั้น แต่ยังช่วยเพิ่มความปลอดภัยให้ระบบอีกด้วย ยิ่งไปกว่านั้นยังช่วยประหยัดค่าใช้จ่ายได้มหาศาล`
- Good: `การเปลี่ยนมาใช้ distroless image ลดขนาดไฟล์ลงเกือบครึ่งและตัดเครื่องมือที่ไม่จำเป็นออก ช่วยลดทั้งพื้นที่ดิสก์และช่องโหว่ที่อาจถูกเจาะ`

3. **Describing benchmark results**
- Bad: `จากการทดสอบพบว่าโมเดลใหม่มีประสิทธิภาพที่โดดเด่นและทำงานได้อย่างรวดเร็วเป็นอย่างมาก`
- Good: `ทดสอบกับโจทย์ 20 ข้อ โมเดลใหม่ตอบเร็วขึ้น 1.8 เท่า และผิดรูปแบบ JSON น้อยลงจาก 4 ครั้งเหลือ 0 ครั้ง`

4. **Ending cleanly**
- Bad: `กล่าวโดยสรุปได้ว่า การเลือกใช้เครื่องมือที่เหมาะสมจะนำพาทีมไปสู่ความสำเร็จในระยะยาว`
- Good: `ถ้าทีมมีคนดูแลไม่เยอะ เริ่มจากสคริปต์เดียวก่อนแล้วค่อยขยายเมื่อมีงานซ้ำเกินสัปดาห์ละ 3 รอบก็พอ`
