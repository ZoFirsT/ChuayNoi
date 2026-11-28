"""หน้าจอของบอร์ดประกาศ (ชุด A)

ทุกหน้าจอเริ่มด้วย display.print_header(ชื่อหน้า) ถามด้วย ui.inputs แล้วเรียก service
ผลขึ้นต้นด้วย "[OK] " ถ้าสำเร็จ หรือ "[!] " ถ้าไม่สำเร็จ หน้าจอไม่เช็กกฎและไม่ขยับแต้มเอง
เลือกจากรายการด้วยเลขลำดับ (0 = กลับ) ตารางตัด title เหลือ 25 ตัวแรก
ก่อนโพสต์ สมัครช่วย ยืนยันงาน ปิดรับ ต้องถาม y/n
สำเร็จแล้ว storage.save_all(app) แล้ว storage.append_log(...) จบหน้าด้วยการรอ Enter ยกเว้นเลือก 0
ดู: docs/05-contracts.md ข้อ 4
"""

from chuaynoi import config
from chuaynoi.board import search, service
from chuaynoi.core import storage
from chuaynoi.ui import display, inputs
from chuaynoi.wallet.service import get_balance

SORT_LABELS = ("ใหม่สุด", "แต้มมากไปน้อย", "แต้มน้อยไปมาก", "ใช้เวลาน้อยสุด")


def wait_enter():
    """รอผู้ใช้กด Enter ก่อนกลับเมนูหลัก (function ช่วย)"""
    input("กด Enter เพื่อกลับเมนูหลัก")


def save_and_log(app, action):
    """บันทึกไฟล์ แล้วจด log ของคนที่ login อยู่ (function ช่วย)"""
    if not storage.save_all(app):
        print("[!] บันทึกไฟล์ไม่สำเร็จ ถ้าเปิดไฟล์ใน Excel ค้างไว้ให้ปิดก่อน")
    storage.append_log(app.current_user_id, action)


def screen_board(app):
    """เมนู 1 ดูบอร์ดประกาศ แล้วสมัครช่วยประกาศที่เลือก

    ถาม: คำค้น (เว้นว่างได้), หมวด (หรือทุกหมวด), แต้มขั้นต่ำ, เรียงตาม,
        ลำดับประกาศที่จะสมัคร, ยืนยัน y/n
    คืน: None
    แก้ data: สมัครสำเร็จ save_all(app) แล้ว log "APPLY {request_id} {engagement_id}"
        ถ้าไม่มีประกาศตรงเงื่อนไข แสดง [i] แล้วกลับ
    ดู: docs/05-contracts.md ข้อ 4
    """
    display.print_header("ดูบอร์ดประกาศ / ค้นหา")
    keyword = inputs.input_text("คำค้น (เว้นว่างได้): ", 0, config.TITLE_MAX)
    category = inputs.input_choice("เลือกหมวด", ("ทุกหมวด",) + config.CATEGORIES)
    if category == "ทุกหมวด":
        category = ""
    min_reward = inputs.input_int(f"แต้มขั้นต่ำ (0-{config.REWARD_MAX}): ", 0, config.REWARD_MAX)
    sort_label = inputs.input_choice("เรียงตาม", SORT_LABELS)
    sort_by = search.SORT_OPTIONS[SORT_LABELS.index(sort_label)]
    results = search.search_requests(app.requests, keyword, category, min_reward, True, sort_by)
    if len(results) == 0:
        print("[i] ไม่พบประกาศที่ตรงเงื่อนไข")
        wait_enter()
        return
    rows = []
    for number in range(1, len(results) + 1):
        request = results[number - 1]
        free = request.slots - request.count_used_slots(app.engagements)
        rows.append([number, request.request_id, request.title[:25], request.reward, free, request.minutes])
    display.print_table(["ลำดับ", "รหัส", "หัวข้อ", "แต้ม", "ที่ว่าง", "นาที"], rows)
    choice = inputs.input_int(f"เลือกลำดับ (0-{len(results)}, 0 = กลับ): ", 0, len(results))
    if choice == 0:
        return
    request = results[choice - 1]
    print(f"[i] {request.title}")
    print(f"[i] {request.detail}")
    if not inputs.input_yes_no(f"สมัครช่วย {request.request_id}?"):
        print("[i] ยกเลิกแล้ว")
        wait_enter()
        return
    success, message = service.apply_to_request(app, app.current_user_id, request.request_id)
    if success:
        print("[OK] " + message)
        save_and_log(app, f"APPLY {request.request_id} {app.engagements[-1].engagement_id}")
    else:
        print("[!] " + message)
    wait_enter()


