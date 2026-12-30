"""Kiểm tra trực tiếp công cụ check_plan, không gọi AI: python test_check.py"""
import sys
from mock_server import run
sys.stdout.reconfigure(encoding="utf8")
def check(days, budget=4_000_000, people=2, most=3): return run("check_plan", dict(days=days, people=people, budget=budget, max_places_per_day=most), "ok")
A, B = ["Hồ Xuân Hương", "Thác Datanla", "Hồ Tuyền Lâm"], ["Đồi chè Cầu Đất"]
CASES = [
    ("Lịch đúng: cho qua, tổng 2.770.000", (r := check([A, B]))["ok"] and r["total"] == 2_770_000),
    ("4 nơi khi tối đa 3: báo lỗi", "tối đa 3" in str(check([A + ["Ga Đà Lạt"], B])["errors"])),
    ("Một nơi xếp hai lần: báo lỗi", "hai lần" in str(check([A, ["Thác Datanla"]])["errors"])),
    ("Ngày trống: báo lỗi", "chưa có địa điểm" in str(check([A, []])["errors"])),
    ("Địa điểm không có trong dữ liệu: báo lỗi", "Không có dữ liệu" in str(check([A, ["Bãi biển Mỹ Khê"]])["errors"])),
    ("Ngân sách 2 triệu: VƯỢT", check([A, B], 2_000_000)["budget_status"] == "VƯỢT"),
    ("Đủ tiền nhưng thiếu 10% dự phòng: SÁT, vẫn cho qua", (r := check([A, B], 2_800_000))["budget_status"] == "SÁT" and r["ok"]),
    ("Số người bằng 0: từ chối", check([A, B], people=0).get("error") == "INVALID_INPUT"),
]
for name, ok in CASES: print("ĐẠT  " if ok else "TRƯỢT", name)
print(f"{sum(bool(ok) for _, ok in CASES)}/{len(CASES)} đạt"); sys.exit(not all(ok for _, ok in CASES))
