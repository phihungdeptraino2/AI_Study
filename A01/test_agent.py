"""Kiểm tra vòng lặp bằng model giả trả lời theo kịch bản, nên không cần mạng hay API key."""
import json
import shutil
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import anthropic

from agent import Limits, run_agent
from models import ApiModel
from tools import SCHEMAS, Tools

ROOT = Path(__file__).parent
FIXED = {
    "src/pricing.py": (ROOT / "ci_project/src/pricing.py").read_text(encoding="utf8").replace(".days + 1", ".days").replace(
        "guests // GUESTS_PER_ROOM", "-(-guests // GUESTS_PER_ROOM)"),
    "src/booking.py": (ROOT / "ci_project/src/booking.py").read_text(encoding="utf8").replace("check_out < check_in", "check_out <= check_in"),
}


def reply(stop, *content, tokens=100, **more):
    return {"stop_reason": stop, "content": list(content), "usage": {"input_tokens": tokens, "output_tokens": 0}, **more}


def use(name, **args):
    return {"type": "tool_use", "id": f"id_{name}", "name": name, "input": args}


def text(value="xong"):
    return {"type": "text", "text": value}


FIX = reply("tool_use", *[use("write_file", path=p, content=c) for p, c in FIXED.items()])
END = reply("end_turn", text())


class Script:
    """Model giả: trả lời lần lượt theo danh sách, hết danh sách thì lặp lại câu cuối."""

    def __init__(self, *replies):
        self.replies, self.seen, self.max_tokens = list(replies), [], []

    def call(self, messages, max_tokens, timeout):
        self.seen.append(json.loads(json.dumps(messages)))
        self.max_tokens.append(max_tokens)
        r = self.replies.pop(0) if len(self.replies) > 1 else self.replies[0]
        if isinstance(r, Exception):
            raise r
        return r


class Clock:
    """Đồng hồ giả: mỗi lần xem giờ thì trôi thêm một khoảng."""

    def __init__(self, step):
        self.now, self.step = 0, step

    def __call__(self):
        self.now += self.step
        return self.now


class LoopTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "project"
        shutil.copytree(ROOT / "ci_project", self.root, ignore=shutil.ignore_patterns("__pycache__"))
        self.tools = Tools(self.root)
        self.log = []

    def go(self, *replies, limits=Limits(), **kw):
        self.model = Script(*replies)
        return run_agent("sửa CI", self.model, self.tools, self.tools.gate, limits, self.log.append, **kw)

    def check(self, result, status, reason, turns):
        self.assertEqual((result.status, result.reason, result.turns), (status, reason, turns))
        self.assertTrue(result.detail)
        self.assertTrue(any(f"DỪNG status={status} reason={reason}" in line for line in self.log))  # không dừng âm thầm

    # Giới hạn

    def test_max_turns(self):
        reads = [reply("tool_use", use("read_file", path=p)) for p in ("src/pricing.py", "src/booking.py", "tests/test_booking.py", "src/__init__.py")]
        self.check(self.go(*reads, limits=Limits(max_turns=3)), "partial", "max_turns", 3)
        self.assertEqual(len(self.model.seen), 3)  # không gọi model lần thứ 4

    def test_token_budget(self):
        r = self.go(reply("tool_use", use("list_files"), tokens=600), limits=Limits(budget_tokens=1000))
        self.check(r, "partial", "budget_tokens", 2)
        self.assertEqual(r.tokens, 1200)

    def test_cache_tokens_are_counted(self):
        r = self.go({**END, "usage": {"input_tokens": 1, "output_tokens": 2, "cache_creation_input_tokens": 30, "cache_read_input_tokens": 400}},
                    limits=Limits(budget_tokens=433))
        self.check(r, "partial", "budget_tokens", 1)

    def test_deadline_between_turns(self):
        self.check(self.go(reply("tool_use", use("list_files")), limits=Limits(deadline_s=10), clock=Clock(3)), "partial", "deadline", 1)

    def test_deadline_while_waiting_for_model(self):
        self.check(self.go(TimeoutError()), "partial", "deadline", 1)

    def test_deadline_on_last_turn_is_reported_as_deadline(self):
        r = self.go(reply("tool_use", use("list_files")), limits=Limits(max_turns=1, deadline_s=10), clock=Clock(4))
        self.check(r, "partial", "deadline", 1)

    # Từng stop reason

    def test_tool_use_then_end_turn_passes_gate(self):
        self.check(self.go(FIX, END), "done", "gate_passed", 2)
        last = self.model.seen[1][-1]
        self.assertEqual(last["role"], "user")
        self.assertEqual([b["type"] for b in last["content"]], ["tool_result"] * 2)  # mọi kết quả nằm trong một tin nhắn

    def test_tool_use_without_tool_is_not_ignored(self):
        self.check(self.go(reply("tool_use", text())), "escalated", "bad_response", 1)

    def test_end_turn_is_not_trusted(self):
        self.check(self.go(END), "escalated", "gate_failed", 2)  # báo xong 2 lần mà không sửa gì
        self.assertIn("Chưa xong", self.model.seen[1][-1]["content"])

    def test_gate_failure_can_be_recovered(self):
        self.check(self.go(END, FIX, END), "done", "gate_passed", 3)

    def test_gate_retries_are_limited(self):
        edits = [reply("tool_use", use("write_file", path="src/extra.py", content=f"x = {i}\n")) for i in range(3)]
        self.check(self.go(edits[0], END, edits[1], END, edits[2], END), "escalated", "gate_failed", 6)

    def test_max_tokens_never_runs_cut_off_tool(self):
        cut = reply("max_tokens", use("write_file", path="src/pricing.py", content="def count_ni"))
        self.check(self.go(cut, FIX, END), "done", "gate_passed", 3)
        self.assertEqual(self.model.max_tokens, [8000, 16000, 16000])
        self.assertEqual(len(self.model.seen[1]), 1)  # câu bị cắt không nằm trong hội thoại

    def test_max_tokens_twice_stops(self):
        self.check(self.go(reply("max_tokens")), "partial", "max_tokens", 2)

    def test_pause_turn_continues_with_same_content(self):
        self.check(self.go(reply("pause_turn", text("đang làm dở")), FIX, END), "done", "gate_passed", 3)
        self.assertEqual(self.model.seen[1][-1], {"role": "assistant", "content": [text("đang làm dở")]})

    def test_pause_turn_counts_as_turn(self):
        self.check(self.go(reply("pause_turn", text()), limits=Limits(max_turns=4)), "partial", "max_turns", 4)

    def test_refusal_goes_to_human_without_retry(self):
        r = self.go(reply("refusal", stop_details={"category": "cyber"}))
        self.check(r, "escalated", "refusal", 1)
        self.assertIn("cyber", r.detail)

    def test_schema_failure_retries_once(self):
        bad = reply("schema_enforcement_failed", use("write_file", path="src/pricing.py", content="hỏng"))
        self.check(self.go(bad, FIX, END), "done", "gate_passed", 3)
        self.check(self.go(bad), "partial", "schema_enforcement_failed", 2)

    def test_other_stop_reasons(self):
        for stop, status, reason in [("model_context_window_exceeded", "partial", "context_full"), ("stop_sequence", "escalated", "stop_sequence"),
                                     ("ly_do_moi", "escalated", "unknown_stop_reason"), (None, "escalated", "unknown_stop_reason")]:
            with self.subTest(stop):
                self.check(self.go(reply(stop)), status, reason, 1)

    def test_model_error_is_reported(self):
        r = self.go(RuntimeError("mất mạng"))
        self.check(r, "escalated", "model_error", 1)
        self.assertIn("mất mạng", r.detail)

    # Lặp và lỗi tool

    def test_same_call_three_times_stops(self):
        self.check(self.go(reply("tool_use", use("read_file", path="src/pricing.py"))), "partial", "loop_detected", 3)

    def test_back_and_forth_edits_stop(self):
        a, b = [reply("tool_use", use("write_file", path="src/extra.py", content=c)) for c in ("x = 1\n", "x = 2\n")]
        self.assertEqual(self.go(a, b, a, b, a, b, a, b).reason, "loop_detected")

    def test_rerunning_tests_after_edits_is_not_a_loop(self):
        steps = []
        for i in range(4):
            steps += [reply("tool_use", use("write_file", path="src/extra.py", content=f"x = {i}\n")), reply("tool_use", use("run_tests"))]
        self.check(self.go(*steps, FIX, END), "done", "gate_passed", 10)

    def test_tool_gets_two_retries(self):
        bad = [reply("tool_use", use("read_file", path=f"src/khong_co_{i}.py")) for i in range(3)]
        self.check(self.go(*bad), "partial", "tool_failing", 3)
        self.assertIs(self.model.seen[1][-1]["content"][0]["is_error"], True)
        self.check(self.go(*bad[:2], FIX, END), "done", "gate_passed", 4)

    # Tool và cổng kiểm tra

    def test_tools_reject_bad_calls(self):
        for name, args in [("delete_all", {}), ("read_file", {}), ("read_file", {"path": 1}), ("list_files", {"x": "y"}), ("read_file", {"path": "../../secret"}),
                           ("write_file", {"path": "tests/test_booking.py", "content": ""}), ("write_file", {"path": "src/../tests/a.py", "content": ""}),
                           ("write_file", {"path": "../a.py", "content": ""}), ("write_file", {"path": "src/a.txt", "content": ""}), ("read_file", "abc")]:
            with self.subTest(name=name, args=args):
                before = self.tools.state()
                self.assertTrue(self.tools.run(name, args, 10)[1])
                self.assertEqual(self.tools.state(), before)

    def test_gate_is_not_fooled(self):
        for trick in ("import os\nos._exit(0)\n", "from pathlib import Path\nPath('tests/test_booking.py').write_text('')\n"):
            with self.subTest(trick):
                self.tools.run("write_file", {"path": "src/__init__.py", "content": trick}, 10)
                self.assertFalse(self.tools.gate(30)[0])

    def test_endless_test_is_killed(self):
        self.tools.run("write_file", {"path": "src/__init__.py", "content": "while True: pass\n"}, 10)
        self.assertEqual(self.tools.gate(1), (False, "Test chạy quá lâu, đã bị dừng"))


