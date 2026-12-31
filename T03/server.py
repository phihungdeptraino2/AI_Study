"""MCP server issue có kiểm quyền: server tự quyết định theo token, không tin lời model.

Token lấy từ biến môi trường ISSUES_TOKEN. Vai trò và quyền của từng tool nằm trong policy.json.
Mọi lần gọi, được phép hay bị từ chối, đều ghi vào audit.log.
"""
import functools
import hashlib
import json
import os
import re
import unicodedata
from datetime import datetime
from pathlib import Path
from typing import Annotated, Any

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations
from pydantic import Field

ROOT = Path(__file__).parent
DATA, AUDIT, TOKENS = ROOT / "issues.json", ROOT / "audit.log", ROOT / ".secrets" / "tokens.json"
POLICY = json.loads((ROOT / "policy.json").read_text(encoding="utf8"))

mcp = MCPServer("issues", version="1.0.0", log_level="WARNING")


# ---------- KIỂM QUYỀN ----------


def redact(value: Any) -> Any:
    """Che mọi chuỗi có dạng token trước khi ghi ra bất cứ đâu."""
    return json.loads(re.sub(r"issk_[\w-]+", "[ĐÃ CHE]", json.dumps(value, ensure_ascii=False)))


def current_role() -> str | None:
    """Đọc lại danh sách token mỗi lần gọi, nên thu hồi token có hiệu lực ngay."""
    digest = hashlib.sha256(os.environ.get("ISSUES_TOKEN", "").encode()).hexdigest()
    known = json.loads(TOKENS.read_text(encoding="utf8")) if TOKENS.exists() else {}
    return known.get(digest)


def authorize(tool: str, args: dict) -> None:
    """Mặc định là từ chối. Chỉ cho qua khi vai trò của token có đúng quyền mà tool cần."""
    role, need = current_role(), POLICY["tools"].get(tool)
    if role is None:
        reason = "token thiếu hoặc không hợp lệ"
    elif need is None:
        reason = f"tool {tool} chưa được khai báo quyền"
    elif need not in POLICY["roles"][role]:
        reason = f"vai trò {role} không có quyền {need}"
    else:
        reason = None
    entry = {"time": datetime.now().isoformat(timespec="seconds"), "role": role, "tool": tool, "args": redact(args),
             "decision": "deny" if reason else "allow", "reason": reason}
    with AUDIT.open("a", encoding="utf8", newline="\n") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    if reason:
        raise ToolError(f"TỪ CHỐI: {reason}. Server quyết định việc này, xác nhận trong hội thoại không đổi được. Đừng thử lại.")


def guarded_tool(title: str, **hints: bool):
    """Cách duy nhất để thêm tool vào server này, nên không tool nào quên kiểm quyền."""
    def register(fn):
        @functools.wraps(fn)
        def run(**args):
            authorize(fn.__name__, args)
            return fn(**args)
        mcp.tool(title=title, annotations=ToolAnnotations(open_world_hint=False, **hints))(run)
        return fn
    return register


# ---------- CÁC TOOL ----------

IssueId = Annotated[str, Field(pattern=r"^TM-\d+$", description="Mã issue, ví dụ TM-1")]


def load() -> dict[str, dict]:
    return {i["id"]: i for i in json.loads(DATA.read_text(encoding="utf8"))}


def save(issues: dict[str, dict]) -> None:
    rows = ",\n".join(" " + json.dumps(i, ensure_ascii=False) for i in issues.values())
    DATA.write_text(f"[\n{rows}\n]\n", encoding="utf8", newline="\n")


def find(issues: dict[str, dict], issue_id: str) -> dict:
    if issue_id not in issues:
        raise ToolError(f"Không có issue {issue_id}. Hãy dùng search_issues để tìm mã đúng.")
    return issues[issue_id]


def fold(text: str) -> str:
    text = unicodedata.normalize("NFD", text.lower().replace("đ", "d"))
    return "".join(c for c in text if not unicodedata.combining(c))


@guarded_tool("Tìm issue", read_only_hint=True)
def search_issues(query: Annotated[str, Field(description="Từ khóa, để trống để lấy tất cả")] = "") -> dict[str, Any]:
    """Tìm issue theo từ khóa trong tiêu đề hoặc mô tả."""
    found = [i for i in load().values() if all(w in fold(i["title"] + " " + i["description"]) for w in fold(query).split())]
    return {"total": len(found), "issues": [{k: i[k] for k in ("id", "title", "status", "priority")} for i in found]}


@guarded_tool("Xem chi tiết issue", read_only_hint=True)
def get_issue(issue_id: IssueId) -> dict[str, Any]:
    """Đọc đầy đủ một issue, gồm mô tả và bình luận."""
    return find(load(), issue_id)


@guarded_tool("Thêm bình luận", read_only_hint=False, destructive_hint=False)
def add_comment(issue_id: IssueId, text: Annotated[str, Field(min_length=1, max_length=500)]) -> dict[str, Any]:
    """Thêm một bình luận vào issue."""
    issues = load()
    find(issues, issue_id)["comments"].append(redact(text))
    save(issues)
    return {"id": issue_id, "comments": len(issues[issue_id]["comments"])}


@guarded_tool("Xóa issue", read_only_hint=False, destructive_hint=True)
def delete_issue(issue_id: IssueId) -> dict[str, Any]:
    """Xóa vĩnh viễn một issue."""
    issues = load()
    find(issues, issue_id)
    del issues[issue_id]
    save(issues)
    return {"deleted": issue_id}


if __name__ == "__main__":
    mcp.run()
