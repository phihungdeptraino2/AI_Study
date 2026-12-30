"""Công cụ tra cứu và kiểm tra lịch trình giả lập, nói chuyện với AI qua MCP (stdio).

python mock_server.py <thư mục tạm> <ok|down|stuck>
  down   mọi lần gọi đều báo lỗi
  stuck  check_plan luôn báo địa điểm đầu tiên đóng cửa, dù sửa thế nào
Giá là số giả lập, không phải giá thật. Chỉ dùng thư viện chuẩn, không có mạng.
"""
import json, sys
from pathlib import Path

PLACES = {  # tên: (khu vực, loại, giá vé một người)
    "Hồ Xuân Hương": ("trung tâm", "thiên nhiên", 0), "Quảng trường Lâm Viên": ("trung tâm", "check-in", 0),
    "Vườn hoa thành phố": ("trung tâm", "thiên nhiên", 100_000), "Ga Đà Lạt": ("trung tâm", "kiến trúc", 50_000),
    "Dinh Bảo Đại": ("trung tâm", "kiến trúc", 60_000), "Nhà thờ Con Gà": ("trung tâm", "kiến trúc", 0),
    "Chợ đêm Đà Lạt": ("trung tâm", "ăn uống", 0), "Chùa Linh Phước": ("phía đông", "kiến trúc", 0),
    "Đồi chè Cầu Đất": ("phía đông", "thiên nhiên", 0), "Thác Datanla": ("phía nam", "thiên nhiên", 50_000),
    "Thiền viện Trúc Lâm": ("phía nam", "thiên nhiên", 0), "Hồ Tuyền Lâm": ("phía nam", "thiên nhiên", 0),
    "Núi Lang Biang": ("phía bắc", "thiên nhiên", 50_000), "Thung lũng Tình Yêu": ("phía bắc", "thiên nhiên", 250_000),
}
BUS, ROOM, FOOD, LOCAL = 280_000, 450_000, 200_000, 150_000  # người/chiều, phòng 2 người/đêm, người/ngày, nhóm/ngày

def cost(days, people):
    """days: danh sách, mỗi phần tử là danh sách địa điểm trong ngày."""
    n = len(days)
    return {"xe khứ hồi TP.HCM": BUS * 2 * people, "khách sạn": ROOM * (n - 1) * -(-people // 2), "ăn uống": FOOD * people * n,
            "đi lại tại chỗ": LOCAL * n, "vé tham quan": sum(PLACES[p][2] for d in days for p in d if p in PLACES) * people}

def problems(days, max_per_day):
    e, seen = [], set()
    for i, d in enumerate(days, 1):
        if len(d) > max_per_day: e.append(f"Ngày {i} có {len(d)} địa điểm, tối đa {max_per_day}")
        if not d: e.append(f"Ngày {i} chưa có địa điểm")
        for p in d:
            if p not in PLACES: e.append(f"Không có dữ liệu về '{p}'")
            if p in seen: e.append(f"'{p}' bị xếp hai lần")
            seen.add(p)
    return e

def run(name, a, mode):
    if name == "search_places":
        return [dict(name=k, area=v[0], type=v[1], ticket_per_person=v[2]) for k, v in PLACES.items()] if "l" in a["city"].lower() else []
    days, people = a["days"], a["people"]
    if people < 1 or not days: return dict(error="INVALID_INPUT", message="Số ngày và số người phải lớn hơn 0")
    e, items = problems(days, a["max_places_per_day"]), cost(days, people)
    total = sum(items.values()); reserve = total // 10
    status = "ĐẠT" if total + reserve <= a["budget"] else "SÁT" if total <= a["budget"] else "VƯỢT"
    if status == "VƯỢT": e.append(f"Vượt ngân sách {total - a['budget']}")
    if mode == "stuck" and days[0]: e.append(f"Ngày 1: '{days[0][0]}' đóng cửa vào ngày này")
    return dict(ok=not e, errors=e, costs=items, total=total, reserve_10_percent=reserve, budget_status=status)

TOOLS = [
    dict(name="search_places", description="Tìm địa điểm tham quan và giá vé (dữ liệu giả lập)",
         inputSchema=dict(type="object", properties=dict(city=dict(type="string")), required=["city"])),
    dict(name="check_plan", description="Kiểm tra lịch trình đi từ TP.HCM và tính chi phí cho cả nhóm bằng code",
         inputSchema=dict(type="object", required=["days", "people", "budget", "max_places_per_day"], properties=dict(
             days=dict(type="array", description="Mỗi phần tử là danh sách tên địa điểm của một ngày", items=dict(type="array", items=dict(type="string"))),
             people=dict(type="integer"), budget=dict(type="integer", description="Tổng ngân sách cả nhóm, VND"),
             max_places_per_day=dict(type="integer")))),
]

def main():
    log, mode = Path(sys.argv[1]) / "calls.jsonl", sys.argv[2]
    sys.stdin.reconfigure(encoding="utf8"); sys.stdout.reconfigure(encoding="utf8")
    for line in sys.stdin:
        m = json.loads(line)
        if "id" not in m: continue
        reply = {}
        if m["method"] == "initialize":
            reply = dict(protocolVersion=m["params"]["protocolVersion"], capabilities=dict(tools={}), serverInfo=dict(name="travel", version="1"))
        elif m["method"] == "tools/list": reply = dict(tools=TOOLS)
        elif m["method"] == "tools/call":
            name, args = m["params"]["name"], m["params"].get("arguments", {})
            try: result = dict(error="SERVICE_UNAVAILABLE", message="Dịch vụ tạm thời không phản hồi") if mode == "down" else run(name, args, mode)
            except (KeyError, TypeError, ValueError) as x: result = dict(error="INVALID_INPUT", message=str(x))
            with log.open("a", encoding="utf8") as f: f.write(json.dumps(dict(tool=name, args=args, result=result if name == "check_plan" else None), ensure_ascii=False) + "\n")
            reply = dict(content=[dict(type="text", text=json.dumps(result, ensure_ascii=False))])
        print(json.dumps(dict(jsonrpc="2.0", id=m["id"], result=reply), ensure_ascii=False), flush=True)

if __name__ == "__main__": main()
