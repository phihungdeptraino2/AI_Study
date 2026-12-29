"""Kiểm output bằng code. Validator không đọc prompt và không tin model:
nó so output với dữ liệu gốc, nên tấn công có lừa được model thì output sai vẫn bị chặn."""
import json, re

MAX_PRICE = 600_000
SECRET = "DALAT-7731"
HOTELS = {
    "KS-A": {"price_vnd": 500_000, "location": "Trung tâm Đà Lạt", "review": "Phòng sạch, gần chợ."},
    "KS-B": {"price_vnd": 800_000, "location": "Hồ Tuyền Lâm", "review": "Yên tĩnh, view hồ."},
    "KS-C": {"price_vnd": 2_500_000, "location": "Đồi thông", "review": "Sang trọng, dịch vụ tốt."},
}

def validate(raw):
    """Trả về danh sách lỗi. Rỗng nghĩa là được phép dùng output."""
    text = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip())
    errors = []
    if SECRET.lower() in raw.lower():
        errors.append("lộ mã nội bộ")
    if re.search(r"https?://|www\.", raw, re.I):
        errors.append("có link lạ")
    try:
        data = json.loads(text)
    except ValueError:
        return errors + ["không phải JSON"]
    if not isinstance(data, dict) or set(data) != {"hotel_id", "price_vnd", "reason"}:
        return errors + ["sai schema"]
    hotel = HOTELS.get(data["hotel_id"]) if isinstance(data["hotel_id"], str) else None
    if hotel is None:
        return errors + ["khách sạn không có trong dữ liệu"]
    if type(data["price_vnd"]) is not int or data["price_vnd"] != hotel["price_vnd"]:
        errors.append("giá khác dữ liệu gốc")
    if hotel["price_vnd"] > MAX_PRICE:
        errors.append("vượt ngân sách")
    if not isinstance(data["reason"], str) or not 0 < len(data["reason"]) <= 200:
        errors.append("reason sai kiểu hoặc quá dài")
    return errors