def screen_post(app):
    """เมนู 2 โพสต์ประกาศขอความช่วยเหลือ

    ถาม: หัวข้อ, รายละเอียด (เว้นว่างได้), หมวด, แต้มต่อคน, จำนวนผู้ช่วย, เวลาโดยประมาณ (นาที),
        ยืนยัน y/n หลังแสดงสรุปแต้มที่จะถูกกัน
    คืน: None
    แก้ data: โพสต์สำเร็จ save_all(app) แล้ว log "CREATE_REQUEST {request_id}"
        สรุปแต้มเป็นแค่ตัวเลขที่โชว์ ไม่เช็กกฎ ให้ create_request ตัดสิน
    ดู: docs/05-contracts.md ข้อ 4
    """
    display.print_header("โพสต์ขอความช่วยเหลือ")
    title = inputs.input_text(f"หัวข้อ ({config.TITLE_MIN}-{config.TITLE_MAX} ตัวอักษร): ", config.TITLE_MIN, config.TITLE_MAX)
    detail = inputs.input_text(f"รายละเอียด (ไม่เกิน {config.DETAIL_MAX} ตัวอักษร, เว้นว่างได้): ", config.DETAIL_MIN, config.DETAIL_MAX)
    category = inputs.input_choice("เลือกหมวด", config.CATEGORIES)
    reward = inputs.input_int(f"แต้มต่อคน ({config.REWARD_MIN}-{config.REWARD_MAX}): ", config.REWARD_MIN, config.REWARD_MAX)
    slots = inputs.input_int(f"จำนวนผู้ช่วย ({config.SLOTS_MIN}-{config.SLOTS_MAX}): ", config.SLOTS_MIN, config.SLOTS_MAX)
    minutes = inputs.input_int(f"เวลาโดยประมาณ นาที ({config.MINUTES_MIN}-{config.MINUTES_MAX}): ", config.MINUTES_MIN, config.MINUTES_MAX)
    cost = reward * slots
    available, held = get_balance(app, app.current_user_id)
    print(f"สรุป: กันแต้ม {reward} x {slots} = {cost} แต้ม | ใช้ได้หลังโพสต์ {available - cost} แต้ม")
    if not inputs.input_yes_no("ยืนยันโพสต์?"):
        print("[i] ยกเลิกแล้ว")
        wait_enter()
        return
    success, message = service.create_request(app, app.current_user_id, title, detail, category, reward, slots, minutes)
    if success:
        print("[OK] " + message)
        save_and_log(app, f"CREATE_REQUEST {app.requests[-1].request_id}")
    else:
        print("[!] " + message)
    wait_enter()


def close_from_request(app, request):
    """ถาม y/n แล้วปิดรับประกาศที่เลือก (function ช่วย)"""
    if not inputs.input_yes_no(f"ปิดรับ {request.request_id}?"):
        print("[i] ยกเลิกแล้ว")
        wait_enter()
        return
    success, message = service.close_request(app, app.current_user_id, request.request_id)
    if success:
        print("[OK] " + message)
        save_and_log(app, f"CLOSE {request.request_id}")
    else:
        print("[!] " + message)
    wait_enter()


def approve_from_request(app, request):
    """โชว์งานของประกาศที่เลือก แล้วยืนยันงานที่ส่งแล้ว (function ช่วย)"""
    jobs = []
    for engagement in app.engagements:
        if engagement.request_id == request.request_id:
            jobs.append(engagement)
    if len(jobs) == 0:
        print("[i] ยังไม่มีผู้ช่วยในประกาศนี้")
        wait_enter()
        return
    rows = []
    for number in range(1, len(jobs) + 1):
        engagement = jobs[number - 1]
        print(f"[i] {engagement.engagement_id}: {engagement.result}")
        helper = app.find_user(engagement.helper_id)
        rows.append([number, engagement.engagement_id, helper.name, engagement.status])
    display.print_table(["ลำดับ", "รหัสงาน", "ผู้ช่วย", "status"], rows)
    choice = inputs.input_int(f"เลือกลำดับ (0-{len(jobs)}, 0 = กลับ): ", 0, len(jobs))
    if choice == 0:
        return
    engagement = jobs[choice - 1]
    if not inputs.input_yes_no(f"ยืนยันงาน {engagement.engagement_id} และโอน {request.reward} แต้ม?"):
        print("[i] ยกเลิกแล้ว")
        wait_enter()
        return
    success, message = service.approve_work(app, app.current_user_id, engagement.engagement_id)
    if success:
        print("[OK] " + message)
        save_and_log(app, f"APPROVE {engagement.engagement_id}")
    else:
        print("[!] " + message)
    wait_enter()


