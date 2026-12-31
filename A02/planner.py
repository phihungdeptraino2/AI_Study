"""Agent làm việc nhiều bước, giữ kế hoạch và tiến độ trong file để dừng lúc nào cũng chạy tiếp được.

Thư mục làm việc gồm:
  state.json  trạng thái đầy đủ, máy đọc để chạy tiếp
  PLAN.md     cùng nội dung đó, viết cho người đọc
  log.txt     nhật ký của mọi phiên
  project/    code đang sửa, là một repo git riêng, mỗi bước xong là một commit
"""
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent / "A01"))
from agent import Limits, run_agent, short  # noqa: E402  vòng lặp của bài A01
from tools import SCHEMAS, Tools, schema  # noqa: E402

MAX_STEPS = 8
MAX_ATTEMPTS = 3        # một bước được bắt đầu tối đa 3 lần, tính cả các lần bị tắt ngang
TOTAL_TOKENS = 300_000  # cho cả công việc, cộng dồn qua mọi phiên
STEP_LIMITS = {"max_turns": 12, "deadline_s": 300}

PLAN_SYSTEM = ("Bạn lập kế hoạch refactor cho một dự án Python. Đọc code trước, rồi gọi save_plan. Bạn chưa sửa gì ở giai đoạn này.\n"
               "Mỗi bước phải nhỏ, làm xong riêng được và test vẫn xanh. Trả lời ngắn gọn bằng tiếng Việt.")
STEP_SYSTEM = ("Bạn refactor một dự án Python, mỗi lần chỉ làm đúng MỘT bước của kế hoạch. Không làm trước bước sau.\n"
               "Đọc file trước khi sửa, giữ nguyên hành vi, chạy test trước khi báo xong.\n"
               "Khi xong, trả lời 1 đến 2 câu tiếng Việt: đã làm gì, và điều bước sau cần biết (ví dụ tên hàm).")

STEP_ITEM = {"type": "object", "additionalProperties": False, "required": ["title", "files", "details"], "properties": {
    "title": {"type": "string", "description": "Tên ngắn của bước"},
    "files": {"type": "array", "items": {"type": "string"}, "description": "Các file sẽ tạo hoặc sửa, ví dụ src/hotels.py"},
    "details": {"type": "string", "description": "Cần làm gì, đủ rõ để người khác làm được"}}}
SAVE_PLAN = schema("save_plan", "Lưu kế hoạch. Gọi lại thì ghi đè kế hoạch cũ.", {"steps": {"type": "array", "items": STEP_ITEM}})


if os.name == "nt":
    import msvcrt

    def lock(f):
        f.seek(0)
        msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
else:
    import fcntl

    def lock(f):
        fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)


class StateError(Exception):
    pass


def write_atomic(path: Path, text: str) -> None:
    """Ghi ra file tạm rồi đổi tên, nên bị tắt giữa chừng cũng không làm hỏng file cũ."""
    tmp = path.with_suffix(path.suffix + ".tmp")
    with open(tmp, "w", encoding="utf8", newline="\n") as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


class PlanTools(Tools):
    """Giai đoạn lập kế hoạch: chỉ đọc, và nộp kế hoạch."""

    SCHEMAS = [s for s in SCHEMAS if s["name"] in ("list_files", "read_file")] + [SAVE_PLAN]

    def __init__(self, root: Path, max_files: int):
        super().__init__(root)
        self.max_files, self.steps = max_files, None

    def run(self, name, args, timeout):
        if name == "save_plan":
            error = self.problem(args.get("steps") if isinstance(args, dict) else None)
            if error:
                return f"Kế hoạch chưa hợp lệ: {error}", True
            self.steps = args["steps"]
            return f"Đã nhận kế hoạch {len(self.steps)} bước", False
        if name not in ("list_files", "read_file"):
            return "Giai đoạn này chỉ được đọc và gọi save_plan", True
        return super().run(name, args, timeout)

    def problem(self, steps) -> str | None:
        if not isinstance(steps, list) or not 1 <= len(steps) <= MAX_STEPS:
            return f"cần từ 1 đến {MAX_STEPS} bước"
        for i, s in enumerate(steps, 1):
            if not isinstance(s, dict) or not all(isinstance(s.get(k), str) and s[k].strip() for k in ("title", "details")):
                return f"bước {i} thiếu title hoặc details"
            files = s.get("files")
            if not isinstance(files, list) or not 1 <= len(files) <= self.max_files:
                return f"bước {i} phải sửa từ 1 đến {self.max_files} file"
            if not all(isinstance(f, str) and re.fullmatch(r"src/\w+\.py", f) for f in files):
                return f"bước {i} chỉ được sửa file dạng src/ten_file.py"
        return None

    def gate(self, timeout):
        return (True, "đã có kế hoạch hợp lệ") if self.steps else (False, "Chưa có kế hoạch, hãy gọi save_plan")


