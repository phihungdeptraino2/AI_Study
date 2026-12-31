"""MCP server tìm kiếm issue của dự án TravelMate (dữ liệu giả lập, chỉ đọc).

python server.py          chạy qua stdio: client tự bật server này trên cùng máy
python server.py --http   chạy qua Streamable HTTP tại http://127.0.0.1:8765/mcp
"""
import json
import sys
import unicodedata
from pathlib import Path
from typing import Annotated, Literal, TypedDict

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ResourceNotFoundError, ToolError
from mcp.types import ToolAnnotations
from pydantic import Field

Status = Literal["open", "in_progress", "closed"]
Label = Literal["bug", "feature", "docs", "performance"]


# Khai báo kiểu trả về, để client nhận được dữ liệu có cấu trúc kèm schema
class IssueSummary(TypedDict):
    id: str
    title: str
    status: Status
    label: Label
    priority: Literal["high", "medium", "low"]


class Issue(IssueSummary):
    created: str
    description: str
    comments: list[str]


class SearchResult(TypedDict):
    total: int
    issues: list[IssueSummary]


ISSUES: dict[str, Issue] = {i["id"]: i for i in json.loads(Path(__file__).with_name("issues.json").read_text(encoding="utf8"))}
READ_ONLY = ToolAnnotations(read_only_hint=True, open_world_hint=False)

mcp = MCPServer(
    "issue-search",
    version="1.0.0",
    instructions="Tìm issue của dự án TravelMate. Dùng search_issues để có mã, rồi get_issue để đọc chi tiết.",
    log_level="WARNING",
)


def fold(text: str) -> str:
    """Bỏ dấu và viết thường, để "dat phong" tìm được "Đặt phòng"."""
    text = unicodedata.normalize("NFD", text.lower().replace("đ", "d"))
    return "".join(c for c in text if not unicodedata.combining(c))


# ---------- TOOLS: model tự quyết định khi nào gọi ----------


@mcp.tool(title="Tìm issue", annotations=READ_ONLY)
def search_issues(
    query: Annotated[str, Field(description="Từ khóa trong tiêu đề hoặc mô tả, có dấu hay không đều được. Để trống nếu chỉ lọc")] = "",
    status: Annotated[Status | None, Field(description="Lọc theo trạng thái")] = None,
    label: Annotated[Label | None, Field(description="Lọc theo loại")] = None,
    limit: Annotated[int, Field(ge=1, le=20, description="Số issue tối đa trả về")] = 5,
) -> SearchResult:
    """Tìm issue theo từ khóa, trạng thái hoặc loại. Trả về danh sách rút gọn; muốn đọc mô tả và bình luận thì gọi get_issue."""
    words = fold(query).split()
    found = [
        i for i in ISSUES.values()
        if all(w in fold(i["title"] + " " + i["description"]) for w in words)
        and status in (None, i["status"])
        and label in (None, i["label"])
    ]
    short = [{k: i[k] for k in ("id", "title", "status", "label", "priority")} for i in found[:limit]]
    return {"total": len(found), "issues": short}


@mcp.tool(title="Xem chi tiết issue", annotations=READ_ONLY)
def get_issue(
    issue_id: Annotated[str, Field(pattern=r"^TM-\d+$", description="Mã issue, ví dụ TM-1. Lấy từ search_issues, không tự đoán")],
) -> Issue:
    """Đọc đầy đủ một issue đã biết mã: mô tả, độ ưu tiên và bình luận."""
    if issue_id not in ISSUES:
        # Lỗi này quay về cho model dưới dạng isError, kèm cách sửa
        raise ToolError(f"Không có issue {issue_id}. Hãy dùng search_issues để tìm mã đúng.")
    return ISSUES[issue_id]


# ---------- RESOURCES: ứng dụng chọn để đưa vào ngữ cảnh ----------


@mcp.resource("issues://guide", title="Quy ước issue", mime_type="text/markdown")
def guide() -> str:
    """Ý nghĩa của trạng thái, loại và độ ưu tiên."""
    return (
        "# Quy ước issue\n\n"
        "- **Trạng thái:** open (chưa làm), in_progress (đang làm), closed (đã xong)\n"
        "- **Loại:** bug (lỗi), feature (tính năng mới), docs (tài liệu), performance (tốc độ)\n"
        "- **Ưu tiên:** high (ảnh hưởng tiền hoặc dữ liệu), medium (gây khó chịu), low (làm sau cũng được)\n"
    )


@mcp.resource("issues://{issue_id}", title="Một issue", mime_type="application/json")
def issue_resource(issue_id: str) -> Issue:
    """Nội dung một issue, ví dụ issues://TM-1."""
    if issue_id not in ISSUES:
        raise ResourceNotFoundError(f"Không có issue {issue_id}")
    return ISSUES[issue_id]


# ---------- PROMPTS: người dùng chọn từ menu ----------


@mcp.prompt(title="Phân tích issue")
def triage_issue(issue_id: Annotated[str, Field(description="Mã issue, ví dụ TM-1")]) -> str:
    """Mẫu câu yêu cầu phân tích một issue."""
    return (
        f"Đọc issue {issue_id} bằng get_issue rồi trả lời ngắn gọn bằng tiếng Việt:\n"
        "1. Vấn đề là gì, ai bị ảnh hưởng?\n"
        "2. Độ ưu tiên hiện tại có hợp lý không, vì sao?\n"
        "3. Có issue nào liên quan không? Dùng search_issues để kiểm tra.\n"
        "4. Đề xuất 3 test case.\n"
        "Chỉ dựa vào nội dung issue, thiếu thông tin thì nói là thiếu."
    )


if __name__ == "__main__":
    if "--http" in sys.argv:
        # Chỉ nghe trên máy này. Muốn đưa lên mạng thì phải thêm đăng nhập và HTTPS trước.
        mcp.run(transport="streamable-http", host="127.0.0.1", port=8765)
    else:
        mcp.run()
