"""Hai cách gọi Claude cho vòng lặp trong agent.py. Cả hai trả về cùng một dạng dữ liệu."""
import json
import os
import subprocess
import tempfile

MODEL = "claude-opus-5-6"
SYSTEM = (
    "Bạn là agent sửa lỗi CI cho một dự án Python. Đọc lỗi, tìm nguyên nhân trong src/, sửa, rồi chạy test để kiểm chứng.\n"
    "Test là chuẩn đúng, không được sửa test. Chỉ sửa phần cần thiết.\n"
    "Chỉ báo xong khi đã thấy CI xanh. Nếu không thể sửa được thì nói rõ vì sao, không nói là đã xong.\n"
    "Trả lời ngắn gọn bằng tiếng Việt."
)


class ApiModel:
    """Gọi thẳng Claude Messages API. Cần ANTHROPIC_API_KEY hoặc đăng nhập bằng `ant auth login`."""

    RETRIES = 3  # SDK tự thử lại lỗi tạm thời (429, 5xx, mất mạng), chờ lâu dần

    def __init__(self, tools: list[dict], model: str = MODEL, client=None, system: str = SYSTEM):
        import anthropic
        self.sdk, self.tools, self.model, self.system = anthropic, tools, model, system
        self.client = client or anthropic.Anthropic()

    def call(self, messages: list[dict], max_tokens: int, timeout: float) -> dict:
        # Chia thời gian còn lại cho mọi lần thử, để thử lại cũng không vượt hạn chót
        client = self.client.with_options(timeout=max(1, timeout / (self.RETRIES + 1)), max_retries=self.RETRIES)
        try:
            reply = client.messages.create(model=self.model, max_tokens=max_tokens, system=self.system, tools=self.tools,
                                           messages=messages, output_config={"effort": "medium"})
        except self.sdk.APITimeoutError as e:
            raise TimeoutError from e
        return reply.to_dict()


class ClaudeCodeModel:
    """Dùng Claude Code làm bộ não khi không có API key.

    Mỗi lần gọi là một phiên mới, không có tool nào, chỉ được trả về MỘT lượt dạng JSON.
    Tool vẫn do vòng lặp trong agent.py chạy. stop_reason được suy ra: có lời gọi tool là tool_use, không có là end_turn.
    """

    OUTPUT = {"type": "object", "required": ["text", "tool_calls"], "properties": {
        "text": {"type": "string"},
        "tool_calls": {"type": "array", "items": {"type": "object", "required": ["name", "input"], "properties": {
            "name": {"type": "string"}, "input": {"type": "object"}}}}}}

    def __init__(self, tools: list[dict], model: str = MODEL, system: str = SYSTEM):
        self.model, self.count = model, 0
        self.system = (f"{system}\n\nBạn nhận hội thoại dạng JSON và trả về lượt tiếp theo của mình. Muốn dùng tool thì điền tool_calls, "
                       f"có thể gọi nhiều tool cùng lúc. Xong việc thì để tool_calls rỗng.\nCác tool:\n{json.dumps(tools, ensure_ascii=False)}")

    def call(self, messages: list[dict], max_tokens: int, timeout: float) -> dict:
        cmd = ["claude", "-p", "--model", self.model, "--tools", "", "--strict-mcp-config", "--setting-sources", "", "--no-session-persistence",
               "--system-prompt", self.system, "--json-schema", json.dumps(self.OUTPUT), "--output-format", "json"]
        env = {**os.environ, "CLAUDE_CODE_MAX_OUTPUT_TOKENS": str(max_tokens)}
        try:
            r = subprocess.run(cmd, input=json.dumps(messages, ensure_ascii=False), capture_output=True, text=True, encoding="utf8",
                               timeout=timeout, env=env, cwd=tempfile.gettempdir())
        except subprocess.TimeoutExpired as e:
            raise TimeoutError from e
        data = json.loads(r.stdout) if r.stdout.startswith("{") else {}
        reply = data.get("structured_output")
        if data.get("stop_reason") in ("refusal", "max_tokens"):
            return {"stop_reason": data["stop_reason"], "content": [], "usage": data["usage"]}
        if reply is None:
            raise RuntimeError(f"Claude Code không trả về kết quả: {data.get('subtype') or r.stderr[-200:]}")
        content = [{"type": "text", "text": reply["text"]}] if reply["text"] else []
        for c in reply["tool_calls"]:
            self.count += 1
            content.append({"type": "tool_use", "id": f"call_{self.count}", "name": c["name"], "input": c["input"]})
        return {"stop_reason": "tool_use" if reply["tool_calls"] else "end_turn", "content": content, "usage": data["usage"]}
