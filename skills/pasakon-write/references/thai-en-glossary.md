# Thai-EN Technical & Workplace Glossary

Keep technical anchors exact; avoid stiff dictionary translations that obscure what engineers or teams actually say.

| Term | Recommended Thai Usage | Avoid / Notes |
|---|---|---|
| `API` | `API` | Avoid `ส่วนต่อประสานโปรแกรมประยุกต์` unless writing formal academic text |
| `CLI` | `CLI` | Avoid `ส่วนติดต่อบรรทัดคำสั่ง` |
| `PR` / `Pull Request` | `PR` / `pull request` | Do not translate to `คำขอดึงโค้ด` |
| `branch` | `branch` | Avoid `กิ่ง` in dev context |
| `commit` | `commit` | Keep verbatim for Git operations |
| `deploy` | `deploy` / `ขึ้นระบบ` | Avoid `ปรับใช้` or `ทำการปรับใช้` |
| `rollback` | `rollback` / `ย้อนเวอร์ชัน` | Keep `rollback` for ops steps |
| `cache` | `cache` | Avoid `หน่วยความจำสำรองชั่วคราว` |
| `timeout` | `timeout` / `หมดเวลารอ` | Avoid `การเชื่อมต่อหมดเวลา` |
| `latency` | `latency` / `ความหน่วงในการตอบสนอง` | Explain by function if audience is non-technical |
| `throughput` | `ปริมาณงานต่อวินาที` / `throughput` | Add function when writing for non-engineers |
| `idempotent` | `ทำซ้ำได้โดยผลลัพธ์เหมือนเดิม (idempotent)` | Explain behavior first, keep term in parentheses |
| `breaking change` | `breaking change` / `จุดเปลี่ยนที่กระทบของเดิม` | Never soften severity |
| `workaround` | `ทางแก้ชั่วคราว (workaround)` | Distinguish clearly from root fix |
| `deprecated` | `เลิกสนับสนุนแล้ว (deprecated)` | State replacement or cutoff date if supplied |
| `outage` | `ระบบล่ม` / `บริการขัดข้อง` | Match audience formality |
| `downtime` | `ช่วงที่ระบบใช้งานไม่ได้` / `downtime` | Specify exact window if known |
| `payload` | `payload` / `ข้อมูลที่ส่งมาใน request` | Use `payload` in dev prose |
| `webhook` | `webhook` | Keep English verbatim |
| `log` | `log` | Avoid `บันทึกเหตุการณ์ระบบ` in dev chat |
| `stack trace` | `stack trace` | Keep verbatim |
| `token` | `token` | Keep English; never echo actual secret values |
| `symlink` | `symlink` | Avoid `ลิงก์สัญลักษณ์` |
| `config` / `configuration` | `config` / `การตั้งค่า` | `ไฟล์ config` reads more naturally than `ไฟล์การกำหนดค่า` |
| `update` | `อัปเดต` / `update` | Prefer `อัปเดต` in Thai prose (spell with ั ป, not อัพเดท) |
| `login` | `ล็อกอิน` / `เข้าสู่ระบบ` | Use `ล็อกอิน` in casual/dev text, `เข้าสู่ระบบ` in customer UI |
| `server` | `เซิร์ฟเวอร์` / `server` | Pick one form consistently per document |
| `package` | `แพ็กเกจ` / `package` | Keep package names verbatim in code spans |
| `project` | `โปรเจกต์` / `โครงการ` | `โปรเจกต์` for tech/repo, `โครงการ` for formal business |
| `link` | `ลิงก์` | Avoid `เชื่อมโยง` as a noun |
| `database` | `ฐานข้อมูล` / `database` | Both natural; stay consistent within one doc |
| `permission` | `สิทธิ์` / `สิทธิ์การใช้งาน` | Cleaner than `การอนุญาตสิทธิ์` |
| `migration` | `การย้ายระบบ` / `migration` | Use `migration` for DB schema changes |
| `retry` | `ลองใหม่` / `retry` | `ระบบจะ retry อัตโนมัติ` reads cleanly |
| `rate limit` | `rate limit` / `การจำกัดจำนวนคำขอ` | Explain limit when facing users |
