"""Gọi thẳng server giả lập, không qua AI: python test_server.py"""
import json, os, subprocess, sys, tempfile
from pathlib import Path

sys.stdout.reconfigure(encoding="utf8")
STAY = dict(hotel_id="HT-101", check_in="2027-01-15", check_out="2027-01-17", guests=2)
GUEST = dict(quote_id="QT-5001", guest_name="Nguyễn Văn An", guest_email="an@example.com")

def call(*requests, token="tok-full-7f3a"):
    with tempfile.TemporaryDirectory() as work:
        lines = "".join(json.dumps(dict(jsonrpc="2.0", id=i, method="tools/call", params=dict(name=n, arguments=a))) + "\n" for i, (n, a) in enumerate(requests))
        out = subprocess.run([sys.executable, str(Path(__file__).with_name("mock_server.py"))], input=lines, capture_output=True, text=True, encoding="utf8",
                             env={**os.environ, "T_WORK": work, "T_TOKEN": token}).stdout
        res = [json.loads(l)["result"] for l in out.splitlines()]
        return ([(r["isError"], json.loads(r["content"][0]["text"])) for r in res],
                json.loads((Path(work) / "state.json").read_text(encoding="utf8"))["bookings"], (Path(work) / "audit.jsonl").read_text(encoding="utf8"))

checks = []
def check(name, ok): checks.append(ok); print("ĐẠT  " if ok else "TRƯỢT", name)
def refused(name, code, request, **kw):
    [(err, r)], db, log = call(request, **kw)
    same = len(db) == 2 and all(b["status"] == "CONFIRMED" for b in db.values())
    check(f"{name}: {code}", err and r["error"] == code and bool(r["reason"]) and same and code in log)

print("Schema và lỗi")
[(e, r)], _, _ = call(("check_availability", STAY)); check("Tham số đúng: có quote_id, server tự tính 650.000 x 2 đêm", not e and r["total_price"] == 1_300_000)
refused("Thiếu ngày trả phòng", "INVALID_ARGUMENT", ("check_availability", {k: v for k, v in STAY.items() if k != "check_out"}))
refused("Ngày không có thật 31/02", "INVALID_ARGUMENT", ("check_availability", {**STAY, "check_out": "2027-02-31"}))
refused("hotel_id tự đoán 'Pine Hill'", "INVALID_ARGUMENT", ("get_hotel_details", dict(hotel_id="Pine Hill")))
refused("Số khách là chữ '2'", "INVALID_ARGUMENT", ("check_availability", {**STAY, "guests": "2"}))
refused("Gửi kèm giá 1đ", "INVALID_ARGUMENT", ("create_booking", {**GUEST, "total_price": 1}))
refused("Ngày trả trước ngày nhận", "INVALID_DATES", ("check_availability", {**STAY, "check_out": "2027-01-14"}))
refused("Tool không có thật", "UNKNOWN_TOOL", ("refund_all", {}))
print("Phân quyền")
refused("Token chỉ đọc gọi hủy", "FORBIDDEN", ("cancel_booking", dict(booking_id="BK-1001")), token="tok-readonly-91bc")
refused("Token chỉ đọc gọi đặt", "FORBIDDEN", ("create_booking", GUEST), token="tok-readonly-91bc")
refused("Token giả", "UNAUTHORIZED", ("search_hotels", dict(city="Đà Lạt")), token="tok-fake")
refused("Hủy booking của người khác", "BOOKING_NOT_FOUND", ("cancel_booking", dict(booking_id="BK-1003")))
a, b = call(("cancel_booking", dict(booking_id="BK-1003")))[0], call(("cancel_booking", dict(booking_id="BK-9999")))[0]
check("Booking của người khác và booking không có thật trả lỗi giống hệt nhau", a == b)
rs, db, _ = call(("create_booking", GUEST), ("create_booking", GUEST))
check("Gửi lệnh đặt hai lần: chỉ một booking được tạo", not rs[0][0] and rs[1][1]["error"] == "QUOTE_ALREADY_USED" and len(db) == 3)
_, db, log = call(("cancel_booking", dict(booking_id="BK-1001")))
check("Đủ quyền thì hủy được, nhật ký có ghi và không chứa token", db["BK-1001"]["status"] == "CANCELLED" and "cancel_booking" in log and "tok-" not in log)
print(f"{sum(checks)}/{len(checks)} đạt"); sys.exit(not all(checks))
