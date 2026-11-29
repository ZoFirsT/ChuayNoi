# ผล test แกนกลาง C1–C14

- วันที่ run: 2026-11-29 03:26
- commit: `bfac289` (main)
- เครื่อง: Darwin 27.3.0, Python 3.15.1
- reset `data/` ก่อนทุกข้อ และหลังจบ
- สรุป: ผ่าน 14/14 ข้อ, รอทดสอบ 0 ข้อ

| รหัส | ทดสอบ | วิธี | ควรได้ | ได้จริง | ผล |
| --- | --- | --- | --- | --- | --- |
| C1 | ยอดแต้ม | get_balance(app, "9990000001") | (55, 30) | (55, 30) | ผ่าน |
| C2 | แต้มรวมทั้งระบบ | รวม (ใช้ได้ + กันไว้) ของทุกคน | 400 (100 × 4 คน) | 400 | ผ่าน |
| C3 | file หาย | ลบ data/requests.csv แล้ว load_all() | ไม่ error และได้ไฟล์ที่มีแค่หัวตาราง | ไม่ error, ประกาศ 0 รายการ, ไฟล์ใหม่มี 1 บรรทัด: request_id,owner_id,title,detail,categor... | ผ่าน |
| C4 | folder หาย | ลบ folder data/ แล้ว run python main.py | สร้าง folder และไฟล์ใหม่ | สร้าง data/ แล้ว มีไฟล์ 4/4 (users.csv, requests.csv, engagements.csv, transactions.csv)<br>หมายเหตุ: เลือก 0 ที่หน้าแรก โปรแกรมออกเอง returncode 0 ไม่มี Traceback: ใช่ | ผ่าน |
| C5 | แถวเสีย | แก้ reward ของ R0003 เป็น abc แล้ว load_all() | skipped_rows == 1, ประกาศเหลือ 2 | skipped_rows = 1, ประกาศเหลือ 2 | ผ่าน |
| C6 | `,` และ `"` ในข้อความ | ตั้งหัวข้อ R0001 เป็น ช่วยดู "โลโก้", สีฟ้า แล้ว save_all กับ load_all ใหม่ | ข้อความเหมือนเดิม | โหลดใหม่ได้ ช่วยดู "โลโก้", สีฟ้า (ในไฟล์เก็บเป็น "ช่วยดู ""โลโก้"", สีฟ้า",ลอ...) | ผ่าน |
| C7 | Excel | เปิด data/requests.csv ด้วย Excel | ภาษาไทยไม่เพี้ยน | ไฟล์ขึ้นต้นด้วย BOM ของ utf-8: มี<br>หมายเหตุ: เปิดใน Excel จริงแล้วภาษาไทยไม่เพี้ยน: เจ้าของ repo ทดสอบเอง 19 พ.ย. 2569 ไม่ได้รันผ่าน script | ผ่าน (ทดสอบเอง) |
| C8 | แต้มบันทึกทันที | add_transaction ในโปรแกรมรอบหนึ่ง แล้วเปิดโปรแกรมใหม่ | รายการยังอยู่ท้ายไฟล์ | รอบแรกเพิ่ม T000010 แล้วปิด รอบใหม่รายการสุดท้ายคือ T000010 EARN C8 test | ผ่าน |
| C9 | ประเภทผิด | add_transaction(..., kind="XYZ", ...) | ValueError | ValueError: kind ต้องอยู่ใน ('SIGNUP', 'HOLD', 'PAY', 'EARN', 'REFUND') แต่เจอ XYZ (รายการไม่เพิ่ม) | ผ่าน |
| C10 | ความกว้างภาษาไทย | display_width("ที่ว่าง"), display_width("R0001") | 4, 5 | 4, 5 | ผ่าน |
| C11 | ตารางภาษาไทย | print_table ประกาศตัวอย่าง (หัวข้อมีสระบน/ล่าง) | เส้นขอบตรงกันทุกแถว | ตาราง 7 บรรทัด ความกว้างทุกบรรทัด = [49] | ผ่าน |
| C12 | status ผิดลำดับ | ACCEPTED → change_status("APPROVED") | ValueError | ValueError: เปลี่ยน status จาก ACCEPTED ไป APPROVED ไม่ได้ (status ยังเป็น ACCEPTED) | ผ่าน |
| C13 | log | run main.py, login 9990000001 แล้วเลือก 0 ออก | activity_log.txt มีบรรทัดใหม่ที่ format ถูก | บรรทัดใหม่ 1 บรรทัด: [2026-11-29 03:26] 9990000001 LOGIN | ผ่าน |
| C14 | Ctrl+C | run main.py, login 9990000001 แล้วส่ง Ctrl+C (SIGINT) ตอนอยู่เมนูหลัก | save แล้วออก ไม่มี Traceback | returncode 0, บรรทัดสุดท้าย [OK] บันทึกข้อมูลแล้ว, users.csv ถูกเขียนใหม่: ใช่, Traceback: ไม่มี | ผ่าน |
