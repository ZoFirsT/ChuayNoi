# ผล test

ผลจากการ run test case จริงของทั้ง 3 ชุด เมื่อ 29 พ.ย. 2569 ด้วย code ที่ commit `bfac289`
ตัว test case แต่ละข้อ (ทำยังไง, expected คืออะไร) อยู่ในไฟล์ของแต่ละชุดใน `docs/tasks/`

| ชุด | macOS | Windows 11 |
| --- | --- | --- |
| แกนกลาง C1–C14 | [core-macos.md](core-macos.md) ผ่าน 14/14 | [core-windows.md](core-windows.md) ผ่าน 13 ข้อ ส่วน C7 (เปิดไฟล์ด้วย Excel) ทดสอบบน Mac |
| ชุด A A1–A16 | [a-macos.md](a-macos.md) ผ่าน 16/16 | [a-windows.md](a-windows.md) ผ่าน 16/16 |
| ชุด B B1–B13 | [b-macos.md](b-macos.md) ผ่าน 13/13 | [b-windows.md](b-windows.md) ผ่าน 13/13 |

- ทุกไฟล์ reset `data/` ก่อน run คอลัมน์ "ได้จริง" คือ output ที่ได้ตอน run ไม่ได้พิมพ์เอง
- ภาพหน้าจอกับคลิปที่ note ท้าย `core-windows.md` อ้างถึง (`Assets/...`) เก็บอยู่ในเครื่องเจ้าของ repo ไม่ได้อยู่ใน repo นี้