class StepTools(Tools):
    """Giai đoạn làm một bước: chỉ được ghi những file mà bước đó đã khai trong kế hoạch."""

    def __init__(self, root: Path, files: list[str]):
        super().__init__(root)
        self.allowed, self.before = files, self.contents(root, files)

    @staticmethod
    def contents(root: Path, files: list[str]) -> dict[str, bytes | None]:
        return {f: (root / f).read_bytes() if (root / f).exists() else None for f in files}

    def write_file(self, path, content, timeout):
        if path not in self.allowed:
            return f"Từ chối: bước này chỉ được ghi {self.allowed}", True
        return super().write_file(path, content, timeout)

    def gate(self, timeout):
        now = self.contents(self.root, self.allowed)
        same = [f for f in self.allowed if now[f] == self.before[f]]
        return (False, f"Bước này phải sửa {same} nhưng file chưa đổi") if same else super().gate(timeout)


class Metered:
    """Bọc model để cộng token vào state.json ngay sau mỗi lượt, nên bị tắt ngang vẫn không mất số đã dùng."""

    def __init__(self, model, job):
        self.model, self.job = model, job

    def call(self, messages, max_tokens, timeout):
        reply = self.model.call(messages, max_tokens, timeout)
        self.job.state["tokens"] += sum(v for k, v in reply["usage"].items() if k in (
            "input_tokens", "output_tokens", "cache_creation_input_tokens", "cache_read_input_tokens") and v)
        self.job.save()
        return reply


