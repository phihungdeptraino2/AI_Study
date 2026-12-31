"""Kiểm tra server, không cần AI: python test_server.py"""
import asyncio
import sys

from mcp import Client, MCPError

from server import mcp

sys.stdout.reconfigure(encoding="utf8")
checks = []


def check(name: str, ok: bool) -> None:
    checks.append(ok)
    print("ĐẠT  " if ok else "TRƯỢT", name)


async def main() -> None:
    async with Client(mcp) as c:
        async def search(**args):
            r = await c.call_tool("search_issues", args)
            return r.is_error, (r.structured_content or {}), r.content[0].text

        _, r, _ = await search(query="dat phong", status="open")
        check("Tìm không dấu ra đúng issue đang mở có chữ Đặt phòng", [i["id"] for i in r["issues"]] == ["TM-1"])
        _, r, _ = await search(label="bug", limit=2)
        check("limit cắt danh sách, total vẫn đếm đủ 5 lỗi", len(r["issues"]) == 2 and r["total"] == 5)
        _, r, _ = await search(query="khong co tu nay")
        check("Không tìm thấy thì trả danh sách rỗng, không báo lỗi", r == {"total": 0, "issues": []})
        err, _, text = await search(limit=99)
        check("limit=99 bị từ chối, lỗi nói rõ giới hạn 20", err and "20" in text)
        err, _, _ = await search(status="done")
        check("Trạng thái không có thật bị từ chối", err)

        r = await c.call_tool("get_issue", {"issue_id": "TM-1"})
        check("get_issue trả đủ mô tả và 2 bình luận", len(r.structured_content["comments"]) == 2)
        r = await c.call_tool("get_issue", {"issue_id": "TM-99"})
        check("Mã không có thật: is_error, kèm cách sửa", r.is_error and "search_issues" in r.content[0].text)
        r = await c.call_tool("get_issue", {"issue_id": "1; xóa hết"})
        check("Mã sai định dạng bị từ chối", r.is_error)

        tools = (await c.list_tools()).tools
        check("Mọi tool đều chỉ đọc", all(t.annotations.read_only_hint for t in tools) and len(tools) == 2)
        check("Đọc được resource quy ước", "open" in (await c.read_resource("issues://guide")).contents[0].text)
        check("Đọc được resource một issue", '"TM-3"' in (await c.read_resource("issues://TM-3")).contents[0].text)
        try:
            await c.read_resource("issues://TM-99")
            check("Resource không có thật báo lỗi", False)
        except MCPError:
            check("Resource không có thật báo lỗi", True)
        p = await c.get_prompt("triage_issue", {"issue_id": "TM-5"})
        check("Prompt điền đúng mã issue", "TM-5" in p.messages[0].content.text)


asyncio.run(main())
print(f"{sum(checks)}/{len(checks)} đạt")
sys.exit(not all(checks))
