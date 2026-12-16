# Technical Explanation Contrast Pairs

Where present, Facts supply the evidence and Bad shows a flawed interpretation.
Use only the actual input for facts.

## 1. Runtime & CLI Errors

**`ECONNREFUSED` with an unknown cause**

For a bare refusal, separate the observation from the questions to check.
Use the two lines below, substituting the supplied endpoint.
Keep listener state and packet behavior out of the factual line unless logs show them.

- **ที่ยืนยันได้จากข้อความนี้** ปลายทาง localhost:5432 ปฏิเสธการเชื่อมต่อ (ECONNREFUSED) ยังระบุสาเหตุไม่ได้
- **สิ่งที่ควรเช็ก** แอปชี้ไปถูกเครื่องไหม บริการเปิดรับที่พอร์ต 5432 อยู่หรือเปล่า มีการตั้งค่าให้ปฏิเสธการเชื่อมต่อหรือไม่

**`ENOENT` missing file**

- Bad: `เกิดข้อผิดพลาด ENOENT ในขั้นตอนการอ่านไฟล์ config.json ที่ loader.ts:14 ซึ่งหมายความว่าไม่มีไฟล์หรือไดเรกทอรีดังกล่าวอยู่`
- Good: `อ่าน config.json ไม่ได้เพราะหาไฟล์ตามที่อยู่ที่ระบุไม่เจอ (ENOENT ที่ loader.ts:14) ลองเช็กชื่อไฟล์และโฟลเดอร์ที่ใช้รันคำสั่ง`

**HTTP 502**

- Facts: `มีเพียง HTTP 502`
- Bad: `หน้าเว็บแสดงรหัส 502 เพราะบริการปลายทางล่มแน่นอน`
- Good: `หน้าเว็บขึ้น 502 เพราะเกตเวย์ไม่ได้รับคำตอบที่ใช้ได้จากบริการปลายทาง ลองดู log ของทั้งสองฝั่งก่อนสรุปว่าบริการล่มหรือไม่`

## 2. Test & Build Failures

**Partial / Mocked Pass (Do not overclaim!)**
- Facts: `unit test ของ auth ผ่าน 12 เคส ใช้ mock database ยังไม่ได้รัน integration test กับฐานข้อมูลจริง`
- Bad: `การทดสอบทั้งหมดผ่านเรียบร้อยแล้วและระบบพร้อมสำหรับการปล่อยขึ้น production ได้เลย`
- Good: `unit test ของ auth ผ่านครบ 12 เคส (ใช้ mock database) แต่ยังไม่ได้รัน integration test กับฐานข้อมูลจริง จึงยังยืนยันความเข้ากันได้ของ migration รอบนี้ไม่ได้`

**Type / Dependency Break**
- Facts: `parseUser() ใน user.ts:28 เปลี่ยนค่าคืนเป็น User | null แต่ profile.ts:61 ยังอ่าน .email โดยไม่เช็ก null ทำให้ build ไม่ผ่าน`
- Bad: `การ build ล้มเหลวเนื่องจากเกิดความไม่สอดคล้องกันของชนิดข้อมูลใน TypeScript หลายจุดซึ่งต้องทำการแก้ไข`
- Good: `build ไม่ผ่านเพราะฟังก์ชัน parseUser() ใน user.ts:28 เปลี่ยนค่าคืนเป็น User | null แต่ฝั่ง caller ใน profile.ts:61 ยังอ่าน .email ตรงๆ โดยไม่เช็ก null`

## 3. Code & PR Diff Explanations

- Facts: `เพิ่ม TTL 5 นาทีให้รายการสินค้าใน cache.ts และล้าง key ทันทีเมื่อแก้ราคา`
- Bad: `PR นี้ได้ทำการเปลี่ยนแปลงไฟล์หลายไฟล์เพื่อปรับปรุงประสิทธิภาพของแคชให้ดีขึ้นอย่างมาก`
- Good: `PR นี้เก็บรายการสินค้าใน cache.ts ไว้ 5 นาที และล้าง key ทันทีเมื่อแก้ราคา`

## 4. Architecture & Concepts

**Idempotency**
- Bad: `Idempotency คือคุณสมบัติทางคณิตศาสตร์และการเขียนโปรแกรมที่ทำให้การดำเนินการซ้ำให้ผลลัพธ์เช่นเดิม`
- Good: `idempotency หมายถึงทำรายการเดิมซ้ำแล้วผลยังเหมือนทำครั้งเดียว เช่น ระบบที่ตรวจคำขอซ้ำอาจใช้ idempotency key เพื่อป้องกันการจ่ายซ้ำ`

**DNS TTL & Propagation**
- Bad: `DNS TTL คือ Time To Live ซึ่งเป็นค่าเวลาที่กำหนดว่าเรคคอร์ดจะอยู่ในแคชได้นานเท่าใดก่อนจะถูกล้าง`
- Good: `TTL ของ DNS บอกว่าตัวกลางเก็บข้อมูลไว้ใน cache ได้นานแค่ไหน หลังเปลี่ยน IP บางคนอาจยังไปที่เดิมจนกว่า cache จะหมดอายุ`

## 5. Hypothesis & Uncertainty Discipline

- Facts: `orders.py:84 ยิง query หลัก 1 ครั้ง แล้วเพิ่มตามจำนวนรายการบนหน้า dashboard ยังไม่ได้จับเวลาฐานข้อมูล`
- Bad: `ปัญหาหน้าเว็บช้าเกิดจาก N+1 query ในหน้า dashboard แน่นอน 100% เพราะมีการวนลูปดึงข้อมูล`
- Good: `ลูปใน orders.py:84 ยิง query เพิ่มตามจำนวนรายการบนหน้า dashboard (N+1 query) อาจทำให้หน้าช้า แต่ยังไม่ได้จับเวลาฐานข้อมูล`
