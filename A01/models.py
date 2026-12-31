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
    Tool vẫn do vòng lặp trong agent.py chạy. stop_reason được suy ra: có hành động là tool_use, không có là end_turn.
    Với model, tool được gọi là "hành động": thấy chữ tool thì model nhỏ hay gọi thẳng, trong khi phiên này không có tool nào để gọi.
    """

    OUTPUT = {"type": "object", "required": ["text", "actions"], "properties": {
        "text": {"type": "string", "description": "Lời nói với người dùng"},
        "actions": {"type": "array", "description": "Các hành động cần hệ thống làm ở lượt này, rỗng nếu đã xong việc",
                    "items": {"type": "object", "required": ["action", "args"], "properties": {
                        "action": {"type": "string"}, "args": {"type": "object"}}}}}}

    def __init__(self, tools: list[dict], model: str = MODEL, system: str = SYSTEM):
        self.model, self.count = model, 0
        self.misfires = 0  # số lượt model vẫn cố gọi tool trực tiếp
        names = [t["name"] for t in tools]
        self.schema = json.loads(json.dumps(self.OUTPUT))
        self.schema["properties"]["actions"]["items"]["properties"]["action"]["enum"] = names
        menu = "\n".join(f"- {t['name']}: {t['description']} args: {json.dumps(t['input_schema'], ensure_ascii=False)}" for t in tools)
        self.system = (f"{system}\n\nBạn làm việc bằng cách viết ra lượt tiếp theo của hội thoại dưới dạng JSON gồm text và actions. "
                       f"Một hệ thống khác đọc actions, thực hiện, rồi gửi kết quả cho bạn ở lượt sau. Có thể ghi nhiều hành động trong một lượt. "
                       f"Xong việc thì để actions rỗng.\nCác hành động ghi được trong actions:\n{menu}")

    @staticmethod
    def as_actions(message: dict) -> dict:
        """Đổi tool_use và tool_result trong hội thoại sang cách gọi "hành động"."""
        def block(b):
            if b["type"] == "tool_use":
                return {"id": b["id"], "action": b["name"], "args": b["input"]}
            if b["type"] == "tool_result":
                return {"id": b["tool_use_id"], "error" if b.get("is_error") else "result": b["content"]}
            return b.get("text", "")
        c = message["content"]
        return {"role": message["role"], "content": c if isinstance(c, str) else [block(b) for b in c]}

    def call(self, messages: list[dict], max_tokens: int, timeout: float) -> dict:
        cmd = ["claude", "-p", "--model", self.model, "--tools", "", "--strict-mcp-config", "--setting-sources", "", "--no-session-persistence",
               "--system-prompt", self.system, "--json-schema", json.dumps(self.schema), "--output-format", "json"]
        env = {**os.environ, "CLAUDE_CODE_MAX_OUTPUT_TOKENS": str(max_tokens)}
        try:
            r = subprocess.run(cmd, input=json.dumps([self.as_actions(m) for m in messages], ensure_ascii=False), capture_output=True, text=True,
                               encoding="utf8", timeout=timeout, env=env, cwd=tempfile.gettempdir())
        except subprocess.TimeoutExpired as e:
            raise TimeoutError from e
        data = json.loads(r.stdout) if r.stdout.startswith("{") else {}
        reply = data.get("structured_output")
        self.misfires += (data.get("num_turns") or 0) > 2  # bình thường là 2: một câu trả lời, một lần nộp JSON
        if data.get("stop_reason") in ("refusal", "max_tokens"):
            return {"stop_reason": data["stop_reason"], "content": [], "usage": data["usage"]}
        if reply is None:
            raise RuntimeError(f"Claude Code không trả về kết quả: {data.get('subtype') or r.stderr[-200:]}")
        content = [{"type": "text", "text": reply["text"]}] if reply["text"] else []
        for a in reply["actions"]:
            self.count += 1
            content.append({"type": "tool_use", "id": f"call_{self.count}", "name": a["action"], "input": a["args"]})
        return {"stop_reason": "tool_use" if reply["actions"] else "end_turn", "content": content, "usage": data["usage"], "num_turns": data.get("num_turns")}