class Job:
    def __init__(self, folder: Path, make_model, echo=print):
        """make_model(tool_schemas, system) trả về model dùng được với run_agent."""
        self.folder, self.make_model, self.echo = folder.resolve(), make_model, echo
        self.project, self.state_file = self.folder / "project", self.folder / "state.json"
        self.state: dict = {}

    # Lưu và đọc trạng thái

    def log(self, line: str) -> None:
        with open(self.folder / "log.txt", "a", encoding="utf8", newline="\n") as f:
            f.write(line + "\n")
        self.echo(line)

    def save(self) -> None:
        write_atomic(self.state_file, json.dumps(self.state, ensure_ascii=False, indent=2) + "\n")
        write_atomic(self.folder / "PLAN.md", self.render())

    def load(self) -> None:
        try:
            self.state = json.loads(self.state_file.read_text(encoding="utf8"))
            [self.state[k] for k in ("goal", "constraints", "max_files_per_step", "final_check", "status", "sessions", "tokens", "checkpoint")]
            [x[k] for x in self.state["steps"] for k in ("id", "title", "files", "details", "status", "attempts", "commit", "note", "last_error")]
        except (ValueError, KeyError, TypeError) as e:
            raise StateError(f"state.json bị hỏng, không đoán mò để chạy tiếp: {type(e).__name__}: {e}")

    def render(self) -> str:
        s, mark = self.state, {"done": "x", "doing": "~", "blocked": "!"}
        done = sum(x["status"] == "done" for x in s["steps"])
        lines = [f"# Mục tiêu\n\n{s['goal']}\n", "Ràng buộc:\n", *[f"- {c}" for c in s["constraints"]],
                 f"\n# Tiến độ: {done}/{len(s['steps'])} bước\n",
                 f"Trạng thái `{s['status']}`, phiên {s['sessions']}, {s['tokens']} token, checkpoint `{s['checkpoint'][:7]}`\n"]
        for x in s["steps"]:
            lines += [f"- [{mark.get(x['status'], ' ')}] **Bước {x['id']}. {x['title']}** ({', '.join(x['files'])})", f"  - Việc cần làm: {short(x['details'], 600)}"]
            lines += [f"  - Kết quả: {x['note']} (commit `{x['commit'][:7]}`)"] if x["status"] == "done" else []
            lines += [f"  - Lần trước dừng vì: {x['last_error']}"] if x["last_error"] and x["status"] != "done" else []
        return "\n".join(lines) + "\n\nKý hiệu: `x` xong, `~` đang làm dở, `!` bị kẹt, trống là chưa làm.\n"

    # Checkpoint bằng git. Luôn chỉ rõ --git-dir để không bao giờ chạm vào repo khác ở thư mục cha

    def git(self, *args: str) -> str:
        r = subprocess.run(["git", f"--git-dir={self.project / '.git'}", f"--work-tree={self.project}", "-c", "user.name=agent", "-c", "user.email=agent@localhost",
                            "-c", "core.autocrlf=false", "-c", "commit.gpgsign=false", "-c", "core.quotepath=false", *args],
                           cwd=self.project, capture_output=True, text=True, encoding="utf8")
        if r.returncode:
            raise StateError(f"git {args[0]} lỗi: {short(r.stderr)}")
        return r.stdout.strip()

    def commit(self, message: str) -> str:
        self.git("add", "-A")
        self.git("commit", "-q", "--no-verify", "-m", message)
        return self.git("rev-parse", "HEAD")

    def restore(self) -> None:
        """Đưa code về checkpoint gần nhất. Phần làm dở được cất ra file .diff chứ không xóa mất."""
        point = self.state["checkpoint"]
        self.git("add", "-A")
        diff = self.git("diff", "--cached", point)
        if diff:
            name = f"do_dang_phien_{self.state['sessions'] - 1}.diff"
            write_atomic(self.folder / name, diff + "\n")
            files = self.git("diff", "--cached", "--name-only", point).split("\n")
            self.log(f"Có phần làm dở ở {files}: đã cất vào {name}, đưa code về checkpoint {point[:7]}")
        self.git("reset", "-q", "--hard", point)

    # Chạy

    def run(self, source: Path, goal: dict) -> str:
        """Bắt đầu việc mới, hoặc chạy tiếp nếu thư mục đã có state.json. Trả về trạng thái cuối."""
        self.folder.mkdir(parents=True, exist_ok=True)
        with open(self.folder / ".lock", "a") as f:  # hệ điều hành tự mở khóa khi tiến trình chết
            try:
                lock(f)
            except OSError:
                raise StateError("một tiến trình khác đang làm việc này")
            return self.work(source, goal)

    def work(self, source: Path, goal: dict) -> str:
        if self.state_file.exists():
            self.load()
            if self.state["status"] == "done":
                self.log("Việc này đã xong từ trước, không làm gì thêm")
                return "done"
            self.state["sessions"] += 1
            done = [x["id"] for x in self.state["steps"] if x["status"] == "done"]
            self.log(f"\n=== PHIÊN {self.state['sessions']}: CHẠY TIẾP. Đã xong bước {done or 'nào: chưa có'}, đã dùng {self.state['tokens']} token ===")
            (self.project / ".git" / "index.lock").unlink(missing_ok=True)  # sót lại nếu bị tắt đúng lúc git đang ghi
            self.restore()
        else:
            if self.project.exists():  # bị tắt trước khi kịp ghi state.json lần đầu
                raise StateError(f"Có {self.project} nhưng không có state.json. Hãy chọn thư mục khác")
            shutil.copytree(source, self.project, ignore=shutil.ignore_patterns("__pycache__"))
            subprocess.run(["git", "init", "-q", str(self.project)], check=True)
            self.state = {**goal, "status": "planning", "sessions": 1, "tokens": 0, "checkpoint": self.commit("Bắt đầu"), "steps": []}
            self.log("=== PHIÊN 1: BẮT ĐẦU ===")
        self.state["stop_reason"] = None
        self.save()

        if not self.state["steps"] and not self.make_plan():
            return self.state["status"]
        self.state["status"] = "running"
        for step in self.state["steps"]:
            if step["status"] != "done" and not self.do_step(step):
                return self.state["status"]
        return self.finish()

    def stop(self, status: str, reason: str) -> bool:
        self.state["status"], self.state["stop_reason"] = status, reason
        self.save()
        self.log(f"CÔNG VIỆC DỪNG status={status}: {reason}")
        return False

    def ask(self, task: str, tools: Tools, schemas: list[dict], system: str, tag: str):
        left = TOTAL_TOKENS - self.state["tokens"]
        return run_agent(task, Metered(self.make_model(schemas, system), self), tools, tools.gate,
                         Limits(**STEP_LIMITS, budget_tokens=left), lambda line: self.log(f"[{tag}] {line}"))

    def brief(self) -> str:
        return f"Mục tiêu: {self.state['goal']}\nRàng buộc:\n" + "\n".join(f"- {c}" for c in self.state["constraints"])

    def make_plan(self) -> bool:
        tools = PlanTools(self.project, self.state["max_files_per_step"])
        r = self.ask(self.brief() + "\n\nHãy đọc code và lập kế hoạch.", tools, tools.SCHEMAS, PLAN_SYSTEM, "kế hoạch")
        if r.status != "done":
            return self.stop("stopped", f"chưa lập được kế hoạch: {r.reason}")
        self.state["steps"] = [{"id": i, "title": s["title"], "files": s["files"], "details": s["details"], "status": "todo",
                                "attempts": 0, "commit": None, "note": None, "last_error": None} for i, s in enumerate(tools.steps, 1)]
        self.save()
        self.log(f"ĐÃ LƯU KẾ HOẠCH {len(tools.steps)} bước")
        return True

    def do_step(self, step: dict) -> bool:
        if step["attempts"] >= MAX_ATTEMPTS:
            step["status"] = "blocked"
            return self.stop("needs_human", f"bước {step['id']} đã thử {step['attempts']} lần chưa xong")
        step["attempts"] += 1
        step["status"] = "doing"
        self.save()  # ghi trước khi làm, để lần bị tắt ngang cũng được đếm
        self.log(f"--- Bước {step['id']}/{len(self.state['steps'])}: {step['title']} {step['files']}, lần {step['attempts']}")
        history = [f"- Bước {x['id']} ({x['status']}): {x['title']}" + (f". Ghi chú: {x['note']}" if x["note"] else "") for x in self.state["steps"]]
        task = (f"{self.brief()}\n\nToàn bộ kế hoạch:\n" + "\n".join(history) +
                f"\n\nBây giờ làm bước {step['id']}: {step['title']}\nFile được sửa: {', '.join(step['files'])}\nChi tiết: {step['details']}")
        r = self.ask(task, StepTools(self.project, step["files"]), SCHEMAS, STEP_SYSTEM, f"bước {step['id']}")
        if r.status != "done":
            step["status"], step["last_error"] = "todo", f"{r.reason}: {short(r.detail)}"
            return self.stop("stopped", f"bước {step['id']}: {r.reason}")
        # Commit code trước, ghi trạng thái sau. Bị tắt ở giữa thì phiên sau quay về checkpoint cũ và làm lại bước này
        step["commit"] = self.commit(f"Bước {step['id']}: {step['title']}")
        step["status"], step["note"], step["last_error"] = "done", short(r.text, 500), None
        self.state["checkpoint"] = step["commit"]
        self.save()
        self.log(f"CHECKPOINT {step['commit'][:7]}: xong bước {step['id']}")
        return True

    def finish(self) -> str:
        """Xong hết các bước chưa chắc đã đạt mục tiêu, nên kiểm tra lại cả dự án."""
        rule, tools = self.state["final_check"], Tools(self.project)
        left = [f"{p.relative_to(self.project).as_posix()}:{n}" for p in tools.files() for n, line in enumerate(p.read_text(encoding="utf8").splitlines(), 1)
                if p.is_relative_to(self.project / "src") and p != self.project / rule["only_in"] and re.search(rule["pattern"], line)]
        green, text = tools.ci(60)
        if left or not green:
            self.stop("needs_human", f"xong các bước nhưng chưa đạt mục tiêu: còn sót {left}" if left else f"test đỏ: {short(text)}")
        else:
            self.stop("done", "test xanh, không còn đoạn định dạng chép lặp")
        return self.state["status"]