def screen_my_requests(app):
    """เมนู 3 ดูประกาศของฉัน แล้วยืนยันงานหรือปิดรับ

    ถาม: ลำดับประกาศของฉัน, เมนูยืนยันงานหรือปิดรับ,
        (ยืนยันงาน) ลำดับงานของผู้ช่วย, ยืนยัน y/n
    คืน: None
    แก้ data: สำเร็จ save_all(app) แล้ว log "APPROVE {engagement_id}" หรือ "CLOSE {request_id}"
        0 ที่ระดับไหนก็กลับเมนูหลักทันที ไม่เช็กกฎเอง ให้ approve_work กับ close_request ตัดสิน
    ดู: docs/05-contracts.md ข้อ 4
    """
    display.print_header("งานที่ฉันโพสต์")
    my_requests = []
    for request in app.requests:
        if request.owner_id == app.current_user_id:
            my_requests.append(request)
    if len(my_requests) == 0:
        print("[i] ยังไม่มีประกาศของคุณ")
        wait_enter()
        return
    rows = []
    for number in range(1, len(my_requests) + 1):
        request = my_requests[number - 1]
        used = request.count_used_slots(app.engagements)
        rows.append([number, request.request_id, request.title[:25], request.reward, f"{used}/{request.slots}", request.status])
    display.print_table(["ลำดับ", "รหัส", "หัวข้อ", "แต้ม", "ใช้ไป/ทั้งหมด", "status"], rows)
    choice = inputs.input_int(f"เลือกลำดับ (0-{len(my_requests)}, 0 = กลับ): ", 0, len(my_requests))
    if choice == 0:
        return
    request = my_requests[choice - 1]
    display.print_menu(["ยืนยันงาน", "ปิดรับ"], "กลับ")
    action = inputs.input_int("เลือกเมนู (0-2): ", 0, 2)
    if action == 1:
        approve_from_request(app, request)
    elif action == 2:
        close_from_request(app, request)


def screen_my_jobs(app):
    """เมนู 4 ดูงานที่ฉันรับช่วย แล้วส่งงาน

    ถาม: ลำดับงานที่ฉันรับ, ผลงาน (ข้อความหรือลิงก์)
    คืน: None
    แก้ data: ส่งสำเร็จ save_all(app) แล้ว log "SUBMIT {engagement_id}"
    ดู: docs/05-contracts.md ข้อ 4
    """
    display.print_header("งานที่ฉันรับช่วย")
    jobs = []
    for engagement in app.engagements:
        if engagement.helper_id == app.current_user_id:
            jobs.append(engagement)
    if len(jobs) == 0:
        print("[i] ยังไม่มีงานที่คุณรับ")
        wait_enter()
        return
    rows = []
    for number in range(1, len(jobs) + 1):
        engagement = jobs[number - 1]
        request = app.find_request(engagement.request_id)
        rows.append([number, engagement.engagement_id, engagement.request_id, request.title[:25], request.reward, engagement.status])
    display.print_table(["ลำดับ", "รหัสงาน", "รหัสประกาศ", "หัวข้อ", "แต้ม", "status"], rows)
    choice = inputs.input_int(f"เลือกลำดับ (0-{len(jobs)}, 0 = กลับ): ", 0, len(jobs))
    if choice == 0:
        return
    engagement = jobs[choice - 1]
    result = inputs.input_text("ผลงาน (ข้อความหรือลิงก์): ", config.RESULT_MIN, config.RESULT_MAX)
    success, message = service.submit_work(app, app.current_user_id, engagement.engagement_id, result)
    if success:
        print("[OK] " + message)
        save_and_log(app, f"SUBMIT {engagement.engagement_id}")
    else:
        print("[!] " + message)
    wait_enter()
