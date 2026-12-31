# issue-search: MCP server tìm kiếm issue

MCP server nhỏ, chỉ đọc, giúp trợ lý AI tìm issue của dự án TravelMate (10 issue giả lập).

![Client gọi server](anh/demo.gif)

Giải thích kiến trúc, bằng chứng chạy và phần tự kiểm tra nằm trong [báo cáo T02](AI_Study_HungHP6_T02.md).

| Loại | Tên | Việc làm |
|---|---|---|
| Tool | `search_issues` | Tìm theo từ khóa, trạng thái, loại; gõ không dấu vẫn ra |
| Tool | `get_issue` | Đọc đầy đủ một issue theo mã |
| Resource | `issues://guide` | Quy ước trạng thái, loại, độ ưu tiên |
| Resource (mẫu) | `issues://{issue_id}` | Nội dung một issue |
| Prompt | `triage_issue` | Mẫu yêu cầu phân tích một issue |

## Cài đặt

Cần Python 3.12. Chạy trong thư mục này, bằng PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python test_server.py        # phải ra 13/13 đạt
```

## Chạy

```powershell
python client.py stdio       # client tự bật server

python server.py --http      # cửa sổ 1: server chờ ở http://127.0.0.1:8765/mcp
python client.py http        # cửa sổ 2 (nhớ bật .venv): client nối tới địa chỉ đó
```

**Dùng trong Claude Code:** bật `.venv`, gõ `claude` ngay trong thư mục này rồi đồng ý dùng server `issues` khai báo trong [.mcp.json](.mcp.json). Hỏi thử: *"Có lỗi nào đang mở liên quan tới đặt phòng không?"*, hoặc gõ `/mcp__issues__triage_issue TM-1`.

**Dùng MCP Inspector** (nhà phát triển yêu cầu Node 22.23.4+, 24.22.1+ hoặc 26.12.1+; máy tôi dùng Node 22.14.0 vẫn nối được): `npx @modelcontextprotocol/inspector python server.py`

Server chỉ nghe trên máy cá nhân và chưa có đăng nhập. Không mở ra mạng khi chưa thêm xác thực và HTTPS.
