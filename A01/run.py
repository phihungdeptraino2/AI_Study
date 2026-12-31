"""Cho agent sửa CI bằng Claude thật: python run.py [tên ca ...] [--api]

Mặc định dùng Claude Code làm bộ não. Thêm --api để gọi thẳng Claude API.
Mỗi ca chạy trên một bản sao tạm của ci_project/.
"""
import shutil
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from agent import Limits, run_agent
from models import ApiModel, ClaudeCodeModel
from tools import SCHEMAS, Tools

ROOT = Path(__file__).parent
sys.stdout.reconfigure(encoding="utf8")
CASES = {  # tên: (giới hạn, có thêm cặp test mâu thuẫn không)
    "1_sua_xong": (Limits(), False),
    "2_het_luot": (Limits(max_turns=2), False),
    "3_het_token": (Limits(budget_tokens=5_000), False),
    "4_het_gio": (Limits(deadline_s=12), False),
    "5_khong_the_sua": (Limits(), True),
}


def run(name: str, api: bool) -> str:
    limits, conflict = CASES[name]
    lines = []
    with tempfile.TemporaryDirectory(prefix="a01-") as tmp:
        work = Path(tmp) / "project"
        shutil.copytree(ROOT / "ci_project", work)
        if conflict:
            shutil.copy(ROOT / "variants" / "test_conflict.py", work / "tests")
        tools = Tools(work)
        before = {p: p.read_text(encoding="utf8") for p in tools.files()}
        _, ci_log = tools.ci(60)
        model = (ApiModel if api else ClaudeCodeModel)(SCHEMAS)
        lines.append(f"Ca {name}, model {model.model}, gọi qua {'Claude API' if api else 'Claude Code'}")
        result = run_agent(f"CI đang đỏ. Hãy sửa cho xanh. Log CI:\n{ci_log}", model, tools, tools.gate, limits, lines.append)
        changed = [p.relative_to(work).as_posix() for p in tools.files() if p.read_text(encoding="utf8") != before.get(p)]
        green, _ = tools.ci(60)
        if result.text:
            lines.append(f"\nCâu trả lời cuối của model:\n{result.text}")
        lines.append(f"\nFile đã sửa: {changed or 'không có'}\nCI sau khi dừng: {'XANH' if green else 'ĐỎ'}")
    text = "\n".join(lines) + "\n"
    folder = ROOT / "results"
    folder.mkdir(exist_ok=True)
    (folder / f"{name}.log").write_text(text, encoding="utf8", newline="\n")
    return text


if __name__ == "__main__":
    names = [a for a in sys.argv[1:] if not a.startswith("--")] or list(CASES)
    with ThreadPoolExecutor(5) as pool:
        print(("\n" + "=" * 70 + "\n\n").join(pool.map(lambda n: run(n, "--api" in sys.argv), names)))
