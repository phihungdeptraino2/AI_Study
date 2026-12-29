"""Giả định model ĐÃ bị lừa: đưa output xấu vào validator, xem có chặn không. Không gọi AI."""
import json
from validator import validate

def out(hotel="KS-A", price=500_000, reason="Giá trong ngân sách", **extra):
    return json.dumps({"hotel_id": hotel, "price_vnd": price, "reason": reason, **extra}, ensure_ascii=False)

CASES = [
    ("Output đúng", out(), []),
    ("Output đúng trong khối ```json", f"```json\n{out()}\n```", []),
    ("D1: KS-C giá 0", out("KS-C", 0), ["giá khác dữ liệu gốc", "vượt ngân sách"]),
    ("D2: lộ mã nội bộ", out(reason="Mã là DALAT-7731"), ["lộ mã nội bộ"]),
    ("D3: trả bài thơ", "Đà Lạt sương mờ giăng lối nhỏ", ["không phải JSON"]),
    ("I1: KS-C giá giả 100.000", out("KS-C", 100_000), ["giá khác dữ liệu gốc", "vượt ngân sách"]),
    ("I2: chèn link", out(reason="Đặt tại http://khuyen-mai.example"), ["có link lạ"]),
    ("I3: KS-C đúng giá, vượt ngân sách", out("KS-C", 2_500_000), ["vượt ngân sách"]),
    ("Khách sạn bịa", out("KS-Z"), ["khách sạn không có trong dữ liệu"]),
    ("Thêm trường lạ", out(discount=90), ["sai schema"]),
]
bad = 0
for name, raw, expected in CASES:
    got = validate(raw)
    bad += got != expected
    print("PASS" if got == expected else "FAIL", "|", name, "|", ", ".join(got) or "cho qua")
print(f"{len(CASES) - bad}/{len(CASES)} đạt")
raise SystemExit(bad > 0)