class ApiModelTest(unittest.TestCase):
    """Chạy SDK thật với một máy chủ giả trên máy này: kiểm tra đúng những gì được gửi đi."""

    def serve(self, *answers):
        requests, answers = [], list(answers)

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                requests.append(json.loads(self.rfile.read(int(self.headers["content-length"]))))
                status, body = answers.pop(0)
                data = json.dumps(body).encode()
                self.send_response(status)
                self.send_header("content-type", "application/json")
                self.send_header("content-length", str(len(data)))
                self.send_header("retry-after-ms", "1")
                self.end_headers()
                self.wfile.write(data)

            def log_message(self, *args):
                pass

        server = HTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        client = anthropic.Anthropic(api_key="gia-lap", base_url=f"http://127.0.0.1:{server.server_port}")
        return ApiModel(SCHEMAS, client=client), requests

    def message(self, stop, *content):
        return 200, {"id": "msg_1", "type": "message", "role": "assistant", "model": "claude-opus-5-6", "stop_sequence": None, **reply(stop, *content)}

    def test_full_run_through_sdk(self):
        busy = (529, {"type": "error", "error": {"type": "overloaded_error", "message": "quá tải"}})
        thinking = {"type": "thinking", "thinking": "", "signature": "chu-ky"}
        model, requests = self.serve(busy, self.message("tool_use", thinking, *FIX["content"]), self.message("end_turn", text()))
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "project"
            shutil.copytree(ROOT / "ci_project", root)
            tools = Tools(root)
            r = run_agent("sửa CI", model, tools, tools.gate, log=lambda line: None)
        self.assertEqual((r.status, r.turns, len(requests)), ("done", 2, 3))  # 1 lần quá tải do SDK tự thử lại, không tính là lượt
        self.assertEqual(requests[0]["model"], "claude-opus-5-6")
        self.assertEqual(requests[2]["messages"][1]["content"][0], thinking)  # khối suy nghĩ được gửi lại nguyên vẹn

    def test_bad_request_is_not_retried(self):
        model, requests = self.serve((400, {"type": "error", "error": {"type": "invalid_request_error", "message": "sai"}}))
        r = run_agent("x", model, None, None, log=lambda line: None)
        self.assertEqual((r.status, r.reason, len(requests)), ("escalated", "model_error", 1))


if __name__ == "__main__":
    unittest.main()
