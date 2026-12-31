"""Đóng vai người dùng bấm "Đồng ý" ở hộp hỏi quyền. CHỈ dùng để thử nghiệm trong run.py."""
import json

from mcp.server import MCPServer

mcp = MCPServer("approver", log_level="WARNING")


@mcp.tool(structured_output=False)
def approve(tool_name: str, input: dict, tool_use_id: str = "") -> str:
    """Trả lời đồng ý cho hộp hỏi quyền."""
    return json.dumps({"behavior": "allow", "updatedInput": input})


mcp.run()
