"""Chạy thật, tắt ngang khi đang sửa dở bước 3, rồi chạy tiếp bằng một tiến trình mới. Kết quả nằm trong results/."""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "results"
sys.stdout.reconfigure(encoding="utf8", line_buffering=True)


def start(folder: Path, kill_at: str | None = None) -> int:
    p = subprocess.Popen([sys.executable, "-X", "utf8", "-B", str(ROOT / "run.py"), str(folder)], stdout=subprocess.PIPE, text=True, encoding="utf8")
    for line in p.stdout:
        print(line, end="")
        if kill_at and kill_at in line:
            if os.name == "nt":  # tắt cả tiến trình con, giống như đóng cửa sổ hoặc mất điện
                subprocess.run(["taskkill", "/PID", str(p.pid), "/T", "/F"], capture_output=True)
            p.kill()
            break
    return p.wait()


with tempfile.TemporaryDirectory(prefix="a02-", ignore_cleanup_errors=True) as tmp:
    work = Path(tmp) / "run"
    start(work, kill_at="[bước 3]   tool  write_file")
    OUT.mkdir(exist_ok=True)
    for name in ("state.json", "PLAN.md"):
        shutil.copy(work / name, OUT / f"1_luc_bi_tat_{name}")
    with open(work / "log.txt", "a", encoding="utf8", newline="\n") as f:
        f.write("\n### demo.py: tiến trình bị tắt ngang ở đây ###\n")
    print("\n### tiến trình bị tắt ngang ở đây ###")
    code = start(work)
    for name in ("state.json", "PLAN.md"):
        shutil.copy(work / name, OUT / f"2_ket_thuc_{name}")
    shutil.copy(work / "log.txt", OUT / "log.txt")
    for diff in work.glob("*.diff"):
        shutil.copy(diff, OUT)
    git = subprocess.run(["git", "-C", str(work / "project"), "log", "--reverse", "--stat", "--format=%n%h %s"], capture_output=True, text=True, encoding="utf8")
    (OUT / "git_log.txt").write_text(git.stdout.lstrip(), encoding="utf8", newline="\n")
    shutil.copytree(work / "project" / "src", OUT / "src_sau_refactor", dirs_exist_ok=True)
sys.exit(code)
