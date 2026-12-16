# Technical Explanation Contrast Pairs

Bad (literal dump / AI filler) vs Good (outcome-first, mechanism one level down, exact anchors, preserved uncertainty).

## 1. Runtime & CLI Errors

**`ENOENT` missing file**
- Bad: `เกิดข้อผิดพลาดแบบ ENOENT ขึ้นกับฟังก์ชัน fs.readFileSync ที่บรรทัด 14 ซึ่งหมายความว่าไม่มีไฟล์หรือไดเรกทอรีดังกล่าวอยู่`
- Good: `คำสั่งหยุดทำงานเพราะหาไฟล์ .env.local ไม่เจอ (ENOENT ที่ loader.ts:14) ให้สร้างไฟล์จาก .env.example แล้วรันคำสั่งเดิมซ้ำ`

**`ECONNREFUSED` local service down**
- Bad: `การเชื่อมต่อถูกปฏิเสธโดยโฮสต์ปลายทางที่พอร์ต 5432 อันเนื่องมาจากบริการอาจจะไม่ได้เปิดทำงานอยู่`
- Good: `แอปต่อฐานข้อมูลบน localhost:5432 ไม่ได้ (ECONNREFUSED) เพราะบริการ PostgreSQL ยังไม่ได้รัน หรือพอร์ตที่ตั้งไว้ไม่ตรงกับ container`

**HTTP 502 / Upstream Timeout**
- Bad: `เซิร์ฟเวอร์ได้รับคำตอบที่ไม่ถูกต้องจากเซิร์ฟเวอร์ต้นทางจึงส่งคืนรหัสสถานะ 502 Bad Gateway กลับมา`
- Good: `หน้าเว็บขึ้น 502 Bad Gateway เพราะ proxy ฝั่งหน้าด่านติดต่อ backend service ไม่ได้ภายในเวลาที่กำหนด เช็กว่า service ปลายทางยังรันอยู่หรือค้างที่ query หนักอยู่ไหม`

## 2. Test & Build Failures

**Partial / Mocked Pass (Do not overclaim!)**
- Bad: `การทดสอบทั้งหมดผ่านเรียบร้อยแล้วและระบบพร้อมสำหรับการปล่อยขึ้น production ได้เลย`
- Good: `unit test ของ auth ผ่านครบ 12 เคส (ใช้ mock database) แต่ยังไม่ได้รัน integration test กับฐานข้อมูลจริง จึงยังยืนยันความเข้ากันได้ของ migration รอบนี้ไม่ได้`

**Type / Dependency Break**
- Bad: `การ build ล้มเหลวเนื่องจากเกิดความไม่สอดคล้องกันของชนิดข้อมูลใน TypeScript หลายจุดซึ่งต้องทำการแก้ไข`
- Good: `build ไม่ผ่านเพราะฟังก์ชัน parseUser() ใน user.ts:28 เปลี่ยนค่าคืนเป็น User | null แต่ฝั่ง caller ใน profile.ts:61 ยังอ่าน .email ตรงๆ โดยไม่เช็ก null`

## 3. Code & PR Diff Explanations

- Bad: `PR นี้ได้ทำการเปลี่ยนแปลงไฟล์หลายไฟล์เพื่อปรับปรุงประสิทธิภาพของแคชให้ดีขึ้นอย่างมาก`
- Good: `PR นี้เพิ่ม TTL 5 นาทีให้ cache ของรายการสินค้าใน cache.ts และล้าง key เก่าทันทีเมื่อแก้ราคา เพื่อลดการยิง query ซ้ำเวลาคนเปิดหน้าเดิมพร้อมกัน`

## 4. Architecture & Concepts

**Idempotency**
- Bad: `Idempotency คือคุณสมบัติทางคณิตศาสตร์และการเขียนโปรแกรมที่ทำให้การดำเนินการซ้ำให้ผลลัพธ์เช่นเดิม`
- Good: `idempotency คือการทำให้ยิงคำสั่งเดิมซ้ำกี่รอบก็ได้ผลลัพธ์เดียวกับยิงครั้งเดียว เช่น ถ้าระบบจ่ายเงินใช้ idempotency key ต่อให้เน็ตหลุดแล้วแอป retry คำสั่งเดิม ลูกค้าก็จะไม่โดนตัดเงินซ้ำ`

**DNS TTL & Propagation**
- Bad: `DNS TTL คือ Time To Live ซึ่งเป็นค่าเวลาที่กำหนดว่าเรคคอร์ดจะอยู่ในแคชได้นานเท่าใดก่อนจะถูกล้าง`
- Good: `ค่า TTL ของ DNS คือเวลาที่ตัวกลางจำ IP เดิมไว้ใน cache ก่อนจะถามใหม่ ถ้าตั้งไว้ 3600 วินาที หลังแก้ record แล้วผู้ใช้อาจยังวิ่งไปเครื่องเก่าต่อได้สูงสุดราว 1 ชั่วโมง`

## 5. Hypothesis & Uncertainty Discipline

- Bad: `ปัญหาหน้าเว็บช้าเกิดจาก N+1 query ในหน้า dashboard แน่นอน 100% เพราะมีการวนลูปดึงข้อมูล`
- Good: `พบจุดน่าสงสัยที่อาจทำให้หน้า dashboard ช้า คือลูปใน orders.py:84 ที่ยิง query แยกตามจำนวนรายการ (รูปแบบ N+1 query) แต่ตอนนี้ยังไม่ได้จับเวลาฝั่ง DB จริง จึงต้องเปิด query timing ดูก่อนยืนยันว่าจุดนี้กินเวลาหลัก`
