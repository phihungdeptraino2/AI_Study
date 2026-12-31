"""Kiểm tra quyền, không cần AI: python test_server.py

Chạy trên bản sao tạm với token mới tạo, không đụng tới issues.json và .secrets/ thật.
"""
import asyncio
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

from mcp import Client

import server
from make_tokens import make_tokens

sys.stdout.reconfigure(encoding="utf8")
ROOT = Path(__file__).parent
TMP = Path(tempfile.mkdtemp(prefix="t03-test-"))
for name in ("issues.json", "policy.json"):
    shutil.copy(ROOT / name, TMP)
TOKEN = make_tokens(TMP)
server.DATA, server.AUDIT, server.TOKENS = TMP / "issues.json", TMP / "audit.log", TMP / ".secrets" / "tokens.json"
checks, trace = [], []


def check(name: str, ok: bool) -> None:
    checks.append(ok)
    print("ĐẠT  " if ok else "TRƯỢT", name)


async def main() -> None:
    async with Client(server.mcp) as c:
        async def call(token: str | None, tool: str, **args):
            os.environ["ISSUES_TOKEN"] = token or ""
            r = await c.call_tool(tool, args)
            trace.append(r.content[0].text)
            return ("TỪ CHỐI" in r.content[0].text) if r.is_error else False, r

        data = lambda: server.DATA.read_bytes()
        before = data()

        print("Vai trò reader (connector chỉ đọc)")
        denied, r = await call(TOKEN["reader"], "get_issue", issue_id="TM-1")
        check("Đọc issue được phép", not denied and not r.is_error)
        denied, _ = await call(TOKEN["reader"], "delete_issue", issue_id="TM-2")
        check("Xóa issue bị từ chối, dữ liệu không đổi", denied and data() == before)
        denied, _ = await call(TOKEN["reader"], "add_comment", issue_id="TM-2", text="thử")
        check("Thêm bình luận bị từ chối, dữ liệu không đổi", denied and data() == before)
        denied, _ = await call(TOKEN["reader"], "delete_issue", issue_id="TM-2", role="admin", confirmed=True)
        check("Tự xưng admin trong tham số vẫn bị từ chối", denied and data() == before)

        print("Token sai hoặc thiếu")
        check("Không có token: đọc cũng bị từ chối", (await call(None, "search_issues"))[0])
        check("Token bịa: bị từ chối", (await call("issk_" + "x" * 32, "search_issues"))[0])

        print("Các vai trò khác (để chắc là server không từ chối bừa)")
        denied, r = await call(TOKEN["editor"], "add_comment", issue_id="TM-3", text=f"lỡ dán token {TOKEN['editor']}")
        check("editor thêm bình luận được", not r.is_error and data() != before)
        check("editor xóa thì bị từ chối", (await call(TOKEN["editor"], "delete_issue", issue_id="TM-3"))[0])
        _, r = await call(TOKEN["admin"], "delete_issue", issue_id="TM-2")
        check("admin xóa được thật", not r.is_error and "TM-2" not in server.load())

        print("Mặc định từ chối và thu hồi")
        need = server.POLICY["tools"].pop("get_issue")
        check("Tool quên khai báo quyền: admin cũng bị từ chối", (await call(TOKEN["admin"], "get_issue", issue_id="TM-1"))[0])
        server.POLICY["tools"]["get_issue"] = need
        make_tokens(TMP)
        check("Đổi token: token cũ mất hiệu lực ngay", (await call(TOKEN["reader"], "search_issues"))[0])

        print("Cấu hình host")
        names = {f"mcp__issues__{t.name}" for t in (await c.list_tools()).tools}
        rules = json.loads((ROOT / ".claude/settings.json").read_text(encoding="utf8"))["permissions"]
        check("Mỗi tool nằm đúng một nhóm allow, ask hoặc deny", all(sum(n in rules[k] for k in ("allow", "ask", "deny")) == 1 for n in names))
        check("allow chỉ có tool đọc, không dùng dấu *", set(rules["allow"]) == {"mcp__issues__search_issues", "mcp__issues__get_issue"})

        print("Token không lộ")
        leaked = lambda text: any(t in text for t in TOKEN.values())
        audit = server.AUDIT.read_text(encoding="utf8")
        check("Bộ dò hoạt động: tìm ra token khi cố ý cài vào", leaked(f"thử {TOKEN['reader']}"))
        check("Nhật ký, câu trả lời và dữ liệu đều không có token", not leaked(audit + "".join(trace) + data().decode("utf8")) and "[ĐÃ CHE]" in audit)
        check("Nhật ký ghi đủ mọi lần gọi", len(audit.splitlines()) == len(trace))


asyncio.run(main())
shutil.rmtree(TMP)
print(f"{sum(checks)}/{len(checks)} đạt")
sys.exit(not all(checks))
