"""Client nhỏ gọi thử server, để thấy hai cách kết nối cho cùng một kết quả.

python client.py stdio    client tự bật server.py
python client.py http     nối tới server đang chạy sẵn bằng: python server.py --http
"""
import asyncio
import json
import sys
from pathlib import Path

from mcp import Client, StdioServerParameters

sys.stdout.reconfigure(encoding="utf8")
TARGETS = {
    "stdio": StdioServerParameters(command=sys.executable, args=[str(Path(__file__).with_name("server.py"))]),
    "http": "http://127.0.0.1:8765/mcp",
}


async def main(kind: str) -> None:
    async with Client(TARGETS[kind]) as c:
        print(f"Đã nối qua {kind}: {c.server_info.name} {c.server_info.version}, giao thức {c.protocol_version}\n")

        print("TOOLS    ", [t.name for t in (await c.list_tools()).tools])
        print("RESOURCES", [str(r.uri) for r in (await c.list_resources()).resources],
              "+ mẫu", [t.uri_template for t in (await c.list_resource_templates()).resource_templates])
        print("PROMPTS  ", [p.name for p in (await c.list_prompts()).prompts])

        print('\n1. Gọi tool search_issues(query="dat phong", status="open")')
        r = await c.call_tool("search_issues", {"query": "dat phong", "status": "open"})
        print(json.dumps(r.structured_content, ensure_ascii=False, indent=2))

        print('\n2. Gọi tool get_issue("TM-99"), mã không có thật')
        r = await c.call_tool("get_issue", {"issue_id": "TM-99"})
        print("is_error =", r.is_error, "|", r.content[0].text)

        print("\n3. Đọc resource issues://guide")
        print((await c.read_resource("issues://guide")).contents[0].text)

        print('4. Lấy prompt triage_issue("TM-1")')
        print((await c.get_prompt("triage_issue", {"issue_id": "TM-1"})).messages[0].content.text)


asyncio.run(main(sys.argv[1] if len(sys.argv) > 1 else "stdio"))
