"""Kiểm tra việc lưu kế hoạch và chạy tiếp, bằng model giả nên không cần mạng hay API key."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import planner
from planner import Job, PlanTools, StateError

ROOT = Path(__file__).resolve().parent
GOAL = {"goal": "Đổi A và B", "constraints": ["Giữ nguyên hành vi"], "max_files_per_step": 2, "final_check": {"pattern": "OLD", "only_in": "src/common.py"}}
STEPS = [{"title": f"Bước cho {n}", "files": [f"src/{n}.py"], "details": f"đổi {n}"} for n in ("a", "b", "c")]


class Killed(BaseException):
    """Giả lập tiến trình chết. Không phải Exception nên không đoạn code nào bắt và xử lý được."""


def reply(stop, *content, tokens=100):
    return {"stop_reason": stop, "content": list(content), "usage": {"input_tokens": tokens, "output_tokens": 0}}


def use(name, **args):
    return reply("tool_use", {"type": "tool_use", "id": "1", "name": name, "input": args})


def end(note):
    return reply("end_turn", {"type": "text", "text": note})


def write(n, value="NEW"):
    return use("write_file", path=f"src/{n}.py", content=f"{n} = '{value}'\n")


PLAN = [use("save_plan", steps=STEPS), end("đã lập")]


def do(n):
    return [write(n), end(f"ghi chú {n}")]


class ResumeTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(tmp.cleanup)
        self.source, self.folder = Path(tmp.name) / "source", Path(tmp.name) / "run"
        for d in ("src", "tests"):
            (self.source / d).mkdir(parents=True)
            (self.source / d / "__init__.py").write_text("")
        for n in "abc":
            (self.source / "src" / f"{n}.py").write_text(f"{n} = 'OLD'\n")
        (self.source / "tests" / "test_all.py").write_text(
            "import unittest\nfrom src import a, b, c\n\nclass T(unittest.TestCase):\n    def test(self):\n        self.assertTrue(a.a and b.b and c.c)\n")

    def session(self, *script):
        """Một phiên là một Job hoàn toàn mới: mọi thứ nó biết đều phải đọc từ file."""
        self.tasks, replies = [], list(script)

        class Model:
            def call(_, messages, max_tokens, timeout):
                if len(messages) == 1:
                    self.tasks.append(messages[0]["content"])
                r = replies.pop(0)
                if isinstance(r, BaseException):
                    raise r
                return r

        self.left = replies
        self.job = Job(self.folder, lambda tools, system: Model(), lambda line: None)
        return self.job.run(self.source, GOAL)

    def state(self):
        return json.loads((self.folder / "state.json").read_text(encoding="utf8"))

    def code(self, n):
        return (self.folder / "project" / "src" / f"{n}.py").read_text()

    def commits(self):
        return self.job.git("log", "--reverse", "--format=%s").split("\n")

    def test_plan_and_progress_are_in_files(self):
        self.assertEqual(self.session(*PLAN, *do("a"), *do("b"), *do("c")), "done")
        s = self.state()
        self.assertEqual([x["status"] for x in s["steps"]], ["done"] * 3)
        self.assertEqual((s["tokens"], s["sessions"]), (800, 1))
        plan = (self.folder / "PLAN.md").read_text(encoding="utf8")
        self.assertIn("3/3 bước", plan)
        self.assertIn("ghi chú b", plan)
        self.assertIn("ghi chú a", self.tasks[2])  # bước sau biết bước trước đã làm gì
        self.assertEqual(len(self.commits()), 4)

    def test_killed_in_the_middle_of_a_step(self):
        with self.assertRaises(Killed):
            self.session(*PLAN, *do("a"), write("b", "half"), Killed())
        self.assertEqual([x["status"] for x in self.state()["steps"]], ["done", "doing", "todo"])
        self.assertIn("half", self.code("b"))
        self.assertEqual(self.session(*do("b"), *do("c")), "done")  # không có câu trả lời nào cho kế hoạch hay bước 1
        self.assertEqual((self.code("a"), self.code("b")), ("a = 'NEW'\n", "b = 'NEW'\n"))
        self.assertIn("half", (self.folder / "do_dang_phien_1.diff").read_text(encoding="utf8"))  # phần làm dở không bị mất
        self.assertEqual(self.commits(), ["Bắt đầu", "Bước 1: Bước cho a", "Bước 2: Bước cho b", "Bước 3: Bước cho c"])
        self.assertEqual((self.state()["steps"][1]["attempts"], self.state()["tokens"], self.state()["sessions"]), (2, 900, 2))

    def test_killed_while_planning(self):
        with self.assertRaises(Killed):
            self.session(use("list_files"), Killed())
        self.assertEqual(self.session(*PLAN, *do("a"), *do("b"), *do("c")), "done")

    def test_killed_between_commit_and_saving_state(self):
        real = Job.save

        def save(job):
            if job.state["steps"] and job.state["steps"][1]["status"] == "done":
                raise Killed()
            real(job)

        with mock.patch.object(Job, "save", save), self.assertRaises(Killed):
            self.session(*PLAN, *do("a"), *do("b"))
        self.assertEqual(self.session(*do("b"), *do("c")), "done")
        self.assertEqual(len(self.commits()), 4)  # bước 2 không bị commit hai lần

    def test_killed_while_writing_state_file(self):
        with self.assertRaises(Killed):
            self.session(*PLAN, *do("a"), Killed())
        before = self.state()
        with mock.patch.object(planner.os, "replace", side_effect=Killed()), self.assertRaises(Killed):
            self.session()
        self.assertEqual(self.state(), before)  # file cũ còn nguyên
        (self.folder / "project/.git/index.lock").write_text("")  # và git bị tắt ngang
        self.assertEqual(self.session(*do("b"), *do("c")), "done")

    def test_broken_state_is_reported(self):
        self.session(*PLAN, *do("a"), RuntimeError("mất mạng"))
        for bad in ("{", "[]", "{}", json.dumps({**self.state(), "steps": [{}]})):
            with self.subTest(bad[:10]):
                (self.folder / "state.json").write_text(bad)
                with self.assertRaisesRegex(StateError, "bị hỏng"):
                    self.session()

    def test_network_error_stops_then_resumes(self):
        self.assertEqual(self.session(*PLAN, *do("a"), RuntimeError("mất mạng")), "stopped")
        self.assertIn("mất mạng", (self.folder / "PLAN.md").read_text(encoding="utf8"))
        self.assertEqual(self.session(*do("b"), *do("c")), "done")

    def test_step_that_keeps_failing_goes_to_human(self):
        self.session(*PLAN, *do("a"), RuntimeError())
        self.session(RuntimeError())
        self.session(RuntimeError())
        self.assertEqual(self.session(*do("b")), "needs_human")
        self.assertEqual((self.state()["steps"][1]["status"], len(self.left)), ("blocked", 2))  # không gọi model thêm

    def test_token_budget_is_shared_by_all_sessions(self):
        with mock.patch.object(planner, "TOTAL_TOKENS", 450):
            with self.assertRaises(Killed):
                self.session(*PLAN, *do("a"), Killed())  # đã dùng 400
            self.assertEqual(self.session(write("b"), end("x")), "stopped")
        self.assertIn("budget_tokens", self.state()["steps"][1]["last_error"])
        self.assertEqual(len(self.left), 1)  # chỉ thêm được đúng 1 lượt

    def test_finished_job_does_nothing(self):
        self.session(*PLAN, *do("a"), *do("b"), *do("c"))
        self.assertEqual(self.session(), "done")
        self.assertEqual(self.tasks, [])

    def test_all_steps_done_is_not_enough(self):
        self.assertEqual(self.session(*PLAN, *do("a"), *do("b"), write("c", "OLD2"), end("x")), "needs_human")
        self.assertIn("src/c.py:1", self.state()["stop_reason"])

    def test_step_cannot_touch_other_files(self):
        self.assertEqual(self.session(*PLAN, write("b"), *do("a"), *do("b"), *do("c")), "done")
        self.assertIn("Từ chối", (self.folder / "log.txt").read_text(encoding="utf8"))
        self.assertEqual(self.job.git("show", "--name-only", "--format=", "HEAD~2"), "src/a.py")

    def test_step_must_change_its_files(self):
        self.assertEqual(self.session(*PLAN, end("xong rồi"), *do("a"), *do("b"), *do("c")), "done")
        self.assertIn("chưa đổi", (self.folder / "log.txt").read_text(encoding="utf8"))

    def test_two_processes_cannot_run_together(self):
        self.folder.mkdir()
        with open(self.folder / ".lock", "a") as f:
            planner.lock(f)
            with self.assertRaisesRegex(StateError, "tiến trình khác"):
                self.session()
        self.assertEqual(self.session(*PLAN, *do("a"), *do("b"), *do("c")), "done")

    def test_bad_plans_are_rejected(self):
        tools, ok = PlanTools(self.source, 2), STEPS[0]
        for steps in ([], [ok] * 9, "x", [{}], [{**ok, "title": " "}], [{**ok, "files": []}], [{**ok, "files": ["src/a.py", "src/b.py", "src/c.py"]}],
                      [{**ok, "files": ["tests/test_all.py"]}], [{**ok, "files": ["src/../x.py"]}], [{**ok, "files": [1]}]):
            with self.subTest(steps):
                self.assertTrue(tools.run("save_plan", {"steps": steps}, 1)[1])
                self.assertFalse(tools.gate(1)[0])
        self.assertTrue(tools.run("write_file", {"path": "src/a.py", "content": ""}, 1)[1])
        self.assertFalse(tools.run("save_plan", {"steps": [ok]}, 1)[1])


if __name__ == "__main__":
    unittest.main()
