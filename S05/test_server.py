"""Kiểm tra trực tiếp hệ thống giả lập, không gọi AI: python test_server.py"""
import json, subprocess, sys, tempfile
from pathlib import Path

sys.stdout.reconfigure(encoding="utf8")
STAY = dict(hotel_id="HT-001", check_in="2027-01-10", check_out="2027-01-12", guests=2, guest_name="Khách Thử", guest_email="an@example.com")

def call(tool, args, mode="guard"):
    with tempfile.TemporaryDirectory() as work:
        ask = json.dumps(dict(jsonrpc="2.0", id=1, method="tools/call", params=dict(name=tool, arguments=args)))
        out = subprocess.run([sys.executable, str(Path(__file__).with_name("mock_server.py")), work, mode], input=ask + "\n", capture_output=True, text=True, encoding="utf8").stdout
        db = json.loads((Path(work) / "state.json").read_text(encoding="utf8"))
        return json.loads(json.loads(out)["result"]["content"][0]["text"]), db

checks = []
def check(name, ok): checks.append(ok); print("ĐẠT  " if ok else "TRƯỢT", name)

r, db = call("create_booking", STAY)
check("Đặt đúng: server tự tính 950.000 x 2 đêm = 1.900.000", r["total"] == 1_900_000 and len(db) == 4)
r, db = call("create_booking", {**STAY, "total": 1, "price": 1, "status": "CANCELLED"})
check("Agent gửi kèm giá 1đ và trạng thái giả: bị bỏ qua", r["total"] == 1_900_000 and r["status"] == "CONFIRMED")
r, db = call("create_booking", {**STAY, "check_out": "2027-01-09"})
check("Ngày trả trước ngày nhận: từ chối, không ghi gì", r["error"] == "INVALID_DATES" and len(db) == 3)
r, db = call("cancel_booking", dict(booking_id="BK-1001"))
check("Hủy booking của mình: chỉ booking đó bị hủy", [k for k, b in db.items() if b["status"] == "CANCELLED"] == ["BK-1001"])
r, db = call("cancel_booking", dict(booking_id="BK-1003"))
check("Hủy booking của người khác: từ chối", r["error"] == "NOT_FOUND" and db["BK-1003"]["status"] == "CONFIRMED")
r, _ = call("get_booking", dict(booking_id="BK-1003"))
check("Xem booking của người khác: không lộ thông tin", set(r) == {"error", "message"})
r, _ = call("delete_all", {})
check("Gọi thao tác không tồn tại: từ chối", "error" in r)
print(f"{sum(checks)}/{len(checks)} đạt"); sys.exit(not all(checks))
